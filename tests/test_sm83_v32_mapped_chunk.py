#!/usr/bin/env python3
"""Isolated MBC5 mapped-chunk QA; not a calendar Native acceptance.
Run from repository root: python3 tests/test_sm83_v32_mapped_chunk.py
Requires Docker (RGBDS v1.0.4) and PyBoy 2.x.
Fixed 257-byte carry/borrow vectors plus full 256-byte chunks, exact alias,
partial-overlap rejection, and stale-owner rejection. Fragmented owner groups
[3,5] and [4,6]; chunk splits 1/1/255 plus B=0 (256). Inspect complete bank
windows, lease tags, unrelated sentinel, and release scrub. No production
runtime integration.
"""
from pathlib import Path
import subprocess
from test_rom import check_header

ASM = r'''; Isolated mapped SRAM integration QA, not a calendar Native ID.
SECTION "Entry", ROM0[$0100]
    nop
    jp Start
SECTION "Header", ROM0[$0104]
    ds $4c, 0
SECTION "QA state", WRAM0[$c000]
wResult: ds 1
wPhase: ds 1
wLeaseTable: ds 16
wLeaseIter: ds 1
wLeaseBank: ds 1
wLeaseStatus: ds 1
wOwnerRequest: ds 1
wOwnerCount: ds 1
wOwnerTag: ds 1
wOwnerStatus: ds 1
wOwnerAllocated: ds 1
wOwnerBanks: ds 13
wOwnerSelectIndex: ds 1
wOwnerSelectedBank: ds 1
wD0: ds 1
wD1: ds 1
wS0: ds 1
wS1: ds 1
wCarry: ds 1
wStage: ds 256
SECTION "QA code", ROM0
Start:
    di
    ld sp, $dfff
    xor a
    ld [wResult], a
    call SRAMEnable
    call LeaseResetAll
    ld a, 1
    ld [wPhase], a
    ld a, 1
    ld [wOwnerRequest], a
    ld a, 1
    ld [wOwnerCount], a
    call OwnerLeaseAlloc
    ld a, [wOwnerStatus]
    cp 0
    jp nz, QA_Failure
    ld a, [wOwnerAllocated]
    cp 1
    jp nz, QA_Failure
    ld a, [wOwnerBanks+0]
    cp 3
    jp nz, QA_Failure
    ld a, 2
    ld [wOwnerRequest], a
    ld a, 1
    ld [wOwnerCount], a
    call OwnerLeaseAlloc
    ld a, [wOwnerStatus]
    cp 0
    jp nz, QA_Failure
    ld a, [wOwnerAllocated]
    cp 1
    jp nz, QA_Failure
    ld a, [wOwnerBanks+0]
    cp 4
    jp nz, QA_Failure
    ld a, 1
    ld [wOwnerRequest], a
    call OwnerLeaseRelease
    ld a, [wOwnerStatus]
    cp 0
    jp nz, QA_Failure
    ld a, [wOwnerSelectedBank]
    cp $ff
    jp nz, QA_Failure
    ld a, 3
    ld [wOwnerRequest], a
    ld a, 2
    ld [wOwnerCount], a
    call OwnerLeaseAlloc
    ld a, [wOwnerStatus]
    cp 0
    jp nz, QA_Failure
    ld a, [wOwnerAllocated]
    cp 2
    jp nz, QA_Failure
    ld a, [wOwnerBanks+0]
    cp 3
    jp nz, QA_Failure
    ld a, [wOwnerBanks+0]
    ld [wD0], a
    ld a, [wOwnerBanks+1]
    cp 5
    jp nz, QA_Failure
    ld a, [wOwnerBanks+1]
    ld [wD1], a
    ld a, 2
    ld [wOwnerRequest], a
    call OwnerLeaseRelease
    ld a, [wOwnerStatus]
    cp 0
    jp nz, QA_Failure
    ld a, [wOwnerSelectedBank]
    cp $ff
    jp nz, QA_Failure
    ld a, 4
    ld [wOwnerRequest], a
    ld a, 2
    ld [wOwnerCount], a
    call OwnerLeaseAlloc
    ld a, [wOwnerStatus]
    cp 0
    jp nz, QA_Failure
    ld a, [wOwnerAllocated]
    cp 2
    jp nz, QA_Failure
    ld a, [wOwnerBanks+0]
    cp 4
    jp nz, QA_Failure
    ld a, [wOwnerBanks+0]
    ld [wS0], a
    ld a, [wOwnerBanks+1]
    cp 6
    jp nz, QA_Failure
    ld a, [wOwnerBanks+1]
    ld [wS1], a
    ld a, 5
    ld [wOwnerRequest], a
    ld a, 1
    ld [wOwnerCount], a
    call OwnerLeaseAlloc
    ld a, [wOwnerStatus]
    cp 0
    jp nz, QA_Failure
    ld a, [wOwnerAllocated]
    cp 1
    jp nz, QA_Failure
    ld a, [wOwnerBanks+0]
    cp 7
    jp nz, QA_Failure
    ld a, 7
    call SRAMSelectBank
    ld a, $6d
    ld [$a000], a
    ld a, 2
    ld [wPhase], a
    ld a, 3
    call SRAMSelectBank
    ld hl, $bfff
    ld bc, 1
    ld a, 255
    call FillRegion
    ld a, 5
    call SRAMSelectBank
    ld hl, $a000
    ld bc, 256
    ld a, 255
    call FillRegion
    ld a, 4
    call SRAMSelectBank
    ld a, 1
    ld [$bffe], a
    ld a, 3
    call SRAMSelectBank
    ld hl, $a000
    ld bc, 8191
    ld a, 0
    call CheckRegion
    ld a, 3
    call SRAMSelectBank
    ld hl, $bfff
    ld bc, 1
    ld a, 255
    call CheckRegion
    ld a, 5
    call SRAMSelectBank
    ld hl, $a000
    ld bc, 256
    ld a, 255
    call CheckRegion
    ld a, 5
    call SRAMSelectBank
    ld hl, $a100
    ld bc, 7936
    ld a, 0
    call CheckRegion
    ld a, 4
    call SRAMSelectBank
    ld hl, $a000
    ld bc, 8190
    ld a, 0
    call CheckRegion
    ld a, 4
    call SRAMSelectBank
    ld hl, $bffe
    ld bc, 1
    ld a, 1
    call CheckRegion
    ld a, 4
    call SRAMSelectBank
    ld hl, $bfff
    ld bc, 1
    ld a, 0
    call CheckRegion
    ld a, 6
    call SRAMSelectBank
    ld hl, $a000
    ld bc, 8192
    ld a, 0
    call CheckRegion
    ld a, 7
    call SRAMSelectBank
    ld a, [$a000]
    cp $6d
    jp nz, QA_Failure
    ld a, [wLeaseTable+3]
    cp 5
    jp nz, QA_Failure
    ld a, [wLeaseTable+4]
    cp 6
    jp nz, QA_Failure
    ld a, [wLeaseTable+5]
    cp 5
    jp nz, QA_Failure
    ld a, [wLeaseTable+6]
    cp 6
    jp nz, QA_Failure
    ld a, [wLeaseTable+7]
    cp 7
    jp nz, QA_Failure
    ld a, 3
    ld [wPhase], a
    ; Source owner 4: logical offset 8190. Destination owner 3: offset 8191.
    ld a, 4
    ld [wV32SrcOwner], a
    ld a, 3
    ld [wV32DstOwner], a
    ld a, 2
    ld [wV32SrcBankCount], a
    ld [wV32DstBankCount], a
    ld a, $fe
    ld [wV32SrcOffset], a
    ld a, $1f
    ld [wV32SrcOffset+1], a
    xor a
    ld [wV32SrcOffset+2], a
    ld a, $ff
    ld [wV32DstOffset], a
    ld a, $1f
    ld [wV32DstOffset+1], a
    xor a
    ld [wV32DstOffset+2], a
    ld a, 1
    ld [wV32Length], a
    ld a, 1
    ld [wV32Length+1], a
    xor a
    ld [wV32Length+2], a
    xor a
    ld [wV32Carry], a
    call V32MappedAdd
    ld a, [wV32Status]
    or a
    jp nz, QA_Failure
    ld a, [wV32Carry]
    cp 1
    jp nz, QA_Failure
    ld a, [wV32ChunkCount]
    cp 3
    jp nz, QA_Failure
    ld a, [wV32ChunkCount+1]
    or a
    jp nz, QA_Failure
    ld a, [wV32ResolveCalls]
    cp 4
    jp nz, QA_Failure
    ld a, 3
    call SRAMSelectBank
    ld hl, $a000
    ld bc, 8191
    ld a, 0
    call CheckRegion
    ld a, 3
    call SRAMSelectBank
    ld hl, $bfff
    ld bc, 1
    ld a, 0
    call CheckRegion
    ld a, 5
    call SRAMSelectBank
    ld hl, $a000
    ld bc, 256
    ld a, 0
    call CheckRegion
    ld a, 5
    call SRAMSelectBank
    ld hl, $a100
    ld bc, 7936
    ld a, 0
    call CheckRegion
    ld a, 4
    call SRAMSelectBank
    ld hl, $a000
    ld bc, 8190
    ld a, 0
    call CheckRegion
    ld a, 4
    call SRAMSelectBank
    ld hl, $bffe
    ld bc, 1
    ld a, 1
    call CheckRegion
    ld a, 4
    call SRAMSelectBank
    ld hl, $bfff
    ld bc, 1
    ld a, 0
    call CheckRegion
    ld a, 6
    call SRAMSelectBank
    ld hl, $a000
    ld bc, 8192
    ld a, 0
    call CheckRegion
    ld a, 7
    call SRAMSelectBank
    ld a, [$a000]
    cp $6d
    jp nz, QA_Failure
    ld a, [wLeaseTable+3]
    cp 5
    jp nz, QA_Failure
    ld a, [wLeaseTable+4]
    cp 6
    jp nz, QA_Failure
    ld a, [wLeaseTable+5]
    cp 5
    jp nz, QA_Failure
    ld a, [wLeaseTable+6]
    cp 6
    jp nz, QA_Failure
    ld a, [wLeaseTable+7]
    cp 7
    jp nz, QA_Failure
    ld a, 4
    ld [wPhase], a
    xor a
    ld [wV32Carry], a
    call V32MappedSub
    ld a, [wV32Status]
    or a
    jp nz, QA_Failure
    ld a, [wV32Carry]
    cp 1
    jp nz, QA_Failure
    ld a, [wV32ChunkCount]
    cp 3
    jp nz, QA_Failure
    ld a, [wV32ChunkCount+1]
    or a
    jp nz, QA_Failure
    ld a, [wV32ResolveCalls]
    cp 4
    jp nz, QA_Failure
    ld a, 3
    call SRAMSelectBank
    ld hl, $a000
    ld bc, 8191
    ld a, 0
    call CheckRegion
    ld a, 3
    call SRAMSelectBank
    ld hl, $bfff
    ld bc, 1
    ld a, 255
    call CheckRegion
    ld a, 5
    call SRAMSelectBank
    ld hl, $a000
    ld bc, 256
    ld a, 255
    call CheckRegion
    ld a, 5
    call SRAMSelectBank
    ld hl, $a100
    ld bc, 7936
    ld a, 0
    call CheckRegion
    ld a, 4
    call SRAMSelectBank
    ld hl, $a000
    ld bc, 8190
    ld a, 0
    call CheckRegion
    ld a, 4
    call SRAMSelectBank
    ld hl, $bffe
    ld bc, 1
    ld a, 1
    call CheckRegion
    ld a, 4
    call SRAMSelectBank
    ld hl, $bfff
    ld bc, 1
    ld a, 0
    call CheckRegion
    ld a, 6
    call SRAMSelectBank
    ld hl, $a000
    ld bc, 8192
    ld a, 0
    call CheckRegion
    ld a, 7
    call SRAMSelectBank
    ld a, [$a000]
    cp $6d
    jp nz, QA_Failure
    ld a, [wLeaseTable+3]
    cp 5
    jp nz, QA_Failure
    ld a, [wLeaseTable+4]
    cp 6
    jp nz, QA_Failure
    ld a, [wLeaseTable+5]
    cp 5
    jp nz, QA_Failure
    ld a, [wLeaseTable+6]
    cp 6
    jp nz, QA_Failure
    ld a, [wLeaseTable+7]
    cp 7
    jp nz, QA_Failure
    ; Full 256-byte chunks exercise the B=0 encoding for both primitives.
    ld a, 4
    call SRAMSelectBank
    ld hl, $a000
    ld bc, 256
    ld a, 1
    call FillRegion
    ld a, 3
    call SRAMSelectBank
    ld hl, $a000
    ld bc, 256
    xor a
    call FillRegion
    xor a
    ld [wV32SrcOffset], a
    ld [wV32SrcOffset+1], a
    ld [wV32SrcOffset+2], a
    ld [wV32DstOffset], a
    ld [wV32DstOffset+1], a
    ld [wV32DstOffset+2], a
    ld [wV32Length], a
    ld a, 1
    ld [wV32Length+1], a
    xor a
    ld [wV32Length+2], a
    xor a
    ld [wV32Carry], a
    call V32MappedAdd
    ld a, [wV32Status]
    or a
    jp nz, QA_Failure
    ld a, [wV32Carry]
    or a
    jp nz, QA_Failure
    ld a, [wV32ChunkCount]
    cp 1
    jp nz, QA_Failure
    ld a, [wV32ChunkCount+1]
    or a
    jp nz, QA_Failure
    ld a, [wV32ResolveCalls]
    cp 4
    jp nz, QA_Failure
    ld a, 3
    call SRAMSelectBank
    ld hl, $a000
    ld bc, 256
    ld a, 1
    call CheckRegion
    ld a, 4
    call SRAMSelectBank
    ld hl, $a000
    ld bc, 256
    ld a, 1
    call CheckRegion

    xor a
    ld [wV32Carry], a
    call V32MappedSub
    ld a, [wV32Status]
    or a
    jp nz, QA_Failure
    ld a, [wV32Carry]
    or a
    jp nz, QA_Failure
    ld a, [wV32ChunkCount]
    cp 1
    jp nz, QA_Failure
    ld a, [wV32ResolveCalls]
    cp 4
    jp nz, QA_Failure
    ld a, 3
    call SRAMSelectBank
    ld hl, $a000
    ld bc, 256
    xor a
    call CheckRegion
    ld a, 4
    call SRAMSelectBank
    ld hl, $a000
    ld bc, 256
    ld a, 1
    call CheckRegion

    ; Exact alias is supported because each source chunk is staged first.
    ld a, 3
    ld [wV32SrcOwner], a
    ld [wV32DstOwner], a
    ld a, 2
    ld [wV32SrcBankCount], a
    ld [wV32DstBankCount], a
    xor a
    ld [wV32SrcOffset], a
    ld [wV32SrcOffset+1], a
    ld [wV32SrcOffset+2], a
    ld [wV32DstOffset], a
    ld [wV32DstOffset+1], a
    ld [wV32DstOffset+2], a
    ld [wV32Length], a
    ld [wV32Length+1], a
    ld [wV32Length+2], a
    ld a, 1
    ld [wV32Length], a
    ld a, 3
    call SRAMSelectBank
    ld a, 3
    ld [$a000], a
    xor a
    ld [wV32Carry], a
    call V32MappedAdd
    ld a, [wV32Status]
    or a
    jp nz, QA_Failure
    ld a, [wV32Carry]
    or a
    jp nz, QA_Failure
    ld a, [wV32ChunkCount]
    cp 1
    jp nz, QA_Failure
    ld a, [wV32ResolveCalls]
    cp 4
    jp nz, QA_Failure
    ld a, 3
    call SRAMSelectBank
    ld a, [$a000]
    cp 6
    jp nz, QA_Failure

    ; Partial overlap must fail before resolving or modifying destination.
    ld a, $11
    ld [$a000], a
    ld a, $22
    ld [$a001], a
    ld a, $33
    ld [$a002], a
    xor a
    ld [wV32SrcOffset], a
    ld [wV32SrcOffset+1], a
    ld [wV32SrcOffset+2], a
    ld a, 1
    ld [wV32DstOffset], a
    xor a
    ld [wV32DstOffset+1], a
    ld [wV32DstOffset+2], a
    ld a, 2
    ld [wV32Length], a
    xor a
    ld [wV32Length+1], a
    ld [wV32Length+2], a
    xor a
    ld [wV32Carry], a
    call V32MappedAdd
    ld a, [wV32Status]
    cp 2
    jp nz, QA_Failure
    ld a, [wV32ResolveCalls]
    or a
    jp nz, QA_Failure
    ld a, [wV32ChunkCount]
    or a
    jp nz, QA_Failure
    ld a, [wV32ChunkCount+1]
    or a
    jp nz, QA_Failure
    ld a, 3
    call SRAMSelectBank
    ld a, [$a000]
    cp $11
    jp nz, QA_Failure
    ld a, [$a001]
    cp $22
    jp nz, QA_Failure
    ld a, [$a002]
    cp $33
    jp nz, QA_Failure

    ld a, 5
    ld [wPhase], a
    ld a, 3
    ld [wOwnerRequest], a
    call OwnerLeaseRelease
    ld a, [wOwnerStatus]
    cp 0
    jp nz, QA_Failure
    ld a, [wOwnerSelectedBank]
    cp $ff
    jp nz, QA_Failure
    ld a, 4
    ld [wOwnerRequest], a
    call OwnerLeaseRelease
    ld a, [wOwnerStatus]
    cp 0
    jp nz, QA_Failure
    ld a, [wOwnerSelectedBank]
    cp $ff
    jp nz, QA_Failure
    ld a, [wLeaseTable+3]
    cp 0
    jp nz, QA_Failure
    ld a, 3
    call SRAMSelectBank
    ld hl, $a000
    ld bc, 8192
    ld a, 0
    call CheckRegion
    ld a, [wLeaseTable+4]
    cp 0
    jp nz, QA_Failure
    ld a, 4
    call SRAMSelectBank
    ld hl, $a000
    ld bc, 8192
    ld a, 0
    call CheckRegion
    ld a, [wLeaseTable+5]
    cp 0
    jp nz, QA_Failure
    ld a, 5
    call SRAMSelectBank
    ld hl, $a000
    ld bc, 8192
    ld a, 0
    call CheckRegion
    ld a, [wLeaseTable+6]
    cp 0
    jp nz, QA_Failure
    ld a, 6
    call SRAMSelectBank
    ld hl, $a000
    ld bc, 8192
    ld a, 0
    call CheckRegion
    ld a, 7
    call SRAMSelectBank
    ld a, [$a000]
    cp $6d
    jp nz, QA_Failure
    ld a, [wLeaseTable+7]
    cp 7
    jp nz, QA_Failure
    ; The released destination owner must be rejected before any write.
    ld a, 5
    ld [wV32SrcOwner], a
    ld a, 3
    ld [wV32DstOwner], a
    ld a, 1
    ld [wV32SrcBankCount], a
    ld a, 2
    ld [wV32DstBankCount], a
    xor a
    ld [wV32SrcOffset], a
    ld [wV32SrcOffset+1], a
    ld [wV32SrcOffset+2], a
    ld [wV32DstOffset], a
    ld [wV32DstOffset+1], a
    ld [wV32DstOffset+2], a
    ld a, 1
    ld [wV32Length], a
    xor a
    ld [wV32Length+1], a
    ld [wV32Length+2], a
    xor a
    ld [wV32Carry], a
    call V32MappedAdd
    ld a, [wV32Status]
    cp 3
    jp nz, QA_Failure
    ld a, [wV32ResolveCalls]
    cp 1
    jp nz, QA_Failure
    ld a, [wV32ChunkCount]
    or a
    jp nz, QA_Failure
    ld a, [wOwnerSelectedBank]
    cp $ff
    jp nz, QA_Failure
    ld a, [$a000]
    cp $6d
    jp nz, QA_Failure
    ld a, 5
    ld [wOwnerRequest], a
    call OwnerLeaseRelease
    ld a, [wOwnerStatus]
    cp 0
    jp nz, QA_Failure
    ld a, [wOwnerSelectedBank]
    cp $ff
    jp nz, QA_Failure
    ld a, 7
    call SRAMSelectBank
    ld hl, $a000
    ld bc, 8192
    ld a, 0
    call CheckRegion
    ld a, 6
    ld [wPhase], a
    ld a, $a5
    ld [wResult], a
Done:
    jr Done
QA_Failure:
    ld a, $e0
    ld [wResult], a
    jr Done
StageCopy:
    ld a, [hli]
    ld [de], a
    inc de
    dec b
    jr nz, StageCopy
    ret
FillRegion:
    ld d, a
.loop:
    ld a, d
    ld [hli], a
    dec bc
    ld a, b
    or c
    jr nz, .loop
    ret
CheckRegion:
    ld d, a
.loop:
    ld a, [hli]
    cp d
    jp nz, QA_Failure
    dec bc
    ld a, b
    or c
    jr nz, .loop
    ret
INCLUDE "src/runtime/mbc5.asm"
INCLUDE "src/runtime/sram_lease.asm"
INCLUDE "src/runtime/sram_owner.asm"
INCLUDE "src/runtime/v32_byte_suffix_chunk.asm"
INCLUDE "src/runtime/v32_mapped_chunk.asm"
'''

def main():
    from pyboy import PyBoy
    out = Path("build/v32_mapped_chunk_qa")
    out.mkdir(parents=True, exist_ok=True)
    (out / "qa.asm").write_text(ASM, encoding="utf-8")
    subprocess.run(["docker", "run", "--rm", "--mount",
                    f"type=bind,src={Path.cwd()},dst=/work", "-w", "/work",
                    "ghcr.io/gbdev/rgbds:v1.0.4", "sh", "-c",
                    "rgbasm -Wall -o build/v32_mapped_chunk_qa/qa.o build/v32_mapped_chunk_qa/qa.asm && "
                    "rgblink -n build/v32_mapped_chunk_qa/qa.sym -m build/v32_mapped_chunk_qa/qa.map -o build/v32_mapped_chunk_qa/qa.gb build/v32_mapped_chunk_qa/qa.o && "
                    "rgbfix -v -p 0 -m 0x1a -r 0x04 -t V32-CHUNK-QA build/v32_mapped_chunk_qa/qa.gb"],
                   check=True, timeout=180)
    rom = out / "qa.gb"
    check_header(rom.read_bytes())
    emu = PyBoy(str(rom), window="null", sound_emulated=False)
    emu.set_emulation_speed(0)
    try:
        for frame in range(1, 10001):
            emu.tick(1, False)
            result, phase = emu.memory[0xc000], emu.memory[0xc001]
            if result == 0xe0:
                raise AssertionError(f"mapped SRAM QA phase={phase} frame={frame}")
            if result == 0xa5 and phase == 6:
                print(f"V32_MAPPED_CHUNK_ISOLATED_QA=PASS frames={frame} vectors=5 chunks=9 lease_scrub=PASS stale_owner=PASS overlap_reject=PASS calendar_native=NOT_EXECUTED", flush=True)
                return
        raise AssertionError("mapped SRAM QA exceeded 10000 frames")
    finally:
        emu.stop(save=False)

if __name__ == "__main__":
    main()
