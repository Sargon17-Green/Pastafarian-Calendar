; ፍትነተ arena ባሕቲቱ፤ አኮ Native ID ሐዲስ።
SECTION "Entry", ROM0[$100]
    nop
    jp Start
SECTION "Header", ROM0[$104]
    ds $4c,0
SECTION "QA state", WRAM0[$c000]
wCommand:: ds 1
wResult:: ds 1
wLeaseTable:: ds 16
wLeaseIter:: ds 1
wLeaseBank:: ds 1
wLeaseStatus:: ds 1
wOwnerRequest:: ds 1
wOwnerCount:: ds 1
wOwnerTag:: ds 1
wOwnerStatus:: ds 1
wOwnerAllocated:: ds 1
wOwnerBanks:: ds 13
wOwnerSelectIndex:: ds 1
wOwnerSelectedBank:: ds 1
SECTION "QA table", WRAM0[$c100]
wQATable:: ds 98

SECTION "QA code", ROM0
Start::
    di
    ld sp,$dfff
    xor a
    ld [wCommand],a
    ld [wResult],a
    call SRAMEnable
    call LeaseResetAll
    ld a,41
    ld b,1
    call QAAlloc
    ld a,99
    ld b,1
    call QAAlloc
    ld a,41
    ld [wOwnerRequest],a
    call OwnerLeaseRelease
    ld a,41
    ld b,2
    call QAAlloc
    ld a,99
    ld [wOwnerRequest],a
    call OwnerLeaseRelease
    ld a,42
    ld b,2
    call QAAlloc
    ld a,43
    ld b,9
    call QAAlloc
    ld hl,QAOwners
    ld de,wV32ArenaOwnerIds
    ld b,9
.owners:
    ld a,[hli]
    ld [de],a
    inc de
    dec b
    jr nz,.owners
    call V32ArenaResolveOwners
    ld a,[wV32ArenaStatus]
    or a
    jp nz,QAError
    ld a,1
    ld [wResult],a
Idle::
    ld a,[wCommand]
    cp 1
    jr z,QAAdd
    cp 3
    jr z,QARelease
    jr Idle
QAAdd:
    call V32ArenaInvalidateSelection
BeforeCall::
    call V32BankCountCell
AfterCall::
    nop
    xor a
    ld [wCommand],a
    ld a,1
    ld [wResult],a
    jr Idle
QARelease:
    ld a,41
    ld [wOwnerRequest],a
    call OwnerLeaseRelease
    ld a,42
    ld [wOwnerRequest],a
    call OwnerLeaseRelease
    ld a,43
    ld [wOwnerRequest],a
    call OwnerLeaseRelease
    ld a,4
    ld [wResult],a
Done::
    jr Done
QAAlloc:
    ld [wOwnerRequest],a
    ld a,b
    ld [wOwnerCount],a
    call OwnerLeaseAlloc
    ld a,[wOwnerStatus]
    or a
    ret z
QAError:
    ld a,$e0
    ld [wResult],a
    jr QAError
QAOwners:
    db 41,42,43,2,2,9,0,2,4

INCLUDE "src/runtime/mbc5.asm"
INCLUDE "src/runtime/sram_lease.asm"
INCLUDE "src/runtime/sram_owner.asm"
INCLUDE "src/runtime/v32_arena_locate.asm"
INCLUDE "src/runtime/v32_arena_dispatch.asm"
INCLUDE "src/runtime/v32_banked_mersenne_div_small.asm"

INCLUDE "src/runtime/v32_byte_suffix_chunk.asm"
INCLUDE "src/runtime/v32_banked_mersenne_add.asm"
INCLUDE "src/runtime/v32_banked_mersenne_mul_small.asm"
INCLUDE "src/runtime/v32_banked_count_cell.asm"
