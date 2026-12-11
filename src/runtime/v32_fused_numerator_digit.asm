; PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
; ክፍለ ምርመራ፡ አኮ ሙሉ count/quotient።
; s=carry+c0*x+c1*y+lift*mask፤ digit=s mod256፡ carry=floor(s/256)።
SECTION "V32 fused digit state", WRAM0
wV32FDX:: ds 1
wV32FDY:: ds 1
wV32FDMask:: ds 1
wV32FDC0:: ds 4
wV32FDC1:: ds 4
wV32FDLift:: ds 4
wV32FDCarry:: ds 4
wV32FDDigit:: ds 1
wV32FDTotal:: ds 5
wV32FDProduct:: ds 5
wV32FDStateEnd::

SECTION "V32 quarter square tables", ROM0, ALIGN[8]
V32QSLo::
    FOR I, 512
        db LOW((I*I)/4)
    ENDR
V32QSHi::
    FOR I, 512
        db HIGH((I*I)/4)
    ENDR
V32QSTablesEnd::

SECTION "V32 fused digit code", ROM0
; B*C -> DE፤ B/C ዕቁባን፡ AF/HL ይትወለጡ።
V32QSMul8::
    ld a,b
    sub c
    jr nc,.difference
    cpl
    inc a
.difference:
    ld l,a
    ld h,HIGH(V32QSLo)
    ld a,[hl]
    ld e,a
    inc h
    inc h
    ld a,[hl]
    ld d,a
    ld a,b
    add c
    ld l,a
    ld h,HIGH(V32QSLo)
    jr nc,.sum
    inc h
.sum:
    ld a,[hl]
    sub e
    ld e,a
    inc h
    inc h
    ld a,[hl]
    sbc d
    ld d,a
    ret

MACRO V32FDProductByte
    ld a,[hli]
    push hl
    ld c,a
    call V32QSMul8
    pop hl
    ld a,[wV32FDProduct+\1]
    add e
    ld [wV32FDProduct+\1],a
    ld a,d
    adc a,0
    ld [wV32FDProduct+\1+1],a
ENDM

; [HL] LE32 * B -> Product LE40፤ ምእትዋት ዕቁብ።
V32FDMul32x8::
    xor a
    ld [wV32FDProduct],a
    V32FDProductByte 0
    V32FDProductByte 1
    V32FDProductByte 2
    V32FDProductByte 3
    ret

MACRO V32FDAddProductByte
    ld a,[wV32FDProduct+\1]
    ld hl,wV32FDTotal+\1
    adc [hl]
    ld [hl],a
ENDM

V32FDAddProduct::
    and a
    V32FDAddProductByte 0
    V32FDAddProductByte 1
    V32FDAddProductByte 2
    V32FDAddProductByte 3
    V32FDAddProductByte 4
    ret

V32FusedNumeratorDigit::
    ld hl,wV32FDCarry
    ld de,wV32FDTotal
    ld b,4
.copy:
    ld a,[hli]
    ld [de],a
    inc de
    dec b
    jr nz,.copy
    add a,a
    sbc a,a
    ld [de],a
    ld a,[wV32FDX]
    ld b,a
    ld hl,wV32FDC0
    call V32FDMul32x8
    call V32FDAddProduct
    ld a,[wV32FDY]
    ld b,a
    ld hl,wV32FDC1
    call V32FDMul32x8
    call V32FDAddProduct
    ld a,[wV32FDMask]
    ld b,a
    ld hl,wV32FDLift
    call V32FDMul32x8
    ld a,[wV32FDLift+3]
    bit 7,a
    jr z,.positive
    ld a,[wV32FDProduct+4]
    sub b
    ld [wV32FDProduct+4],a
.positive:
    call V32FDAddProduct
    ld a,[wV32FDTotal]
    ld [wV32FDDigit],a
    ld hl,wV32FDTotal+1
    ld de,wV32FDCarry
    ld b,4
.carry:
    ld a,[hli]
    ld [de],a
    inc de
    dec b
    jr nz,.carry
    ret
V32FDCodeEnd::
