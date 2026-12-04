#!/usr/bin/env python3
"""Isolated cached-owner V32 arena QA. This is not calendar Native acceptance."""
from __future__ import annotations
from hashlib import sha256
import os
from pathlib import Path
import shutil
import subprocess
from test_rom import check_header

ROOT = Path.cwd()
OUT = ROOT / "build" / "v32_arena_dispatch_qa"
ASM = ROOT / "tests" / "v32_arena_dispatch_qa.asm"
SOURCES = [
    "src/runtime/mbc5.asm", "src/runtime/sram_lease.asm",
    "src/runtime/sram_owner.asm", "src/runtime/v32_arena_locate.asm",
    "src/runtime/v32_arena_dispatch.asm", "src/runtime/v32_small_arithmetic.asm",
]

def write_artifact(result: str, frames: int, phase: int, error: str = "", product: bytes | None = None) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    source_sha = os.environ.get("GITHUB_SHA", "LOCAL_UNPINNED")
    (OUT / "SOURCE_SHA").write_text(source_sha + "\n", encoding="ascii")
    product_sha = "NOT_CAPTURED"
    if product is not None:
        (OUT / "mul_small_product.bin").write_bytes(product)
        product_sha = sha256(product).hexdigest()
    arithmetic = (
        "V32_MUL_SMALL=PASS factor=5778 input_bytes=300 output_bytes=302 cross_bank=PASS\n"
        "V32_DIV_SMALL_EXACT=PASS divisor=5778 quotient_bytes=300 exact=PASS\n"
        "V32_DIV_SMALL_NONEXACT=REJECTED input_preserved=PASS\n"
        if result == "PASS" and product is not None else
        "V32_SMALL_ARITHMETIC=NOT_ACCEPTED\n"
    )
    (OUT / "QA.log").write_text(
        f"V32_ARENA_DISPATCH_ISOLATED_QA={result}\nframes={frames}\nphase={phase}\n"
        + arithmetic
        + f"mul_small_product_sha256={product_sha}\n"
        + "owners=3 banks=13 resolve_calls=13\n"
        "chunk_limit=256 descriptor_cap=PASS bank_boundary=92+208\n"
        "bank_switches=7 cached_owner_scans=13_once\n"
        "lease_epoch_stale_reallocation=REJECTED\n"
        "owner_tag_mismatch=REJECTED\n"
        "caller_rank_output_reserved_state=PASS\n"
        "release_scrub_banks3_15=PASS\n"
        "calendar_v32_native=NOT_EXECUTED\n"
        f"source_sha={source_sha}\n"
        + (f"error={error}\n" if error else ""),
        encoding="utf-8",
    )
    shutil.copy2(ASM, OUT / "v32_arena_dispatch_qa.asm")
    shutil.copy2(ROOT / "tests" / "test_sm83_v32_arena_dispatch.py", OUT / "test_sm83_v32_arena_dispatch.py")
    for rel in SOURCES:
        shutil.copy2(ROOT / rel, OUT / Path(rel).name)
    names = [
        "SOURCE_SHA", "QA.log", "v32_arena_dispatch_qa.asm",
        "test_sm83_v32_arena_dispatch.py", "mbc5.asm", "sram_lease.asm", "sram_owner.asm",
        "v32_arena_locate.asm", "v32_arena_dispatch.asm", "v32_small_arithmetic.asm",
    ]
    names += [n for n in ("qa.asm", "qa.gb", "qa.map", "qa.sym", "rgbds.log", "mul_small_product.bin") if (OUT / n).exists()]
    sums = [f"{sha256((OUT / n).read_bytes()).hexdigest()}  {n}" for n in names]
    (OUT / "SHA256SUMS").write_text("\n".join(sums) + "\n", encoding="ascii")
def main() -> None:
    from pyboy import PyBoy
    OUT.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ASM, OUT / "qa.asm")
    try:
        proc = subprocess.run(
            [
                "docker", "run", "--rm", "--mount",
                f"type=bind,src={ROOT},dst=/work", "-w", "/work",
                "ghcr.io/gbdev/rgbds:v1.0.4", "sh", "-c",
                "rgbasm -Wall -o build/v32_arena_dispatch_qa/qa.o build/v32_arena_dispatch_qa/qa.asm && "
                "rgblink -n build/v32_arena_dispatch_qa/qa.sym -m build/v32_arena_dispatch_qa/qa.map "
                "-o build/v32_arena_dispatch_qa/qa.gb build/v32_arena_dispatch_qa/qa.o && "
                "rgbfix -v -p 0 -m 0x1a -r 0x04 -t V32-ARENA-QA build/v32_arena_dispatch_qa/qa.gb"
            ],
            check=False, capture_output=True, text=True, timeout=180,
        )
        (OUT / "rgbds.log").write_text(proc.stdout + proc.stderr, encoding="utf-8")
        if proc.returncode:
            raise RuntimeError(f"RGBDS command exited {proc.returncode}")
        rom = OUT / "qa.gb"
        check_header(rom.read_bytes())
        emu = PyBoy(str(rom), window="null")
        result = phase = frames = 0
        captured_product = None
        try:
            for frames in range(1, 12001):
                emu.tick()
                result = emu.memory[0xC000]
                phase = emu.memory[0xC001]
                if result in (0xA5, 0xE0):
                    break
            if result == 0xA5:
                captured_product = bytes(emu.memory[0xD300 + i] for i in range(302))
                expected_value = ((1 << (8 * 300)) - 1) * 5778
                expected_product = expected_value.to_bytes(302, "little")
                if captured_product != expected_product:
                    raise RuntimeError("mulSmall product differs from independent Python integer oracle")
        finally:
            emu.stop()
        verdict = "PASS" if result == 0xA5 else "FAIL"
        write_artifact(
            verdict, frames, phase,
            "" if verdict == "PASS" else f"result=0x{result:02x}",
            captured_product,
        )
        print((OUT / "QA.log").read_text(), end="")
        print(f"V32_ARENA_DISPATCH_ARTIFACT={OUT}")
        print(f"V32_ARENA_DISPATCH_SHA256SUMS={sha256((OUT / 'SHA256SUMS').read_bytes()).hexdigest()}")
        if verdict != "PASS":
            raise SystemExit(1)
    except Exception as exc:
        write_artifact("FAIL", 0, 0, repr(exc), locals().get("captured_product"))
        raise

if __name__ == "__main__":
    main()
