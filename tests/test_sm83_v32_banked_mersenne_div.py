#!/usr/bin/env python3
"""ፍትነተ ክፍለተ ተረፋት በarena፤ አኮ ሙሉ Native V32።"""
import argparse
from hashlib import sha256
from importlib.metadata import version
import json
from math import gcd
from test_sm83_v32_modular_division_bytes import divide
import os
from pathlib import Path
import random
import shutil
import subprocess
import time
from pyboy import PyBoy
from test_rom import check_header
from test_sm83_v32_resource_trace import calibration, graph, stack_bound, symbols

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build/v32_banked_mersenne_div_qa"
SOURCES = ["tests/v32_banked_mersenne_div_qa.asm", "tests/test_sm83_v32_banked_mersenne_div.py",
           "tests/test_sm83_v32_resource_trace.py", "tests/test_rom.py", "tests/test_sm83_v32_modular_division_bytes.py"] + [
    "src/runtime/" + x + ".asm" for x in ("mbc5", "sram_lease", "sram_owner",
    "v32_arena_locate", "v32_arena_dispatch", "v32_banked_mersenne_div_small")]
OWNER_BANKS = {41: [3, 5], 42: [4, 6], 43: list(range(7, 16))}


def check(value, token):
    if not value:
        raise AssertionError(token)


def source_sha():
    return os.environ.get("GITHUB_SHA") or subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()


def source_hashes():
    return {s: sha256((ROOT / s).read_bytes()).hexdigest() for s in SOURCES}


def build(rgbds):
    if OUT.exists():
        OUT.rename(OUT.with_name(OUT.name + "_previous_" + str(time.time_ns())))
    OUT.mkdir(parents=True)
    stem = str(OUT.relative_to(ROOT) / "qa")
    commands = [["rgbasm", "-Wall", "-Werror", "-o", stem + ".o", SOURCES[0]],
                ["rgblink", "-n", stem + ".sym", "-m", stem + ".map", "-o", stem + ".gb", stem + ".o"],
                ["rgbfix", "-v", "-p", "0", "-m", "0x1a", "-r", "0x04", "-t", "V32-BANK-DIV-QA", stem + ".gb"]]
    if rgbds or shutil.which("rgbasm"):
        log = ""
        for c in commands:
            if rgbds:
                c[0] = str(Path(rgbds).resolve() / c[0])
            p = subprocess.run(c, cwd=ROOT, text=True, capture_output=True, timeout=60)
            log += p.stdout + p.stderr
            (OUT / "rgbds.log").write_text(log)
            check(p.returncode == 0, "E_BUILD")
    else:
        p = subprocess.run(["docker", "run", "--rm", "--memory", "256m", "--cpus", "1",
            "--pids-limit", "64", "--user", f"{os.getuid()}:{os.getgid()}", "--mount",
            f"type=bind,src={ROOT},dst=/work", "-w", "/work", "ghcr.io/gbdev/rgbds:v1.0.4",
            "sh", "-c", " && ".join(" ".join(c) for c in commands)],
            cwd=ROOT, text=True, capture_output=True, timeout=180)
        (OUT / "rgbds.log").write_text(p.stdout + p.stderr)
        check(p.returncode == 0, "E_BUILD")
    receipt = {"sourceSHA": source_sha(), "sourceSHA256": source_hashes(),
               "products": {n: sha256((OUT / n).read_bytes()).hexdigest() for n in ("qa.gb", "qa.map", "qa.sym")}}
    (OUT / "BUILD.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print("V32_BANKED_MERSENNE_DIV_BUILD=PASS", flush=True)


def layouts():
    yield "PLAIN", [(41, 64, 1200), (42, 128, 1200)], 0, 1200
    yield "BANK", [(41, 8191, 1200), (42, 8190, 1200)], 0, 1200
    sizes = [1, 1, 254, 1, 255, 1, 511]
    d = [64, 8191, 300, 900, 9000, 1200, 10000]
    s = [8191, 40, 1500, 1900, 8192, 1100, 9500]
    rows = [(41, p, n) for p, n in zip(d, sizes)] + [(42, p, n) for p, n in zip(s, sizes)]
    yield "ROWS14", rows, 0, 1024
    yield "CURSOR24", [(43, 0, 73728), (41, 8191, 1200), (42, 8190, 1200)], 73728, 74928


def vectors():
    rng = random.Random(0x444956)
    for bits in (16, 17, 24, 255, 2048, 2049, 7927, 7949, 7993, 8009, 8016):
        m = (1 << bits) - 1
        for d in (1, 2, 3, 255, 256, 257, 5777, 5778):
            for a in (0, 1, m - 1, rng.randrange(m)):
                yield bits, a, d


def positions(rows, cursor, size):
    result = []
    for owner, offset, length in rows:
        if cursor >= length:
            cursor -= length
            continue
        n = min(size - len(result), length - cursor)
        for i in range(n):
            bank_index, address = divmod(offset + cursor + i, 8192)
            result.append((OWNER_BANKS[owner][bank_index], address))
        cursor = 0
        if len(result) == size:
            break
    check(len(result) == size and len(set(result)) == size, "E_LAYOUT")
    return result


def run(wall):
    start = time.monotonic()
    receipt = json.loads((OUT / "BUILD.json").read_text())
    check(receipt["sourceSHA"] == source_sha() and receipt["sourceSHA256"] == source_hashes(), "E_BUILD_SOURCE")
    for n, h in receipt["products"].items():
        check(sha256((OUT / n).read_bytes()).hexdigest() == h, "E_BUILD_PRODUCT")
    rom = (OUT / "qa.gb").read_bytes()
    check_header(rom)
    sym = symbols(OUT / "qa.sym")
    at = lambda name: sym[name][1]
    code = graph(rom, at("BeforeCall"))
    code[at("AfterCall")] = (0x76, [])
    proof = stack_bound(code, at("BeforeCall"))
    cals = [calibration(rom, False), calibration(rom, True)]
    emu = PyBoy(str(OUT / "qa.gb"), window="null", cgb=False)
    emu.set_emulation_speed(0)
    records, marks, clock = [], [], [-1, 0]
    fault = {}
    def mark(which):
        t = emu._cycles()
        clock[1] = clock[1] + 1 if clock[0] == t else 0
        clock[0] = t
        if clock[1] >= 32:
            (OUT / "FAIL.json").write_text('{"error":"E_CLOCK_STALL"}\n')
            os._exit(1)
        marks.append((which, t, emu.register_file.SP))
    def put(name, data):
        emu.memory[at(name):at(name) + len(data)] = data
    def get(name, n):
        return bytes(emu.memory[at(name):at(name) + n])
    baseline = [bytes((bank * 17 + i * 5) & 255 for i in range(8192)) for bank in range(16)]
    try:
        for boot in range(1200):
            emu.tick(1, False, False)
            if get("wResult", 1) != b'\0':
                break
        check(get("wResult", 1) == b'\1', "E_BOOT")
        check(list(get("wV32ArenaBankMap", 13)) == [3, 5, 4, 6, *range(7, 16)], "E_FRAGMENT_MAP")
        lease_at, lease_end = at("wLeaseTable"), at("wOwnerSelectedBank") + 1
        lease = bytes(emu.memory[lease_at:lease_end])
        epoch = get("wLeaseEpoch", 2)
        emu.hook_register(0, at("BeforeCall"), mark, 0)
        emu.hook_register(0, at("AfterCall"), mark, 1)

        def inject_epoch(_):
            if not fault.get('armed'): return
            index = emu.memory[at("wV32ModDivIndex")]
            remaining = int.from_bytes(get("wV32ModDivRemaining", 2), 'little')
            if emu.memory[at("wV32ModDivMode")] == 0 and remaining and index == fault['index']:
                put("wLeaseEpoch", fault['epoch'])
                fault['armed'] = False
                fault['fired'] = True
        emu.hook_register(0, at("V32ModDivPrepareEntry"), inject_epoch, None)

        def case(layout, rows, dst, src, bits, a, b, error=None):
            check(time.monotonic() - start < wall, "E_WALL")
            width, m = (bits + 7) // 8, (1 << bits) - 1
            dp = positions(rows, dst, width + 2)
            expected = [bytearray(x) for x in baseline]
            aa, bb = a.to_bytes(width, "little"), b.to_bytes(2, "little")
            for points, data in ((dp, aa),):
                for (bank, p), v in zip(points, data):
                    expected[bank][p] = v
            for bank, data in enumerate(expected):
                emu.memory[0x4000] = bank
                emu.memory[0xA000:0xC000] = data
            table = b''.join(bytes([o]) + p.to_bytes(3, 'little') + n.to_bytes(3, 'little') for o, p, n in rows)
            put("wQATable", table)
            put("wV32ArenaTablePtr", at("wQATable").to_bytes(2, 'little'))
            put("wV32ArenaRows", bytes([len(rows)]))
            restore = len(records) % 3
            args = dst.to_bytes(3, 'little') + width.to_bytes(2, 'little') + bytes([(1 << (1 + (bits - 1) % 8)) - 1]) + b.to_bytes(2, 'little') + bytes([restore])
            put("wV32ModDivDst", args)
            put("wV32ArenaStage", bytes([165]) * 272)
            fault.clear()
            put("wV32ModDivEntries", b'\0')
            status = 0 if gcd(b, m) == 1 else 5
            if error == "LENGTH_ZERO": put("wV32ModDivLength", b'\0\0'); status = 2
            if error == "LENGTH_HIGH": put("wV32ModDivLength", (1003).to_bytes(2, 'little')); status = 2
            if error == "MASK_ZERO": put("wV32ModDivMask", b'\0'); status = 2
            if error == "MASK_BITS": put("wV32ModDivMask", b'\2'); status = 2
            if error == "DIVISOR_HIGH": put("wV32ModDivDivisor", (5779).to_bytes(2, 'little')); status = 2
            if error == "DIVISOR_MAX": put("wV32ModDivDivisor", (65535).to_bytes(2, 'little')); status = 2
            if error == "LENGTH_LOW": put("wV32ModDivLength", b'\1\0'); status = 2
            if error == "BITS_LOW": put("wV32ModDivLength", b'\2\0'); put("wV32ModDivMask", b'\x7f'); status = 2
            if error == "EPOCH": put("wLeaseEpoch", ((int.from_bytes(epoch, 'little') + 1) % 65536).to_bytes(2, 'little')); status = 3
            if error == "TAG": emu.memory[lease_at + 3] = 0; status = 3
            if error == "LATE_TAG": emu.memory[lease_at + 5] = 0; status = 3
            if error == "LATE_ROW": emu.memory[at("wQATable") + 7] = 0; status = 2
            if error == "DIVISOR_ZERO": put("wV32ModDivDivisor", b'\0\0'); status = 2
            if error == "CANONICAL_M":
                for (bank, q), v in zip(dp, m.to_bytes(width, 'little')):
                    emu.memory[0x4000] = bank; emu.memory[0xA000 + q] = v; expected[bank][q] = v
                status = 2
            if error == "TOP_BITS":
                bank, q = dp[width - 1]
                emu.memory[0x4000] = bank; emu.memory[0xA000 + q] = 128; expected[bank][q] = 128
                status = 2
            if error in ("CAPACITY_W", "CAPACITY_W1"):
                n = width + (error == "CAPACITY_W1")
                put("wQATable", bytes([41]) + (8191).to_bytes(3, 'little') + n.to_bytes(3, 'little'))
                put("wV32ArenaRows", b'\1'); status = 2
            if error in ("PREWRITE_EPOCH", "MIDWRITE_EPOCH"):
                fault.update(armed=True, fired=False, index=int(error == "MIDWRITE_EPOCH"),
                             epoch=((int.from_bytes(epoch, 'little') + 1) % 65536).to_bytes(2, 'little'))
                status = 3
                if error == "MIDWRITE_EPOCH":
                    _, meta = divide(aa, bits, b)
                    bank, q = dp[0]
                    expected[bank][q] = (a + meta['k'] * m) & 255
            frozen_args = get("wV32ModDivDst", 9)
            frozen_lease = bytes(emu.memory[lease_at:lease_end])
            frozen_epoch = get("wLeaseEpoch", 2)
            if not error and status == 0:
                answer = (a * pow(b, -1, m) % m).to_bytes(width, 'little')
                host, metrics = divide(aa, bits, b)
                check(host == answer, "E_HOST_ORACLE")
                answer += b'\0\0' 
                for (bank, p), v in zip(dp, answer): expected[bank][p] = v
            emu.memory[0xDF00:0xDFFF] = [255] * 255
            marks.clear()
            put("wResult", b'\0')
            put("wCommand", b'\1')
            for frames in range(1, 513):
                emu.tick(1, False, False)
                if get("wResult", 1) != b'\0': break
            check(get("wResult", 1) == b'\1' and len(marks) == 2, "E_COMPLETION_" + str(len(records)))
            if fault:
                check(fault['fired'], "E_FAULT_NOT_INJECTED")
                frozen_epoch = fault['epoch']
            check(get("wV32ModDivStatus", 1) == bytes([status]), "E_STATUS_" + str(len(records)))
            check(get("wV32ModDivDst", 9) == frozen_args, "E_INPUT")
            check(bytes(emu.memory[lease_at:lease_end]) == frozen_lease and get("wLeaseEpoch", 2) == frozen_epoch, "E_LEASE")
            check(emu.memory[0xA000] == baseline[restore][0] and get("wV32ArenaLastBank", 1) == b'\xff', "E_RESTORE")
            check(marks[0][0] == 0 and marks[1][0] == 1 and marks[0][2] == marks[1][2] == emu.register_file.SP == 0xDFFF, "E_SP")
            depth = max([0xDFFF - q for q in range(0xDF00, 0xDFFF) if emu.memory[q] != 255], default=0)
            check(depth <= proof['upperBoundBytes'], "E_STACK")
            entries = emu.memory[at("wV32ModDivEntries")]
            check(entries <= 31, "E_TABLE_BOUND")
            check(get("wV32ArenaStage", 272)[4 * entries:] == bytes([165]) * (272 - 4 * entries), "E_STAGE_TAIL")
            for bank, data in enumerate(expected):
                emu.memory[0x4000] = bank
                check(bytes(emu.memory[0xA000:0xC000]) == data, f"E_SRAM_{len(records)}_{bank}")
            if status == 0:
                check(int.from_bytes(get("wV32ModDivK", 2), 'little') == metrics['k'], "E_K")
            records.append({"layout": layout, "bits": bits, "inputSHA256": sha256(aa + bb).hexdigest(),
                "status": status, "errorCase": error, "T": marks[1][1] - marks[0][1], "frames": frames, "stackBytes": depth, "divisor": b, "chunks": emu.memory[at("wV32ModDivEntries")], "k": int.from_bytes(get("wV32ModDivK", 2), "little") if status == 0 else None})
            emu.memory[lease_at:lease_end] = lease
            put("wLeaseEpoch", epoch)

        for layout, rows, dst, src in layouts():
            for bits, a, b in vectors():
                case(layout, rows, dst, src, bits, a, b)
        rows = [(41, 8191, 1), (41, 8192, 1023), (42, 8190, 1024)]
        for error in ("LENGTH_ZERO", "LENGTH_HIGH", "LENGTH_LOW", "BITS_LOW", "DIVISOR_HIGH", "DIVISOR_MAX", "DIVISOR_ZERO", "CANONICAL_M", "TOP_BITS", "CAPACITY_W", "CAPACITY_W1", "MASK_ZERO", "MASK_BITS", "EPOCH", "TAG", "LATE_TAG", "LATE_ROW", "PREWRITE_EPOCH", "MIDWRITE_EPOCH"):
            case("REJECT", rows, 0, 1024, 2049, (1 << 2049) - 3, 5778, error)
        put("wResult", b'\0'); put("wCommand", b'\3')
        for frames in range(1, 1201):
            emu.tick(1, False, False)
            if get("wResult", 1) == b'\4': break
        check(get("wResult", 1) == b'\4', "E_RELEASE")
        for bank in range(16):
            emu.memory[0x4000] = bank
            check(bytes(emu.memory[0xA000:0xC000]) == (baseline[bank] if bank < 3 else bytes(8192)), "E_SCRUB")
        check(get("wLeaseTable", 16) == bytes([2, 2, 2] + [0] * 13), "E_RELEASE_TAGS")
    finally:
        emu.stop(save=False)
    return {"schema": "sm83-v32-banked-mersenne-div-v1", "result": "PASS", "checks": len(records),
        "sourceSHA": source_sha(), "sourceSHA256": source_hashes(),
        "workingTreeModified": bool(subprocess.check_output(["git", "status", "--porcelain", "--", *SOURCES], cwd=ROOT)),
        "buildReceiptSHA256": sha256((OUT / "BUILD.json").read_bytes()).hexdigest(),
        "romSHA256": sha256(rom).hexdigest(), "pyboyVersion": version('pyboy'), "calibration": cals,
        "kernelROMBytes": at("V32BankMersenneDivSmallEnd") - at("V32BankMersenneDivSmall"),
        "addedWRAMBytes": at("wV32ModDivStateEnd") - at("wV32ModDivDst"),
        "sharedArenaStageBytes": 256, "stageUsedByKernel": True, "maxChunks": max(x["chunks"] for x in records),
        "validCases": sum(x["status"] == 0 for x in records),
        "nonunitCases": sum(x["status"] == 5 for x in records),
        "invalidCases": sum(x["status"] in (2, 3) for x in records), "stackStaticProof": proof,
        "maxStackWritten": max(x['stackBytes'] for x in records),
        "maxT": max(x['T'] for x in records), "maxFrames": max(x['frames'] for x in records),
        "allSRAMBanksCheckedPerCase": 16, "scrubBanks": 13, "records": records,
        "fullV32Executed": False, "stage1Accepted": False}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--phase', choices=['build', 'run', 'all'], default='all')
    parser.add_argument('--rgbds')
    parser.add_argument('--wall-seconds', type=float, default=240)
    args = parser.parse_args()
    try:
        if args.phase != 'run': build(args.rgbds)
        if args.phase == 'build': return
        result = run(args.wall_seconds)
        (OUT / 'RESULT.json').write_text(json.dumps(result, indent=2) + '\n')
        (OUT / 'SOURCE_SHA').write_text(source_sha() + '\n')
        for s in SOURCES: shutil.copy2(ROOT / s, OUT / Path(s).name)
        names = ['qa.gb', 'qa.map', 'qa.sym', 'BUILD.json', 'RESULT.json', 'SOURCE_SHA', 'rgbds.log', *(Path(s).name for s in SOURCES)]
        (OUT / 'SHA256SUMS').write_text(''.join(sha256((OUT / n).read_bytes()).hexdigest() + '  ' + n + '\n' for n in names))
        print('V32_BANKED_MERSENNE_DIV=' + json.dumps({k: v for k, v in result.items() if k != 'records'}), flush=True)
    except Exception as exc:
        OUT.mkdir(parents=True, exist_ok=True)
        failure = {'result': 'FAIL', 'sourceSHA': source_sha(), 'phase': args.phase, 'error': repr(exc), 'stage1Accepted': False}
        for name in ('FAIL.json', 'RESULT.json'): (OUT / name).write_text(json.dumps(failure) + '\n')
        raise


if __name__ == '__main__':
    main()
