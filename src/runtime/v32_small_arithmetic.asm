; V32 exact small-factor arithmetic over a resolved arena owner map.
; Operands are little-endian base-256 byte strings in the logical arena.
; Caller initializes slot offset, length, capacity and factor/divisor.
; Status: 0 success, 2 invalid/capacity/descriptor, 3 stale lease, 4 non-exact division.
; mulSmall requires capacity >= length+2 (conservative carry headroom).
; divSmallExact preflights the remainder before writing, so non-exact input is unchanged.
; The routines use the arena's single 256-byte stage and never allocate a
; second BigInt-sized temporary. Division records bounded chunk starts so it
; can process chunks from most significant to least significant.

SECTION "V32 small arithmetic state", WRAMX[$d144]
wV32ArithSlotOffset:: ds 3
wV32ArithLength:: ds 2
wV32ArithCapacity:: ds 2
wV32ArithFactor:: ds 2
wV32ArithCarry:: ds 2
wV32ArithRemaining:: ds 2
wV32ArithCursor:: ds 3
wV32ArithStatus:: ds 1
wV32ArithExtension:: ds 1
wV32ArithMulInput:: ds 1
wV32ArithMulOperand:: ds 3
wV32ArithMulAcc:: ds 3
wV32ArithMulBits:: ds 1
wV32ArithDivisor:: ds 2
wV32ArithRemainder:: ds 2
wV32ArithDivByte:: ds 1
wV32ArithDivBit:: ds 1
wV32ArithDivQuotient:: ds 1
wV32ArithDivBits:: ds 1
wV32ArithChunkCount:: ds 1
wV32ArithChunkIndex:: ds 1
wV32ArithScanRemaining:: ds 2
wV32ArithOffsetWithin:: ds 2

SECTION "V32 small arithmetic chunks", WRAMX[$d200]
; Up to 48 forward chunks; each entry stores its 24-bit logical cursor.
wV32ArithChunkTable:: ds 192

SECTION "V32 small arithmetic capture", WRAMX[$d300]
; QA-only capture area; not part of the runtime SRAM arena.
wV32ArithCapture:: ds 302

SECTION "V32 small arithmetic", ROM0

; In-place multiplication by a small unsigned factor (0..5778).
; Input: slotOffset(24), length(16), capacity(16), factor(16).
; Output: updated length, status. Little-endian base-256.
V32MulSmall::
    xor a
    ld [wV32ArithStatus], a

    ; Reject factors above 5778 ($1692).
    ld a, [wV32ArithFactor+1]
    cp $16
    jr c, .factorBounded
    jp nz, .invalid
    ld a, [wV32ArithFactor]
    cp $93
    jp nc, .invalid
.factorBounded:
    ; Multiplication by zero yields the canonical zero value.
    ld a, [wV32ArithFactor]
    ld b, a
    ld a, [wV32ArithFactor+1]
    or b
    jr nz, .factorNonzero
    xor a
    ld [wV32ArithLength], a
    ld [wV32ArithLength+1], a
    ret
.factorNonzero:
    ; Empty input and multiplication by one are identity operations.
    ld a, [wV32ArithLength]
    ld b, a
    ld a, [wV32ArithLength+1]
    or b
    ret z
    ld a, [wV32ArithFactor+1]
    or a
    jr nz, .capacityCheck
    ld a, [wV32ArithFactor]
    cp 1
    ret z

.capacityCheck:
    ; Require length <= capacity-2 before mutating any input bytes.
    ld a, [wV32ArithCapacity]
    ld b, a
    ld a, [wV32ArithLength]
    ld c, a
    ld a, b
    sub c
    ld d, a
    ld a, [wV32ArithCapacity+1]
    ld b, a
    ld a, [wV32ArithLength+1]
    ld c, a
    ld a, b
    sbc a, c
    jp c, .invalid
    ld e, a
    or a
    jr nz, .capacityOk
    ld a, d
    cp 2
    jp c, .invalid
.capacityOk:
    ; Cursor = slotOffset; remaining = length; carry = 0.
    ld a, [wV32ArithSlotOffset]
    ld [wV32ArithCursor], a
    ld a, [wV32ArithSlotOffset+1]
    ld [wV32ArithCursor+1], a
    ld a, [wV32ArithSlotOffset+2]
    ld [wV32ArithCursor+2], a
    ld a, [wV32ArithLength]
    ld [wV32ArithRemaining], a
    ld a, [wV32ArithLength+1]
    ld [wV32ArithRemaining+1], a
    xor a
    ld [wV32ArithCarry], a
    ld [wV32ArithCarry+1], a

.mulChunkLoop:
    ld a, [wV32ArithRemaining]
    ld b, a
    ld a, [wV32ArithRemaining+1]
    or b
    jr z, .mulAppendCarry

    ; Cap the final partial chunk to the remaining slot length.
    ld a, [wV32ArithRemaining+1]
    or a
    jr nz, .mulMax256
    ld a, [wV32ArithRemaining]
    ld [wV32ArenaMaxChunk], a
    jr .mulReadChunk
.mulMax256:
    xor a
    ld [wV32ArenaMaxChunk], a
.mulReadChunk:
    call V32ArithSetArenaCursor
    call V32ArenaReadChunk
    ld a, [wV32ArenaStatus]
    or a
    jp nz, .dispatchFailure

    ; Process the returned 1..256-byte chunk from low to high.
    ld a, [wV32ArenaChunkLen]
    ld c, a
    ld a, [wV32ArenaChunkLen+1]
    ld b, a
    ld hl, wV32ArenaStage
.mulByteLoop:
    ld a, [hli]
    push hl
    push bc
    call V32MulSmallByte
    pop bc
    pop hl
    dec hl
    ld [hli], a
    dec bc
    ld a, b
    or c
    jr nz, .mulByteLoop

    call V32ArithSetArenaCursor
    call V32ArenaWriteChunk
    ld a, [wV32ArenaStatus]
    or a
    jr nz, .dispatchFailure
    call V32ArithAdvanceChunk
    jr .mulChunkLoop

.mulAppendCarry:
    ; Carry is < factor <= 5778, so at most two extension bytes are needed.
    ld a, [wV32ArithCarry+1]
    or a
    jr nz, .carryTwoBytes
    ld a, [wV32ArithCarry]
    or a
    jr z, .success
    ld a, 1
    ld [wV32ArithExtension], a
    ld a, [wV32ArithCarry]
    call V32ArithWriteByte
    ld a, [wV32ArenaStatus]
    or a
    jr nz, .dispatchFailure
    jr .updateLength

.carryTwoBytes:
    ld a, 2
    ld [wV32ArithExtension], a
    ld a, [wV32ArithCarry]
    call V32ArithWriteByte
    ld a, [wV32ArenaStatus]
    or a
    jr nz, .dispatchFailure
    ; Advance one logical byte for the high carry byte.
    ld hl, wV32ArithCursor
    inc [hl]
    jr nz, .carryHighCursorReady
    inc hl
    inc [hl]
    jr nz, .carryHighCursorReady
    inc hl
    inc [hl]
.carryHighCursorReady:
    ld a, [wV32ArithCarry+1]
    call V32ArithWriteByte
    ld a, [wV32ArenaStatus]
    or a
    jr nz, .dispatchFailure

.updateLength:
    ld a, [wV32ArithLength]
    ld b, a
    ld a, [wV32ArithExtension]
    add a, b
    ld [wV32ArithLength], a
    ld a, [wV32ArithLength+1]
    adc a, 0
    ld [wV32ArithLength+1], a
.success:
    xor a
    ld [wV32ArithStatus], a
    ret

.dispatchFailure:
    ld a, [wV32ArenaStatus]
    ld [wV32ArithStatus], a
    ret
.invalid:
    ld a, 2
    ld [wV32ArithStatus], a
    ret

; One byte step: acc = byte*factor + carry; return acc&255 and carry=acc>>8.
; Maximum acc is 1,479,167 (<2^21); the 24-bit accumulator is sufficient.
V32MulSmallByte:
    ld [wV32ArithMulInput], a
    ld a, [wV32ArithCarry]
    ld [wV32ArithMulAcc], a
    ld a, [wV32ArithCarry+1]
    ld [wV32ArithMulAcc+1], a
    xor a
    ld [wV32ArithMulAcc+2], a

    ld a, [wV32ArithFactor]
    ld [wV32ArithMulOperand], a
    ld a, [wV32ArithFactor+1]
    ld [wV32ArithMulOperand+1], a
    xor a
    ld [wV32ArithMulOperand+2], a
    ld a, 8
    ld [wV32ArithMulBits], a
.mulBit:
    ld a, [wV32ArithMulInput]
    srl a
    ld [wV32ArithMulInput], a
    jr nc, .mulNoAdd

    ld a, [wV32ArithMulAcc]
    ld b, a
    ld a, [wV32ArithMulOperand]
    add a, b
    ld [wV32ArithMulAcc], a
    ld a, [wV32ArithMulAcc+1]
    ld b, a
    ld a, [wV32ArithMulOperand+1]
    adc a, b
    ld [wV32ArithMulAcc+1], a
    ld a, [wV32ArithMulAcc+2]
    ld b, a
    ld a, [wV32ArithMulOperand+2]
    adc a, b
    ld [wV32ArithMulAcc+2], a

.mulNoAdd:
    ld a, [wV32ArithMulOperand]
    add a, a
    ld [wV32ArithMulOperand], a
    ld a, [wV32ArithMulOperand+1]
    rla
    ld [wV32ArithMulOperand+1], a
    ld a, [wV32ArithMulOperand+2]
    rla
    ld [wV32ArithMulOperand+2], a
    ld hl, wV32ArithMulBits
    dec [hl]
    jr nz, .mulBit

    ld a, [wV32ArithMulAcc+1]
    ld [wV32ArithCarry], a
    ld a, [wV32ArithMulAcc+2]
    ld [wV32ArithCarry+1], a
    ld a, [wV32ArithMulAcc]
    ret

; A=byte, write one byte at the current arithmetic cursor.
V32ArithWriteByte:
    ld [wV32ArenaStage], a
    call V32ArithSetArenaCursor
    ld a, 1
    ld [wV32ArenaMaxChunk], a
    call V32ArenaWriteChunk
    ret

; Copy arithmetic cursor into the dispatcher's logical cursor.
V32ArithSetArenaCursor:
    ld a, [wV32ArithCursor]
    ld [wV32ArenaCursor], a
    ld a, [wV32ArithCursor+1]
    ld [wV32ArenaCursor+1], a
    ld a, [wV32ArithCursor+2]
    ld [wV32ArenaCursor+2], a
    ret

; Advance cursor and decrement remaining by the last returned chunk length.
V32ArithAdvanceChunk:
    ld a, [wV32ArithCursor]
    ld b, a
    ld a, [wV32ArenaChunkLen]
    add a, b
    ld [wV32ArithCursor], a
    ld a, [wV32ArithCursor+1]
    ld b, a
    ld a, [wV32ArenaChunkLen+1]
    adc a, b
    ld [wV32ArithCursor+1], a
    ld a, [wV32ArithCursor+2]
    adc a, 0
    ld [wV32ArithCursor+2], a

    ld a, [wV32ArithRemaining]
    ld b, a
    ld a, [wV32ArenaChunkLen]
    ld c, a
    ld a, b
    sub c
    ld [wV32ArithRemaining], a
    ld a, [wV32ArithRemaining+1]
    ld b, a
    ld a, [wV32ArenaChunkLen+1]
    ld c, a
    ld a, b
    sbc a, c
    ld [wV32ArithRemaining+1], a
    ret

; Exact in-place division by divisor 1..5778.
; It builds a bounded list of forward chunk starts, preflights the remainder
; from high to low without writing SRAM, then repeats the pass to write quotient.
V32DivSmallExact::
    xor a
    ld [wV32ArithStatus], a

    ; Reject zero or divisors above 5778 ($1692).
    ld a, [wV32ArithDivisor]
    ld b, a
    ld a, [wV32ArithDivisor+1]
    ld c, a
    or b
    jp z, .invalid
    ld a, c
    cp $16
    jr c, .divisorBounded
    jp nz, .invalid
    ld a, [wV32ArithDivisor]
    cp $93
    jp nc, .invalid
.divisorBounded:
    ; Empty values divide exactly to zero.
    ld a, [wV32ArithLength]
    ld b, a
    ld a, [wV32ArithLength+1]
    or b
    jp z, .success

    ; Validate length <= capacity.
    ld a, [wV32ArithCapacity]
    ld b, a
    ld a, [wV32ArithLength]
    ld c, a
    ld a, b
    sub c
    ld a, [wV32ArithCapacity+1]
    ld b, a
    ld a, [wV32ArithLength+1]
    ld c, a
    ld a, b
    sbc a, c
    jp c, .invalid

    ; Build forward chunk-start table, max 48 entries.
    xor a
    ld [wV32ArithChunkCount], a
    ld a, [wV32ArithSlotOffset]
    ld [wV32ArithCursor], a
    ld a, [wV32ArithSlotOffset+1]
    ld [wV32ArithCursor+1], a
    ld a, [wV32ArithSlotOffset+2]
    ld [wV32ArithCursor+2], a
    ld a, [wV32ArithLength]
    ld [wV32ArithRemaining], a
    ld a, [wV32ArithLength+1]
    ld [wV32ArithRemaining+1], a

.buildChunkTable:
    ld a, [wV32ArithRemaining]
    ld b, a
    ld a, [wV32ArithRemaining+1]
    or b
    jr z, .chunkTableReady
    ld a, [wV32ArithChunkCount]
    cp 48
    jp nc, .invalid
    ld [wV32ArithChunkIndex], a
    ; Store a requested cap of min(remaining,256) with each chunk start.
    ld a, [wV32ArithRemaining+1]
    or a
    jr nz, .divMax256
    ld a, [wV32ArithRemaining]
    ld [wV32ArenaMaxChunk], a
    jr .divPrepareChunk
.divMax256:
    xor a
    ld [wV32ArenaMaxChunk], a
.divPrepareChunk:
    call V32ArithSetArenaCursor
    call V32ArenaPrepareChunk
    ld a, [wV32ArenaStatus]
    or a
    jp nz, .dispatchFailure
    call V32ArithChunkEntryPtr
    ld a, [wV32ArithCursor]
    ld [hli], a
    ld a, [wV32ArithCursor+1]
    ld [hli], a
    ld a, [wV32ArithCursor+2]
    ld [hli], a
    ld a, [wV32ArenaMaxChunk]
    ld [hl], a
    ld hl, wV32ArithChunkCount
    inc [hl]
    call V32ArithAdvanceChunk
    jr .buildChunkTable

.chunkTableReady:
    ; Pass 1: compute exact remainder only. Stage bytes are disposable.
    xor a
    ld [wV32ArithRemainder], a
    ld [wV32ArithRemainder+1], a
    ld a, [wV32ArithChunkCount]
    dec a
    ld [wV32ArithChunkIndex], a
.preflightChunk:
    call V32ArithLoadChunkEntry
    call V32ArenaReadChunk
    ld a, [wV32ArenaStatus]
    or a
    jp nz, .dispatchFailure
    call V32ArithDivProcessChunk
    ld a, [wV32ArithChunkIndex]
    or a
    jr z, .preflightDone
    dec a
    ld [wV32ArithChunkIndex], a
    jr .preflightChunk

.preflightDone:
    ld a, [wV32ArithRemainder]
    ld b, a
    ld a, [wV32ArithRemainder+1]
    or b
    jp nz, .nonExact

    ; Pass 2: exact remainder is zero; write quotient chunks in place.
    xor a
    ld [wV32ArithRemainder], a
    ld [wV32ArithRemainder+1], a
    ld a, [wV32ArithChunkCount]
    dec a
    ld [wV32ArithChunkIndex], a
.writeChunk:
    call V32ArithLoadChunkEntry
    call V32ArenaReadChunk
    ld a, [wV32ArenaStatus]
    or a
    jp nz, .dispatchFailure
    call V32ArithDivProcessChunk
    call V32ArenaWriteChunk
    ld a, [wV32ArenaStatus]
    or a
    jp nz, .dispatchFailure
    ld a, [wV32ArithChunkIndex]
    or a
    jr z, .trimQuotient
    dec a
    ld [wV32ArithChunkIndex], a
    jr .writeChunk

.trimQuotient:
    ; Normalize length by finding the highest nonzero quotient byte.
    ld a, [wV32ArithChunkCount]
    dec a
    ld [wV32ArithChunkIndex], a
.trimChunk:
    call V32ArithLoadChunkEntry
    call V32ArenaReadChunk
    ld a, [wV32ArenaStatus]
    or a
    jp nz, .dispatchFailure

    ; offsetWithin = chunkCursor - slotOffset (must fit 16 bits).
    ld a, [wV32ArenaCursor]
    ld b, a
    ld a, [wV32ArithSlotOffset]
    ld c, a
    ld a, b
    sub c
    ld [wV32ArithOffsetWithin], a
    ld a, [wV32ArenaCursor+1]
    ld b, a
    ld a, [wV32ArithSlotOffset+1]
    ld c, a
    ld a, b
    sbc a, c
    ld [wV32ArithOffsetWithin+1], a
    ld a, [wV32ArenaCursor+2]
    ld b, a
    ld a, [wV32ArithSlotOffset+2]
    ld c, a
    ld a, b
    sbc a, c
    or a
    jr nz, .invalid

    ; Scan this chunk from its most significant byte down.
    ld a, [wV32ArenaChunkLen]
    ld [wV32ArithScanRemaining], a
    ld a, [wV32ArenaChunkLen+1]
    ld [wV32ArithScanRemaining+1], a
    ld a, [wV32ArenaChunkLen]
    dec a
    ld e, a
    ld d, 0
    ld hl, wV32ArenaStage
    add hl, de
.scanQuotientByte:
    ld a, [hl]
    or a
    jr nz, .trimFound
    dec hl
    ld a, [wV32ArithScanRemaining]
    sub 1
    ld [wV32ArithScanRemaining], a
    ld a, [wV32ArithScanRemaining+1]
    sbc a, 0
    ld [wV32ArithScanRemaining+1], a
    ld a, [wV32ArithScanRemaining]
    ld b, a
    ld a, [wV32ArithScanRemaining+1]
    or b
    jr nz, .scanQuotientByte

    ; Entire chunk was zero; inspect the preceding chunk.
    ld a, [wV32ArithChunkIndex]
    or a
    jr z, .allZero
    dec a
    ld [wV32ArithChunkIndex], a
    jr .trimChunk

.trimFound:
    ; New length = offsetWithin + number of bytes through the nonzero byte.
    ld a, [wV32ArithOffsetWithin]
    ld b, a
    ld a, [wV32ArithScanRemaining]
    add a, b
    ld [wV32ArithLength], a
    ld a, [wV32ArithOffsetWithin+1]
    ld b, a
    ld a, [wV32ArithScanRemaining+1]
    adc a, b
    ld [wV32ArithLength+1], a
    jr .success

.allZero:
    xor a
    ld [wV32ArithLength], a
    ld [wV32ArithLength+1], a
.success:
    xor a
    ld [wV32ArithStatus], a
    ret

.nonExact:
    ld a, 4
    ld [wV32ArithStatus], a
    ret
.dispatchFailure:
    ld a, [wV32ArenaStatus]
    ld [wV32ArithStatus], a
    ret
.invalid:
    ld a, 2
    ld [wV32ArithStatus], a
    ret

; HL = chunk-table entry for wV32ArithChunkIndex (3-byte cursor).
V32ArithChunkEntryPtr:
    ld a, [wV32ArithChunkIndex]
    add a, a
    add a, a
    ld e, a
    ld d, 0
    ld hl, wV32ArithChunkTable
    add hl, de
    ret

; Load a chunk cursor and request a full bounded chunk (dispatcher caps it).
V32ArithLoadChunkEntry:
    call V32ArithChunkEntryPtr
    ld a, [hli]
    ld [wV32ArenaCursor], a
    ld a, [hli]
    ld [wV32ArenaCursor+1], a
    ld a, [hli]
    ld [wV32ArenaCursor+2], a
    ld a, [hl]
    ld [wV32ArenaMaxChunk], a
    ret

; Process a loaded chunk from high byte to low byte, replacing stage with quotient.
V32ArithDivProcessChunk:
    ld a, [wV32ArenaChunkLen]
    dec a
    ld e, a
    ld d, 0
    ld hl, wV32ArenaStage
    add hl, de
    ld a, [wV32ArenaChunkLen]
    ld c, a
    ld a, [wV32ArenaChunkLen+1]
    ld b, a
.divProcessByte:
    ld a, [hl]
    push hl
    push bc
    call V32ArithDivByte
    pop bc
    pop hl
    ld [hl], a
    dec hl
    dec bc
    ld a, b
    or c
    jr nz, .divProcessByte
    ret

; One long-division digit: input A, remainder<d; return quotient byte in A.
V32ArithDivByte:
    ld [wV32ArithDivByte], a
    xor a
    ld [wV32ArithDivQuotient], a
    ld a, 8
    ld [wV32ArithDivBits], a
.divBit:
    ; Extract the next input bit (MSB first).
    ld a, [wV32ArithDivByte]
    sla a
    ld [wV32ArithDivByte], a
    ld a, 0
    adc a, 0
    ld [wV32ArithDivBit], a

    ; remainder = remainder*2 + inputBit.
    ld a, [wV32ArithRemainder]
    add a, a
    ld [wV32ArithRemainder], a
    ld a, [wV32ArithRemainder+1]
    rla
    ld [wV32ArithRemainder+1], a
    ld a, [wV32ArithRemainder]
    ld b, a
    ld a, [wV32ArithDivBit]
    add a, b
    ld [wV32ArithRemainder], a
    jr nc, .remainderReady
    ld a, [wV32ArithRemainder+1]
    inc a
    ld [wV32ArithRemainder+1], a
.remainderReady:
    ; Shift the quotient and subtract divisor when remainder >= divisor.
    ld a, [wV32ArithDivQuotient]
    add a, a
    ld [wV32ArithDivQuotient], a
    ld a, [wV32ArithDivisor+1]
    ld b, a
    ld a, [wV32ArithRemainder+1]
    cp b
    jr c, .noSubtract
    jr nz, .subtractDivisor
    ld a, [wV32ArithDivisor]
    ld b, a
    ld a, [wV32ArithRemainder]
    cp b
    jr c, .noSubtract
.subtractDivisor:
    ld a, [wV32ArithRemainder]
    ld b, a
    ld a, [wV32ArithDivisor]
    ld c, a
    ld a, b
    sub c
    ld [wV32ArithRemainder], a
    ld a, [wV32ArithRemainder+1]
    ld b, a
    ld a, [wV32ArithDivisor+1]
    ld c, a
    ld a, b
    sbc a, c
    ld [wV32ArithRemainder+1], a
    ld a, [wV32ArithDivQuotient]
    inc a
    ld [wV32ArithDivQuotient], a
.noSubtract:
    ld hl, wV32ArithDivBits
    dec [hl]
    jr nz, .divBit
    ld a, [wV32ArithDivQuotient]
    ret
