SECTION "Entry", ROM0[$0100]
    nop
    jp Start
SECTION "Header", ROM0[$0104]
    ds $4c,0
SECTION "QA state", WRAM0[$c000]
wCommand: ds 1
wWidth: ds 2
wMask: ds 1
wDst: ds 2
wSrc: ds 2
SECTION "QA dst", WRAM0[$c100]
    ds 1024
SECTION "QA src", WRAM0[$c600]
    ds 1024
SECTION "QA code", ROM0
Start:
    di
    ld sp,$dfff
    xor a
    ld [wCommand],a
Ready:
    ld a,[wCommand]
    cp 1
    jr nz,Ready
    ld a,[wDst]
    ld l,a
    ld a,[wDst+1]
    ld h,a
    ld a,[wSrc]
    ld e,a
    ld a,[wSrc+1]
    ld d,a
    ld a,[wWidth]
    ld c,a
    ld a,[wWidth+1]
    ld b,a
    ld a,[wMask]
BeforeCall:
    call V32MersenneAdd
AfterCall:
    ld a,2
    ld [wCommand],a
    jr Ready
INCLUDE "src/runtime/v32_mersenne_add.asm"
