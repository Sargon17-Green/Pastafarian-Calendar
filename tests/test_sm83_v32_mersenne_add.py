#!/usr/bin/env python3
"""ፍትነተ SM83 ድምረ ተረፋት፤ አኮ ተወክፎ ሙሉ V32።"""
import argparse
from hashlib import sha256
from importlib.metadata import version
import json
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
OUT = ROOT / "build/v32_mersenne_add_qa"
EXPS = (7927, 7949, 7993, 8009)
SOURCES = ("src/runtime/v32_mersenne_add.asm", "tests/v32_mersenne_add_qa.asm",
           "tests/test_sm83_v32_mersenne_add.py", "tests/test_sm83_v32_resource_trace.py")


def check(value, token):
    if not value:
        raise AssertionError(token)


def source_sha():
    return os.environ.get("GITHUB_SHA") or subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()


def source_hashes():
    return {s: sha256((ROOT / s).read_bytes()).hexdigest() for s in SOURCES}


def verify_build():
    receipt = json.loads((OUT / "BUILD.json").read_text())
    check(receipt["sourceSHA"] == source_sha(), "E_BUILD_SHA")
    check(receipt["sourceSHA256"] == source_hashes(), "E_BUILD_INPUT")
    check(set(receipt["products"]) == {"qa.gb", "qa.map", "qa.sym"}, "E_BUILD_PRODUCTS")
    for name, digest in receipt["products"].items():
        check(sha256((OUT / name).read_bytes()).hexdigest() == digest, "E_BUILD_PRODUCT_" + name)
    return receipt


def build(rgbds):
    # ዕቀብ ፍሬ ዘቀደመ፤ ኢታሕብር PASS ቀዳማዊ ምስለ build ሐዲስ።
    if OUT.exists():
        OUT.rename(OUT.with_name(OUT.name + "_previous_" + str(time.time_ns())))
    OUT.mkdir(parents=True, exist_ok=True)
    stem = "build/v32_mersenne_add_qa/qa"
    cmds = [["rgbasm", "-Wall", "-Werror", "-o", stem + ".o", "tests/v32_mersenne_add_qa.asm"],
            ["rgblink", "-n", stem + ".sym", "-m", stem + ".map", "-o", stem + ".gb", stem + ".o"],
            ["rgbfix", "-v", "-p", "0", "-m", "0x1a", "-r", "0x04", "-t", "V32-MOD-ADD-QA", stem + ".gb"]]
    log = []
    if rgbds or shutil.which("rgbasm"):
        for cmd in cmds:
            if rgbds:
                cmd[0] = str(Path(rgbds).resolve() / cmd[0])
            p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=60)
            log.append(p.stdout + p.stderr)
            (OUT / "rgbds.log").write_text("".join(log))
            check(p.returncode == 0, "E_RGBDS")
    else:
        check(shutil.which("docker"), "E_RGBDS_UNAVAILABLE")
        p = subprocess.run(["docker", "run", "--rm", "--memory", "256m", "--cpus", "1", "--pids-limit", "64", "--user", f"{os.getuid()}:{os.getgid()}",
            "--mount", f"type=bind,src={ROOT},dst=/work", "-w", "/work",
            "ghcr.io/gbdev/rgbds:v1.0.4", "sh", "-c", " && ".join(" ".join(c) for c in cmds)],
            capture_output=True, text=True, timeout=180)
        (OUT / "rgbds.log").write_text(p.stdout + p.stderr)
        check(p.returncode == 0, "E_RGBDS")
    receipt = {"schema": "sm83-v32-build-v1", "sourceSHA": source_sha(),
               "sourceSHA256": source_hashes(),
               "products": {n: sha256((OUT / n).read_bytes()).hexdigest()
                            for n in ("qa.gb", "qa.map", "qa.sym")}}
    (OUT / "BUILD.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print("V32_MERSENNE_BUILD=PASS " + json.dumps(receipt), flush=True)


def vectors():
    for bits in range(2, 6):
        m = (1 << bits) - 1
        for a in range(m):
            for b in range(m):
                yield bits, a, b, "EXHAUSTIVE"
    rng = random.Random(0x534D3833)
    for bits in (1, 7, 8, 9, 15, 16, 17, 255, 256, 257, 2047, 2048, 2049, *EXPS):
        m = (1 << bits) - 1
        edge = sorted({0, min(1, m - 1), m // 2, max(0, m // 2 - 1), m - 1})
        for a in edge:
            for b in edge:
                yield bits, a, b, "BOUNDARY"
        for k in sorted({1, bits // 2, bits - 1, *(8 * i for i in (1, 2, 127, 128) if 8 * i < bits)}):
            if 0 < k < bits:
                a = (1 << k) - 1
                yield bits, a, 1, "CARRY"
                yield bits, m - a, a, "CANONICAL_ZERO"
        for _ in range(32 if bits in EXPS else 4):
            yield bits, rng.randrange(m), rng.randrange(m), "SEEDED"


def run(wall):
    started = time.monotonic()
    verify_build()
    rom = (OUT / "qa.gb").read_bytes()
    check_header(rom)
    sym = symbols(OUT / "qa.sym")
    proof = stack_bound(graph(rom, sym["Start"][1]), sym["Start"][1])
    check(proof["upperBoundBytes"] == 6, "E_STACK_PROOF")
    cals = [calibration(rom, False), calibration(rom, True)]
    emu = PyBoy(str(OUT / "qa.gb"), window="null", cgb=False)
    emu.set_emulation_speed(0)
    calls, active, records = [], [], []
    clock = [-1, 0]
    def mark(which):
        t, sp = emu._cycles(), emu.register_file.SP
        clock[1] = clock[1] + 1 if clock[0] == t else 0
        clock[0] = t
        if clock[1] >= 32:
            (OUT / "FAIL.json").write_text('{"error":"E_HOOK_CLOCK_STALL"}\n')
            os._exit(1)
        if which == 0:
            active.append((t, sp))
        else:
            calls.append((t, sp))
    total_frames, digest, peak_written = 0, sha256(), 0
    try:
        emu.hook_register(0, sym["BeforeCall"][1], mark, 0)
        emu.hook_register(0, sym["AfterCall"][1], mark, 1)
        for _ in range(120):
            emu.tick(1, False, False)
            total_frames += 1
            if emu.register_file.SP == 0xDFFF and emu.memory[0xC000] == 0:
                break
        check(emu.register_file.SP == 0xDFFF, "E_BOOT")
        for index, (bits, a, b, kind) in enumerate(vectors()):
            check(time.monotonic() - started < wall, "E_WALL")
            w, mask, m = (bits + 7) // 8, (1 << (1 + (bits - 1) % 8)) - 1, (1 << bits) - 1
            check(0 <= a < m and 0 <= b < m and 1 <= w <= 1002, "E_DOMAIN")
            # ቦታተ ውስጥ ይውለጡ፤ ድንበራት ይትመርመሩ።
            dst, src = 0xC108 + index % 8, 0xC608 + (index * 3) % 8
            aa, bb = a.to_bytes(w, "little"), b.to_bytes(w, "little")
            emu.memory[0xC100:0xC500] = [0xA6] * 1024
            emu.memory[0xC600:0xCA00] = [0x5B] * 1024
            emu.memory[dst:dst + w] = aa
            emu.memory[src:src + w] = bb
            emu.memory[0xDF00:0xDFFF] = [0xFF] * 255
            emu.memory[0xC001:0xC008] = w.to_bytes(2, "little") + bytes([mask]) + dst.to_bytes(2, "little") + src.to_bytes(2, "little")
            active.clear()
            calls.clear()
            emu.memory[0xC000] = 1
            for frames in range(1, 9):
                emu.tick(1, False, False)
                total_frames += 1
                if emu.memory[0xC000] == 2:
                    break
            check(emu.memory[0xC000] == 2 and len(active) == len(calls) == 1, "E_COMPLETION")
            check(active[0][1] == calls[0][1] == emu.register_file.SP == 0xDFFF, "E_SP")
            result = bytes(emu.memory[dst:dst + w])
            check(result == ((a + b) % m).to_bytes(w, "little"), f"E_ORACLE_{index}")
            check(bytes(emu.memory[src:src + w]) == bb, "E_SOURCE_MUTATED")
            check(all(x == 0xA6 for x in emu.memory[0xC100:dst]) and
                  all(x == 0xA6 for x in emu.memory[dst + w:0xC500]) and
                  all(x == 0x5B for x in emu.memory[0xC600:src]) and
                  all(x == 0x5B for x in emu.memory[src + w:0xCA00]), "E_GUARD")
            written = [0xDFFF - q for q in range(0xDF00, 0xDFFF) if emu.memory[q] != 0xFF]
            depth = max(written, default=0)
            check(depth == 6, "E_STACK_CANARY")
            peak_written = max(peak_written, depth)
            cycles = calls[0][0] - active[0][0]
            record = {"i": index, "bits": bits, "kind": kind, "TIncludingCall": cycles,
                      "frames": frames, "stackBytes": depth}
            records.append(record)
            digest.update(bits.to_bytes(2, "little") + aa + bb + result)
    finally:
        emu.stop(save=False)
    grouped = []
    for bits in sorted({r["bits"] for r in records}):
        rs = [r for r in records if r["bits"] == bits]
        grouped.append({"bits": bits, "width": (bits + 7) // 8, "checks": len(rs),
                        "minTIncludingCall": min(r["TIncludingCall"] for r in rs),
                        "maxTIncludingCall": max(r["TIncludingCall"] for r in rs)})
    return {"schema": "sm83-v32-mersenne-add-v1", "result": "PASS", "checks": len(records),
            "sourceSHA": source_sha(),
            "workingTreeModified": bool(subprocess.check_output(["git", "status", "--porcelain", "--", *SOURCES], cwd=ROOT, text=True)),
            "sourceSHA256": source_hashes(),
            "buildReceiptSHA256": sha256((OUT / "BUILD.json").read_bytes()).hexdigest(),
            "romSHA256": sha256(rom).hexdigest(), "pyboyVersion": version("pyboy"),
            "kernelROMBytes": sym["V32MersenneAddEnd"][1] - sym["V32MersenneAdd"][1],
            "staticWRAMBytes": 1, "vectorSHA256": digest.hexdigest(), "calibration": cals,
            "stackStaticProof": proof, "stackWrittenLowerBoundBytes": peak_written,
            "stackBytesIncludingCall": 6, "stackExact": True, "framesIncludingBoot": total_frames,
            "groups": grouped, "records": records,
            "scope": "ISOLATED_CONTIGUOUS_MERSENNE_ADD_ONLY",
            "bankedKernelExecuted": False, "fullV32Executed": False, "stage1Accepted": False}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rgbds-dir")
    ap.add_argument("--wall-seconds", type=float, default=180)
    ap.add_argument("--phase", choices=("build", "run", "all"), default="all")
    args = ap.parse_args()
    try:
        if args.phase in ("build", "all"):
            build(args.rgbds_dir)
        if args.phase == "build":
            return
        result = run(args.wall_seconds)
        (OUT / "RESULT.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
        for s in SOURCES:
            shutil.copy2(ROOT / s, OUT / Path(s).name)
        (OUT / "SOURCE_SHA").write_text(result["sourceSHA"] + "\n")
        names = ["qa.gb", "qa.map", "qa.sym", "BUILD.json", "RESULT.json", "SOURCE_SHA", "rgbds.log", *(Path(s).name for s in SOURCES)]
        (OUT / "SHA256SUMS").write_text("".join(sha256((OUT / n).read_bytes()).hexdigest() + "  " + n + "\n" for n in names))
        print("V32_MERSENNE_ADD=" + json.dumps({k: v for k, v in result.items() if k != "records"}, ensure_ascii=False))
    except Exception as exc:
        OUT.mkdir(parents=True, exist_ok=True)
        failure = {"error": repr(exc), "phase": args.phase, "sourceSHA": source_sha(),
                   "result": "FAIL", "stage1Accepted": False}
        (OUT / "FAIL.json").write_text(json.dumps(failure) + "\n")
        (OUT / "RESULT.json").write_text(json.dumps(failure) + "\n")
        raise


if __name__ == "__main__":
    main()
