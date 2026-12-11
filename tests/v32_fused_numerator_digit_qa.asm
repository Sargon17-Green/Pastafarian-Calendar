; PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
SECTION "Entry", ROM0[$100]
    nop
    jp Start
SECTION "Header", ROM0[$104]
    ds $4c,0
SECTION "QA state", WRAM0[$c000]
wCommand:: ds 1
wResult:: ds 1
wQAInput:: ds 1
wQASecond:: ds 1
SECTION "QA output", WRAM0[$c100]
wQAOutput:: ds 512
SECTION "QA code", ROM0
Start::
    di
    ld sp,$dfff
    xor a
    ld [wCommand],a
    inc a
    ld [wResult],a
Idle::
    ld a,[wCommand]
    cp 1
    jr z,QAMultiply
    cp 2
    jr z,QAFused
    cp 3
    jr z,QAUnit
    jr Idle
QAMultiply:
BeforeMultiply::
    call QAMultiplyBatch
AfterMultiply::
    nop
    jr QAComplete
QAFused:
BeforeFused::
    call V32FusedNumeratorDigit
AfterFused::
    nop
    jr QAComplete
QAUnit:
    ld a,[wQAInput]
    ld b,a
    ld a,[wQASecond]
    ld c,a
BeforeUnit::
    call V32QSMul8
AfterUnit::
    nop
    ld a,e
    ld [wQAOutput],a
    ld a,d
    ld [wQAOutput+1],a
QAComplete:
    xor a
    ld [wCommand],a
    inc a
    ld [wResult],a
    jr Idle
QAMultiplyBatch:
    ld a,[wQAInput]
    ld b,a
    ld c,0
    ld hl,wQAOutput
.loop:
    push hl
    call V32QSMul8
    pop hl
    ld a,e
    ld [hli],a
    ld a,d
    ld [hli],a
    inc c
    jr nz,.loop
    ret
INCLUDE "src/runtime/v32_fused_numerator_digit.asm"
