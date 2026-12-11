; PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
; y=x/d mod(2^e-1)፤ ኪዳን፡ docs/V32_MERSENNE_DIVISION_20261211.md።
SECTION "V32 modular division state", WRAM0
wV32ModDivDst:: ds 3
wV32ModDivLength:: ds 2
wV32ModDivMask:: ds 1
wV32ModDivDivisor:: ds 2
wV32ModDivRestoreBank:: ds 1
wV32ModDivStatus:: ds 1
wV32ModDivCursor:: ds 3
wV32ModDivRemaining:: ds 2
wV32ModDivCount:: ds 2
wV32ModDivBits:: ds 1
wV32ModDivEntries:: ds 1
wV32ModDivIndex:: ds 1
wV32ModDivExpectedLen:: ds 1
wV32ModDivMode:: ds 1
wV32ModDivSkip:: ds 1
wV32ModDivTop:: ds 1
wV32ModDivAllOnes:: ds 1
wV32ModDivRemainder:: ds 2
wV32ModDivS:: ds 2
wV32ModDivTarget:: ds 2
wV32ModDivK:: ds 2
wV32ModDivIteration:: ds 2
wV32ModDivCarry:: ds 2
wV32ModDivHigh:: ds 1
wV32ModDivByte:: ds 1
wV32ModDivStateEnd::

SECTION "V32 modular division", ROM0
V32BankMersenneDivSmall::
    ld a,[wV32ModDivLength+1]
    cp 4
    jp nc,.invalid
    cp 3
    jr nz,.lower
    ld a,[wV32ModDivLength]
    cp $eb
    jp nc,.invalid
.lower:
    ld a,[wV32ModDivLength+1]
    or a
    jr nz,.mask
    ld a,[wV32ModDivLength]
    cp 2
    jp c,.invalid
    jr nz,.mask
    ld a,[wV32ModDivMask]
    cp $ff
    jp nz,.invalid
.mask:
    ld a,[wV32ModDivMask]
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
    ld [wV32ModDivBits],a
    call V32ModDivLoadD
    ld a,d
    or e
    jp z,.invalid
    ld a,d
    cp $16
    jr c,.divisorOk
    jp nz,.invalid
    ld a,e
    cp $93
    jp nc,.invalid
.divisorOk:
    ld a,[wV32ModDivRestoreBank]
    cp 16
    jp nc,.invalid
    xor a
    ld [wV32ModDivEntries],a
    ld [wV32ModDivMode],a
    ld [wV32ModDivK],a
    ld [wV32ModDivK+1],a
    ld hl,wV32ModDivDst
    ld de,wV32ModDivCursor
    call V32ModDivCopy3
    ld a,[wV32ModDivLength]
    add 2
    ld [wV32ModDivRemaining],a
    ld a,[wV32ModDivLength+1]
    adc a,0
    ld [wV32ModDivRemaining+1],a

; ቅድመ ጽሕፈት፡ W+2 ክፍላት፡ ወሰን ወlease።
.preflight:
    ld a,[wV32ModDivEntries]
    cp 64
    jp nc,.invalid
    ld hl,wV32ModDivCursor
    ld de,wV32ArenaCursor
    call V32ModDivCopy3
    ld a,[wV32ModDivRemaining+1]
    or a
    ld a,0
    jr nz,.max
    ld a,[wV32ModDivRemaining]
.max:
    ld [wV32ArenaMaxChunk],a
    call V32ArenaPrepareChunk
    ld a,[wV32ArenaStatus]
    or a
    jp nz,.finish
    ld a,[wV32ModDivEntries]
    call V32ModDivTableAt
    ld a,[wV32ModDivCursor]
    ld [hli],a
    ld a,[wV32ModDivCursor+1]
    ld [hli],a
    ld a,[wV32ModDivCursor+2]
    ld [hli],a
    ld a,[wV32ArenaChunkLen]
    ld [hl],a
    ld [wV32ModDivCount],a
    ld a,[wV32ArenaChunkLen+1]
    ld [wV32ModDivCount+1],a
    ld hl,wV32ModDivEntries
    inc [hl]
    call V32ModDivAdvance
    jp nz,.preflight
    call V32ModDivReverse
    or a
    jp nz,.finish

; s=(2^e-1) mod d፤ e ጊዜያት፡ ንኡስ 16-bit ሕሳብ።
    ld a,[wV32ModDivLength]
    ld l,a
    ld a,[wV32ModDivLength+1]
    ld h,a
    dec hl
    add hl,hl
    add hl,hl
    add hl,hl
    ld a,[wV32ModDivBits]
    ld c,a
    ld b,0
    add hl,bc
    ld b,h
    ld c,l
    call V32ModDivLoadD
    ld hl,0
.modulus:
    add hl,hl
    inc hl
    call V32ModDivReduce
    dec bc
    ld a,b
    or c
    jr nz,.modulus
    ld a,l
    ld [wV32ModDivS],a
    ld a,h
    ld [wV32ModDivS+1],a
    ld a,[wV32ModDivRemainder]
    ld c,a
    ld a,[wV32ModDivRemainder+1]
    ld b,a
    or c
    jr z,.targetZero
    ld a,e
    sub c
    ld c,a
    ld a,d
    sbc a,b
    ld b,a
.targetZero:
    ld a,c
    ld [wV32ModDivTarget],a
    ld a,b
    ld [wV32ModDivTarget+1],a
    ld bc,1
    ld hl,0
.cycle:
    ld a,b
    cp d
    jr nz,.cycleStep
    ld a,c
    cp e
    jr z,.unit
.cycleStep:
    ld a,c
    ld [wV32ModDivIteration],a
    ld a,b
    ld [wV32ModDivIteration+1],a
    ld a,[wV32ModDivS]
    ld c,a
    ld a,[wV32ModDivS+1]
    ld b,a
    add hl,bc
    call V32ModDivReduce
    ld a,h
    or l
    jp z,.nonunit
    ld a,[wV32ModDivIteration]
    ld c,a
    ld a,[wV32ModDivIteration+1]
    ld b,a
    ld a,[wV32ModDivTarget]
    cp l
    jr nz,.cycleNext
    ld a,[wV32ModDivTarget+1]
    cp h
    jr nz,.cycleNext
    ld a,c
    ld [wV32ModDivK],a
    ld a,b
    ld [wV32ModDivK+1],a
.cycleNext:
    inc bc
    jr .cycle
.unit:
    ld a,[wV32ModDivTarget]
    ld b,a
    ld a,[wV32ModDivTarget+1]
    or b
    jr z,.numerator
    ld a,[wV32ModDivK]
    ld b,a
    ld a,[wV32ModDivK+1]
    or b
    jp z,.invariant

; x+k*M በW+2 SRAM bytes።
.numerator:
    xor a
    ld [wV32ModDivIndex],a
    ld [wV32ModDivCarry],a
    ld [wV32ModDivCarry+1],a
    ld a,[wV32ModDivLength]
    ld [wV32ModDivRemaining],a
    ld a,[wV32ModDivLength+1]
    ld [wV32ModDivRemaining+1],a
.forwardChunk:
    call V32ModDivPrepareEntry
    or a
    jp nz,.finish
    ld a,[wV32ModDivCount]
    ld b,a
.forwardByte:
    ld a,[wV32ModDivRemaining]
    ld c,a
    ld a,[wV32ModDivRemaining+1]
    or c
    jr z,.extension
    push bc
    push hl
    ld a,[hl]
    ld [wV32ModDivByte],a
    ld a,[wV32ModDivRemaining]
    sub 1
    ld [wV32ModDivRemaining],a
    ld c,a
    ld a,[wV32ModDivRemaining+1]
    sbc a,0
    ld [wV32ModDivRemaining+1],a
    or c
    ld a,$ff
    jr nz,.factorByte
    ld a,[wV32ModDivMask]
.factorByte:
    call V32ModDivNumeratorByte
    pop hl
    pop bc
    jr .storeByte
.extension:
    ld a,[wV32ModDivCarry]
    ld c,a
    ld a,[wV32ModDivCarry+1]
    ld [wV32ModDivCarry],a
    xor a
    ld [wV32ModDivCarry+1],a
    ld a,c
.storeByte:
    ld [hli],a
    dec b
    jr nz,.forwardByte
    ld hl,wV32ModDivIndex
    inc [hl]
    ld a,[wV32ModDivEntries]
    cp [hl]
    jr nz,.forwardChunk
    ld a,[wV32ModDivCarry]
    ld b,a
    ld a,[wV32ModDivCarry+1]
    or b
    jr nz,.invariant
    ld a,1
    ld [wV32ModDivMode],a
    call V32ModDivReverse
    or a
    jr nz,.finish
    ld a,[wV32ModDivRemainder]
    ld b,a
    ld a,[wV32ModDivRemainder+1]
    or b
    jr z,.finish
.invariant:
    ld a,4
    jr .finish
.nonunit:
    ld a,5
    jr .finish
.invalid:
    ld a,2
.finish:
    ld [wV32ModDivStatus],a
    ld a,[wV32ModDivRestoreBank]
    call SRAMSelectBank
    call V32ArenaInvalidateSelection
    ld a,[wV32ModDivStatus]
    ret

; እምላዕለ ወታሕተ፤ Mode0 remainder/canonical፡ Mode1 quotient።
V32ModDivReverse:
    xor a
    ld [wV32ModDivRemainder],a
    ld [wV32ModDivRemainder+1],a
    ld a,2
    ld [wV32ModDivSkip],a
    ld a,1
    ld [wV32ModDivTop],a
    ld [wV32ModDivAllOnes],a
    ld a,[wV32ModDivEntries]
    ld [wV32ModDivIndex],a
.chunk:
    ld hl,wV32ModDivIndex
    dec [hl]
    call V32ModDivPrepareEntry
    or a
    ret nz
    ld a,[wV32ModDivCount]
    ld c,a
    ld a,[wV32ModDivCount+1]
    ld b,a
    add hl,bc
    dec hl
    ld b,c
.byte:
    push bc
    push hl
    ld a,[wV32ModDivMode]
    or a
    jr nz,.quotient
    ld a,[wV32ModDivSkip]
    or a
    jr z,.readInput
    dec a
    ld [wV32ModDivSkip],a
    jr .next
.readInput:
    ld a,[hl]
    ld [wV32ModDivByte],a
    call V32ModDivValidateByte
    or a
    jr nz,.error
    ld a,[wV32ModDivByte]
    call V32ModDivByteDivide
    jr .next
.quotient:
    ld a,[hl]
    call V32ModDivByteDivide
    ld [wV32ModDivByte],a
    ld c,a
    ld a,[wV32ModDivSkip]
    or a
    jr z,.checkOutput
    dec a
    ld [wV32ModDivSkip],a
    ld a,c
    or a
    jr nz,.badOutput
    jr .write
.checkOutput:
    call V32ModDivValidateByte
    or a
    jr nz,.badOutput
.write:
    pop hl
    ld a,[wV32ModDivByte]
    ld [hl],a
    push hl
.next:
    pop hl
    pop bc
    dec hl
    dec b
    jr nz,.byte
    ld a,[wV32ModDivIndex]
    or a
    jr nz,.chunk
    ld a,[wV32ModDivAllOnes]
    or a
    ret z
    ld a,[wV32ModDivMode]
    or a
    ld a,2
    ret z
    ld a,4
    ret
.badOutput:
    ld a,4
.error:
    pop hl
    pop bc
    ret

V32ModDivValidateByte:
    ld a,[wV32ModDivTop]
    or a
    ld b,$ff
    jr z,.compare
    xor a
    ld [wV32ModDivTop],a
    ld a,[wV32ModDivMask]
    ld b,a
    cpl
    ld c,a
    ld a,[wV32ModDivByte]
    and c
    jr nz,.invalid
.compare:
    ld a,[wV32ModDivByte]
    cp b
    jr z,.ok
    xor a
    ld [wV32ModDivAllOnes],a
.ok:
    xor a
    ret
.invalid:
    ld a,2
    ret

; A=byte፡ Remainder<d፤ 8 restoring ጊዜያት።
V32ModDivByteDivide:
    ld c,a
    call V32ModDivLoadD
    ld a,[wV32ModDivRemainder]
    ld l,a
    ld a,[wV32ModDivRemainder+1]
    ld h,a
    ld b,8
.bit:
    sla c
    rl l
    rl h
    ld a,h
    cp d
    jr c,.next
    jr nz,.subtract
    ld a,l
    cp e
    jr c,.next
.subtract:
    ld a,l
    sub e
    ld l,a
    ld a,h
    sbc a,d
    ld h,a
    inc c
.next:
    dec b
    jr nz,.bit
    ld a,l
    ld [wV32ModDivRemainder],a
    ld a,h
    ld [wV32ModDivRemainder+1],a
    ld a,c
    ret

; A=m_i፤ t=k*m_i+x_i+carry፡ 24-bit።
V32ModDivNumeratorByte:
    ld c,a
    ld a,[wV32ModDivK]
    ld e,a
    ld a,[wV32ModDivK+1]
    ld d,a
    ld hl,0
    xor a
    ld [wV32ModDivHigh],a
    ld b,8
.bit:
    add hl,hl
    ld a,[wV32ModDivHigh]
    rla
    ld [wV32ModDivHigh],a
    sla c
    jr nc,.next
    add hl,de
    jr nc,.next
    ld a,[wV32ModDivHigh]
    inc a
    ld [wV32ModDivHigh],a
.next:
    dec b
    jr nz,.bit
    ld a,[wV32ModDivCarry]
    ld e,a
    ld a,[wV32ModDivCarry+1]
    ld d,a
    add hl,de
    ld a,[wV32ModDivHigh]
    adc a,0
    ld [wV32ModDivHigh],a
    ld a,[wV32ModDivByte]
    ld e,a
    ld d,0
    add hl,de
    ld a,[wV32ModDivHigh]
    adc a,0
    ld [wV32ModDivCarry+1],a
    ld a,h
    ld [wV32ModDivCarry],a
    ld a,l
    ret

; HL<2*d፤ HL mod d። BC/DE ይትዐቀቡ።
V32ModDivReduce:
    ld a,h
    cp d
    ret c
    jr nz,.subtract
    ld a,l
    cp e
    ret c
.subtract:
    ld a,l
    sub e
    ld l,a
    ld a,h
    sbc a,d
    ld h,a
    ret
V32ModDivLoadD:
    ld a,[wV32ModDivDivisor]
    ld e,a
    ld a,[wV32ModDivDivisor+1]
    ld d,a
    ret
V32ModDivCopy3:
    ld b,3
.copy:
    ld a,[hli]
    ld [de],a
    inc de
    dec b
    jr nz,.copy
    ret
V32ModDivTableAt:
    add a,a
    add a,a
    ld l,a
    ld h,0
    ld de,wV32ArenaStage
    add hl,de
    ret
V32ModDivPrepareEntry:
    ld a,[wV32ModDivIndex]
    call V32ModDivTableAt
    ld de,wV32ArenaCursor
    call V32ModDivCopy3
    ld a,[hl]
    ld [wV32ArenaMaxChunk],a
    ld [wV32ModDivExpectedLen],a
    call V32ArenaPrepareChunk
    ld a,[wV32ArenaStatus]
    or a
    ret nz
    ld a,[wV32ArenaChunkLen]
    ld b,a
    ld [wV32ModDivCount],a
    ld a,[wV32ModDivExpectedLen]
    cp b
    jr nz,.invalid
    ld a,[wV32ArenaChunkLen+1]
    ld [wV32ModDivCount+1],a
    ld a,[wV32ArenaSramPtr]
    ld l,a
    ld a,[wV32ArenaSramPtr+1]
    ld h,a
    xor a
    ret
.invalid:
    ld a,2
    ret
V32ModDivAdvance:
    ld hl,wV32ModDivCursor
    ld a,[wV32ModDivCount]
    add [hl]
    ld [hli],a
    ld a,[wV32ModDivCount+1]
    adc a,[hl]
    ld [hli],a
    ld a,[hl]
    adc a,0
    ld [hl],a
    ld a,[wV32ModDivCount]
    ld b,a
    ld a,[wV32ModDivRemaining]
    sub b
    ld [wV32ModDivRemaining],a
    ld a,[wV32ModDivCount+1]
    ld b,a
    ld a,[wV32ModDivRemaining+1]
    sbc a,b
    ld [wV32ModDivRemaining+1],a
    ld b,a
    ld a,[wV32ModDivRemaining]
    or b
    ret
V32BankMersenneDivSmallEnd::
