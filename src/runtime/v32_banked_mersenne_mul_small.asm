; PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
; dst=(dst*q) mod (2^e-1)፤ 16<=e<=8016፡ 0<=q<=5778።
; ኪዳን፡ docs/V32_MERSENNE_SCALAR_20261211.md።
SECTION "V32 modular scalar state", WRAM0
wV32ModMulDst:: ds 3
wV32ModMulLength:: ds 2
wV32ModMulMask:: ds 1
wV32ModMulFactor:: ds 2
wV32ModMulRestoreBank:: ds 1
wV32ModMulStatus:: ds 1
wV32ModMulCursor:: ds 3
wV32ModMulRemaining:: ds 2
wV32ModMulCount:: ds 2
wV32ModMulCarry:: ds 2
wV32ModMulHigh:: ds 1
wV32ModMulTop:: ds 1
wV32ModMulBits:: ds 1
wV32ModMulFolds:: ds 1
wV32ModMulStateEnd::

SECTION "V32 modular scalar multiplication", ROM0
V32BankMersenneMulSmall::
    ld a,[wV32ModMulLength+1]
    cp 4
    jp nc,.invalid
    cp 3
    jr nz,.lowerBound
    ld a,[wV32ModMulLength]
    cp $eb
    jp nc,.invalid
.lowerBound:
    ld a,[wV32ModMulLength+1]
    or a
    jr nz,.maskCheck
    ld a,[wV32ModMulLength]
    cp 2
    jp c,.invalid
    jr nz,.maskCheck
    ld a,[wV32ModMulMask]
    cp $ff
    jp nz,.invalid
.maskCheck:
    ld a,[wV32ModMulMask]
    or a
    jp z,.invalid
    ld b,a
    inc a
    and b
    jp nz,.invalid
    ld c,0
    ld a,b
.bits:
    inc c
    srl a
    jr nz,.bits
    ld a,c
    ld [wV32ModMulBits],a
    ld a,[wV32ModMulFactor+1]
    cp $16
    jr c,.factorOk
    jp nz,.invalid
    ld a,[wV32ModMulFactor]
    cp $93
    jp nc,.invalid
.factorOk:
    ld a,[wV32ModMulRestoreBank]
    cp 16
    jp nc,.invalid
    xor a
    ld [wV32ModMulCarry],a
    ld [wV32ModMulCarry+1],a
    ld [wV32ModMulFolds],a
    call V32ModMulReset
.multiply:
    call V32ModMulPrepare
    or a
    jp nz,.finish
    ld a,[wV32ModMulCount]
    ld b,a
.byte:
    ld a,[hl]
    push hl
    push bc
    call V32ModMulByte
    pop bc
    pop hl
    ld [hli],a
    dec b
    jr nz,.byte
    call V32ModMulAdvance
    jr nz,.multiply

.normalize:
    call V32ModMulReset
    ld a,[wV32ModMulLength]
    ld c,a
    ld a,[wV32ModMulLength+1]
    ld b,a
    dec bc
    ld a,c
    ld [wV32ModMulCount],a
    ld a,b
    ld [wV32ModMulCount+1],a
    call V32ModMulAdvance
    call V32ModMulPrepare
    or a
    jp nz,.finish
    ld a,[hl]
    ld [wV32ModMulTop],a
    ld b,a
    ld a,[wV32ModMulMask]
    and b
    ld [hl],a
    ld a,[wV32ModMulBits]
    ld b,a
.highShift:
    ld hl,wV32ModMulCarry+1
    srl [hl]
    dec hl
    rr [hl]
    ld hl,wV32ModMulTop
    rr [hl]
    dec b
    jr nz,.highShift
    ld a,[wV32ModMulCarry+1]
    or a
    jp nz,.rangeError
    ld a,[wV32ModMulCarry]
    ld [wV32ModMulCarry+1],a
    ld b,a
    ld a,[wV32ModMulTop]
    ld [wV32ModMulCarry],a
    or b
    jr z,.canonical
    ld hl,wV32ModMulFolds
    inc [hl]
    ld a,[hl]
    cp 3
    jp nc,.rangeError
    call V32ModMulReset
.foldChunk:
    call V32ModMulPrepare
    or a
    jp nz,.finish
    ld a,[wV32ModMulCount]
    ld b,a
.foldByte:
    ld a,[wV32ModMulCarry]
    add [hl]
    ld [hli],a
    ld a,[wV32ModMulCarry+1]
    adc a,0
    ld [wV32ModMulCarry],a
    ld c,a
    xor a
    ld [wV32ModMulCarry+1],a
    or c
    jr z,.normalize
    dec b
    jr nz,.foldByte
    call V32ModMulAdvance
    jr nz,.foldChunk
    jp .normalize

.canonical:
    call V32ModMulReset
    ld a,[wV32ModMulRemaining]
    sub 1
    ld [wV32ModMulRemaining],a
    ld a,[wV32ModMulRemaining+1]
    sbc a,0
    ld [wV32ModMulRemaining+1],a
.scan:
    call V32ModMulPrepare
    or a
    jp nz,.finish
    ld a,[wV32ModMulCount]
    ld b,a
.scanByte:
    ld a,[hli]
    cp $ff
    jp nz,.success
    dec b
    jr nz,.scanByte
    call V32ModMulAdvance
    jr nz,.scan
    ld a,1
    ld [wV32ModMulRemaining],a
    call V32ModMulPrepare
    or a
    jr nz,.finish
    ld a,[wV32ModMulMask]
    cp [hl]
    jr nz,.success
    call V32ModMulReset
.zero:
    call V32ModMulPrepare
    or a
    jr nz,.finish
    ld a,[wV32ModMulCount]
    ld b,a
    xor a
.zeroByte:
    ld [hli],a
    dec b
    jr nz,.zeroByte
    call V32ModMulAdvance
    jr nz,.zero
.success:
    xor a
    jr .finish
.rangeError:
    ld a,4
    jr .finish
.invalid:
    ld a,2
.finish:
    ld [wV32ModMulStatus],a
    ld a,[wV32ModMulRestoreBank]
    call SRAMSelectBank
    call V32ArenaInvalidateSelection
    ld a,[wV32ModMulStatus]
    ret

; ውጽአት፡ A ባይት ዘታሕት፡ Carry ዘላዕለ።
V32ModMulByte:
    ld c,a
    ld a,[wV32ModMulFactor]
    ld e,a
    ld a,[wV32ModMulFactor+1]
    ld d,a
    ld hl,0
    xor a
    ld [wV32ModMulHigh],a
    ld b,8
.bit:
    add hl,hl
    ld a,[wV32ModMulHigh]
    rla
    ld [wV32ModMulHigh],a
    sla c
    jr nc,.next
    add hl,de
    jr nc,.next
    ld a,[wV32ModMulHigh]
    inc a
    ld [wV32ModMulHigh],a
.next:
    dec b
    jr nz,.bit
    ld a,[wV32ModMulCarry]
    ld e,a
    ld a,[wV32ModMulCarry+1]
    ld d,a
    add hl,de
    ld a,[wV32ModMulHigh]
    adc a,0
    ld [wV32ModMulCarry+1],a
    ld a,h
    ld [wV32ModMulCarry],a
    ld a,l
    ret

V32ModMulReset:
    ld hl,wV32ModMulDst
    ld de,wV32ModMulCursor
    call V32ModMulCopy3
    ld a,[wV32ModMulLength]
    ld [wV32ModMulRemaining],a
    ld a,[wV32ModMulLength+1]
    ld [wV32ModMulRemaining+1],a
    ret
V32ModMulCopy3:
    ld b,3
.copy:
    ld a,[hli]
    ld [de],a
    inc de
    dec b
    jr nz,.copy
    ret
V32ModMulPrepare:
    ld hl,wV32ModMulCursor
    ld de,wV32ArenaCursor
    call V32ModMulCopy3
    ld a,[wV32ModMulRemaining+1]
    or a
    ld a,0
    jr nz,.limit
    ld a,[wV32ModMulRemaining]
.limit:
    ld [wV32ArenaMaxChunk],a
    call V32ArenaPrepareChunk
    ld a,[wV32ArenaStatus]
    or a
    ret nz
    ld a,[wV32ArenaChunkLen]
    ld [wV32ModMulCount],a
    ld a,[wV32ArenaChunkLen+1]
    ld [wV32ModMulCount+1],a
    ld a,[wV32ArenaSramPtr]
    ld l,a
    ld a,[wV32ArenaSramPtr+1]
    ld h,a
    xor a
    ret
V32ModMulAdvance:
    ld hl,wV32ModMulCursor
    ld a,[wV32ModMulCount]
    add [hl]
    ld [hli],a
    ld a,[wV32ModMulCount+1]
    adc a,[hl]
    ld [hli],a
    ld a,[hl]
    adc a,0
    ld [hl],a
    ld a,[wV32ModMulCount]
    ld b,a
    ld a,[wV32ModMulRemaining]
    sub b
    ld [wV32ModMulRemaining],a
    ld a,[wV32ModMulCount+1]
    ld b,a
    ld a,[wV32ModMulRemaining+1]
    sbc a,b
    ld [wV32ModMulRemaining+1],a
    ld b,a
    ld a,[wV32ModMulRemaining]
    or b
    ret
V32BankMersenneMulSmallEnd::
