#!/usr/bin/env python3
"""ልክዐ T ወstack ለROM ዘፍትነት ባሕቲቱ፤ አኮ Native V32።"""
import argparse
from hashlib import sha256
from importlib.metadata import version
import json
import os
from pathlib import Path
import re
import tempfile
import time
from pyboy import PyBoy

ROOT = Path(__file__).resolve().parents[1]
# https://github.com/gbdev/gb-opcodes/blob/master/Opcodes.json
LENGTHS = tuple(map(int, "".join((
    "1311112131111121", "2311112121111121", "2311112121111121", "2311112121111121",
    *(["1111111111111111"] * 8),
    "1133312111313321", "1131312111313121", "2111112121311121", "2111112121311121"))))
CALLS = {0xCD, 0xC4, 0xCC, 0xD4, 0xDC}
PUSHES = {0xC5, 0xD5, 0xE5, 0xF5}
FORBIDDEN = {0x10, 0xD9, 0xE9, 0xFB, 0xC7, 0xCF, 0xD7, 0xDF, 0xE7, 0xEF, 0xF7, 0xFF,
             0xD3, 0xDB, 0xDD, 0xE3, 0xE4, 0xEB, 0xEC, 0xED, 0xF4, 0xFC, 0xFD,
             0xE8, 0xF9, 0x33, 0x3B}
TARGETS = ("V32MulSmall", "V32DivSmallExact", "V32CountSuffix",
           "V32ArenaReadChunk", "V32ArenaWriteChunk", "V32ArenaResolveOwners")
SOURCES = {"v32_arena_dispatch_qa.asm": "tests/v32_arena_dispatch_qa.asm",
           **{n + ".asm": "src/runtime/" + n + ".asm" for n in
              ("mbc5", "sram_lease", "sram_owner", "v32_arena_locate", "v32_arena_dispatch", "v32_small_arithmetic")}}


def check(value, message):
    if not value:
        raise AssertionError(message)


def symbols(path):
    out = {}
    for line in path.read_text().splitlines():
        m = re.fullmatch(r"([0-9a-fA-F]+):([0-9a-fA-F]+)\s+(\S+)", line)
        if m:
            out[m[3]] = (int(m[1], 16), int(m[2], 16))
    return out


def graph(rom, start):
    todo, code, used = [start], {}, set()
    while todo:
        pc = todo.pop()
        if pc in code:
            continue
        check(0 <= pc < min(len(rom), 0x8000), "E_CODE_RANGE")
        op, n = rom[pc], LENGTHS[rom[pc]]
        check(op not in FORBIDDEN and pc + n <= 0x8000, f"E_OPCODE_{pc:04x}_{op:02x}")
        occupied = set(range(pc, pc + n))
        check(not used & occupied, "E_OVERLAP")
        used.update(occupied)
        fall = pc + n
        target = int.from_bytes(rom[pc + 1:pc + 3], "little") if n == 3 else None
        if op in CALLS:
            successors = [target, fall]
        elif op in {0xC3, 0xC2, 0xCA, 0xD2, 0xDA}:
            successors = [target] + ([] if op == 0xC3 else [fall])
        elif op in {0x18, 0x20, 0x28, 0x30, 0x38}:
            target = fall + int.from_bytes(rom[pc + 1:pc + 2], "little", signed=True)
            successors = [target] + ([] if op == 0x18 else [fall])
        elif op in {0xC9, 0x76}:
            successors = []
        else:
            successors = [fall]
        code[pc] = (op, successors)
        todo.extend(successors)
    return code


def calibration(template, loop):
    rom = bytearray(template)
    rom[0x100:0x104] = bytes.fromhex("00 c3 50 01")
    data = bytes.fromhex("f3 31 ff df 06 02 cd 70 01 05 20 fa 00 00 18 fe" if loop else
                         "f3 31 ff df cd 60 01 00 00 18 fe")
    rom[0x150:0x150 + len(data)] = data
    begin, end, body = (0x156, 0x15D, 0x170) if loop else (0x154, 0x158, 0x160)
    rom[body:body + 5] = bytes.fromhex("c5 d5 d1 c1 c9")
    with tempfile.TemporaryDirectory(prefix="v32-calibration-") as temp:
        p = Path(temp) / "qa.gb"
        p.write_bytes(rom)
        emu = PyBoy(str(p), window="null", cgb=False)
        emu.set_emulation_speed(0)
        marks, counts, clock = {}, {}, [-1, 0]
        def visit(pc):
            t = emu._cycles()
            clock[1] = clock[1] + 1 if clock[0] == t else 0
            clock[0] = t
            if clock[1] >= 32:
                print("V32_RESOURCE_TRACE=FAIL E_CALIBRATION_STALL", flush=True)
                os._exit(1)
            marks.setdefault(pc, (t, emu.register_file.SP))
            counts[pc] = counts.get(pc, 0) + 1
        try:
            for pc in (begin, end, *range(body, body + 5)):
                emu.hook_register(0, pc, visit, pc)
            for _ in range(120):
                emu.tick(1, False, False)
                if end in marks:
                    break
            check(end in marks, "E_CALIBRATION_TIMEOUT")
            t = marks[end][0] - marks[begin][0]
            depth = 0xDFFF - min(sp for _, sp in marks.values())
            check((t, depth, marks[end][1]) == (224 if loop else 100, 6, 0xDFFF), "E_CALIBRATION")
            check(counts[begin] == counts[body] == (2 if loop else 1), "E_CALIBRATION_CALLS")
            return {"T": t, "stackBytes": depth, "calls": counts[begin], "stackRestored": True}
        finally:
            emu.stop(save=False)


def stack_bound(code, start):
    """ወሰነ ላዕላይ፡ ኵሎ መንገደ branch፤ አኮ ልክዐ መንገድ ባሕቲቱ።"""
    pending, seen, peak = [(start, 0, ())], set(), 0
    while pending:
        pc, depth, context = pending.pop()
        key = (pc, depth, context)
        if key in seen:
            continue
        seen.add(key)
        check(len(seen) <= 1000000 and len(context) <= 64, "E_STACK_PROOF_LIMIT")
        check(0 <= depth <= 512, "E_STACK_PROOF_RANGE")
        peak = max(peak, depth)
        op, successors = code[pc]
        if op in CALLS:
            pending.append((successors[0], depth + 2, context + ((successors[1], depth),)))
            if op != 0xCD:
                pending.append((successors[1], depth, context))
        elif op in {0xC9, 0xC0, 0xC8, 0xD0, 0xD8}:
            check(context and depth == context[-1][1] + 2, "E_RETURN_STACK_PROOF")
            pending.append((context[-1][0], depth - 2, context[:-1]))
            if op != 0xC9:
                pending.extend((s, depth, context) for s in successors)
        else:
            change = 2 if op in PUSHES else -2 if op in {0xC1, 0xD1, 0xE1, 0xF1} else 0
            pending.extend((s, depth + change, context) for s in successors)
    return dict(upperBoundBytes=peak, states=len(seen), conditionalPaths="ALL_BRANCHES")


def profile(folder, wall):
    manifest = {}
    for line in (folder / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        check(Path(name).name == name, "E_MANIFEST_PATH")
        check(sha256((folder / name).read_bytes()).hexdigest() == digest, "E_DIGEST_" + name)
        manifest[name] = digest
    for name in ("SOURCE_SHA", "qa.gb", "qa.sym", "qa.map", "qa.asm", *SOURCES):
        check(name in manifest, "E_MANIFEST_" + name)
    sha = (folder / "SOURCE_SHA").read_text().strip()
    check(re.fullmatch(r"[0-9a-f]{40}", sha), "E_SOURCE_SHA")
    check(sha == os.environ.get("GITHUB_SHA", sha), "E_CHECKOUT_SHA")
    for name, rel in SOURCES.items():
        check((folder / name).read_bytes() == (ROOT / rel).read_bytes(), "E_SOURCE_" + name)
    check((folder / "qa.asm").read_bytes() == (folder / "v32_arena_dispatch_qa.asm").read_bytes(), "E_ASSEMBLY")
    rom, sym = (folder / "qa.gb").read_bytes(), symbols(folder / "qa.sym")
    start, done = sym["Start"][1], sym["Done"][1]
    check(rom[start:start + 4] == bytes.fromhex("f3 31 ff df"), "E_STACK_INIT")
    check(rom[done - 5:done + 2] == bytes.fromhex("3e a5 ea 00 c0 18 fe"), "E_ENDPOINT")
    check(rom[0x143] == 0 and len(rom) == 32768, "E_DMG_ROM")
    code = graph(rom, start)
    check(sum(op == 0x31 for op, _ in code.values()) == 1, "E_STACK_REASSIGNMENT")
    stack_proof = stack_bound(code, start)
    stack_floor = 0xDDFF
    for first, last in re.findall(r"SECTION: \$([0-9a-fA-F]+)-\$([0-9a-fA-F]+)", (folder / "qa.map").read_text()):
        first, last = int(first, 16), int(last, 16)
        check(not (first <= 0xDFFE and last >= stack_floor), "E_STACK_CANARY_OVERLAP")
    cal = [calibration(rom, False), calibration(rom, True)]
    targets = {sym[n][1]: n for n in TARGETS}
    hooks = {start, start + 4, done - 3, *targets}
    for pc, (op, successors) in code.items():
        if op in CALLS and successors[0] in targets:
            hooks.add(successors[1])
    check(hooks <= code.keys(), "E_HOOK_BOUNDARY")
    emu = PyBoy(str(folder / "qa.gb"), window="null", cgb=False)
    emu.set_emulation_speed(0)
    state = {"startT": None, "endT": None, "minSP": 0xDFFF, "ready": False, "samples": 0}
    calls, opened = [], []
    deadline = time.monotonic() + wall
    def visit(pc):
        check(time.monotonic() <= deadline, "E_WALL_WATCHDOG")
        sp, t = emu.register_file.SP, emu._cycles()
        state["stall"] = state.get("stall", 0) + 1 if t == state.get("lastT") else 0
        check(state["stall"] < 32, "E_HOOK_CLOCK_STALL")
        state["lastT"], state["lastPC"] = t, pc
        if pc == start:
            state["startT"] = t
        if pc == start + 4:
            state["ready"] = True
            emu.memory[stack_floor:0xDFFF] = [0xFF] * (0xDFFF - stack_floor)
        low = sp
        if state["ready"]:
            check(0xD800 <= low <= 0xDFFF, "E_STACK_RANGE")
            state["minSP"] = min(state["minSP"], low)
            state["samples"] += 1
            for c in opened:
                c["minSP"] = min(c["minSP"], low)
        while opened and pc == opened[-1]["returnPC"] and sp == opened[-1]["entrySP"] + 2:
            c = opened.pop()
            c["entryThroughReturnT"] = t - c.pop("entryT")
            c["sampledStackBytesIncludingCallerReturn"] = c["entrySP"] + 2 - c.pop("minSP")
            calls.append(c)
        if pc in targets:
            ret = emu.memory[sp] | (emu.memory[sp + 1] << 8)
            check(ret in code, "E_RETURN_PC")
            opened.append(dict(name=targets[pc], entryT=t, entrySP=sp, minSP=low,
                               returnPC=ret, phase=emu.memory[0xC001]))
        if pc == done - 3:
            check(not opened and emu.register_file.A == 0xA5 and sp == 0xDFFF, "E_FINAL_STATE")
            state["endT"] = t + 16
    def safe(pc):
        try:
            visit(pc)
        except Exception as error:
            (folder / "RESOURCE_TRACE.json").write_text(json.dumps(dict(status="FAIL", error=repr(error), state=state)))
            print("V32_RESOURCE_TRACE=FAIL " + repr(error), flush=True)
            os._exit(1)
    try:
        for pc in hooks:
            emu.hook_register(0 if pc < 0x4000 else 1, pc, safe, pc)
        for frames in range(1, 12001):
            check(time.monotonic() <= deadline, "E_WALL_WATCHDOG")
            emu.tick(1, False, False)
            if state["endT"] is not None:
                break
            check(emu.memory[0xC000] != 0xE0, "E_ROM_FAILURE")
        check(state["endT"] is not None and emu.memory[0xC000] == 0xA5, "E_ROM_RESULT")
        expected = (((1 << 2400) - 1) * 5778).to_bytes(302, "little")
        check(bytes(emu.memory[0xD300:0xD42E]) == expected, "E_PRODUCT_ORACLE")
        touched = [stack_floor + i for i, value in enumerate(emu.memory[stack_floor:0xDFFF]) if value != 0xFF]
        written_lower_bound = 0xDFFF - min(touched) if touched else 0
        check(state["minSP"] >= 0xDFFF - stack_proof["upperBoundBytes"], "E_STACK_SAMPLE_BOUND")
        check(written_lower_bound <= stack_proof["upperBoundBytes"], "E_STACK_CANARY_BOUND")
    finally:
        emu.stop(save=False)
    stats = {}
    for name in TARGETS:
        rows = [c for c in calls if c["name"] == name]
        check(rows, "E_MISSING_TARGET_" + name)
        stats[name] = dict(calls=len(rows), totalInclusiveT=sum(c["entryThroughReturnT"] for c in rows),
                           maxInclusiveT=max(c["entryThroughReturnT"] for c in rows),
                           sampledMaxStackBytes=max(c["sampledStackBytesIncludingCallerReturn"] for c in rows))
    return dict(schema="sm83-v32-resource-trace-v1", sourceSHA=sha, romSHA256=sha256(rom).hexdigest(),
                harnessSHA256=sha256(Path(__file__).read_bytes()).hexdigest(), pyboyVersion=version("pyboy"),
                calibration=cal, reachableInstructions=len(code), hookAddresses=len(hooks), stackSamples=state["samples"],
                startThroughDoneT=state["endT"]-state["startT"], framesIncludingBoot=frames,
                initialSP=0xDFFF, sampledMinimumSP=state["minSP"], sampledMaxStackBytes=0xDFFF-state["minSP"],
                isolatedStackHighWaterExact=written_lower_bound == stack_proof["upperBoundBytes"],
                isolatedStackWrittenLowerBoundBytes=written_lower_bound,
                isolatedStackStaticProof=stack_proof,
                stackRestored=True, productOracleEqual=True, routines=stats, calls=calls,
                scope="ISOLATED_EXISTING_QA_ROM_ONLY", fullV32TMeasured=False, fullV32StackMeasured=False,
                nativeV32Executed=False, stage1Accepted=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", type=Path, nargs="?", default=ROOT/"build/v32_arena_dispatch_qa")
    ap.add_argument("--wall-seconds", type=int, default=180)
    a = ap.parse_args()
    check(1 <= a.wall_seconds <= 240, "E_WALL_LIMIT")
    output = a.folder/"RESOURCE_TRACE.json"
    try:
        result = profile(a.folder, a.wall_seconds)
        output.write_text(json.dumps(result, indent=2)+"\n")
        (a.folder/"RESOURCE_TRACE.sha256").write_text(sha256(output.read_bytes()).hexdigest()+"  RESOURCE_TRACE.json\n")
        print("V32_RESOURCE_TRACE=PASS "+json.dumps({k:v for k,v in result.items() if k != "calls"}))
    except Exception as error:
        output.write_text(json.dumps(dict(status="FAIL", error=repr(error)))+"\n")
        raise


if __name__ == "__main__":
    main()
