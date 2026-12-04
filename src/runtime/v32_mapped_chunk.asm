; Stage 1 V32 owner-mapped chunk orchestration.
; Inputs are little-endian 24-bit logical offsets and length, plus exact
; allocated bank counts for the source and destination owners.
; Add/Sub operate in-place on destination, with carry/borrow chained across
; 256-byte chunks and physical-bank boundaries.
; Status: 0 success, 2 invalid descriptor/partial overlap, 3 owner/index absent.
; Exact source==destination alias is supported by staging each chunk in WRAM.
; Partial overlap is rejected before any destination write.
; Requires SRAMEnable, serialized caller, and no interrupts/lease mutation.
; The bank maps are resolved once per operation, never by the byte hot path.

SECTION "V32 mapped chunk state", WRAM0
wV32SrcOwner:: ds 1
wV32DstOwner:: ds 1
wV32SrcBankCount:: ds 1
wV32DstBankCount:: ds 1
wV32SrcOffset:: ds 3
wV32DstOffset:: ds 3
wV32Length:: ds 3
wV32Carry:: ds 1
wV32Status:: ds 1
wV32Operation:: ds 1
wV32SrcEnd:: ds 3
wV32DstEnd:: ds 3
wV32TmpOffset:: ds 3
wV32SrcCursor:: ds 3
wV32DstCursor:: ds 3
wV32Remaining:: ds 3
wV32ChunkLenLo:: ds 1
wV32ChunkLenHi:: ds 1
wV32SrcBankMap:: ds 13
wV32DstBankMap:: ds 13
wV32ResolveOwner:: ds 1
wV32ResolveCount:: ds 1
wV32ResolveIndex:: ds 1
wV32ResolveMapPtr:: ds 2
wV32ResolveCalls:: ds 1
wV32ChunkCount:: ds 2
wV32Stage:: ds 256

SECTION "V32 mapped chunk orchestration", ROM0

V32MappedAdd::
    xor a
    ld [wV32Operation], a
    jp V32MappedRun

V32MappedSub::
    ld a, 1
    ld [wV32Operation], a
    jp V32MappedRun

V32MappedRun::
    ld a, 2
    ld [wV32Status], a
    xor a
    ld [wV32ResolveCalls], a
    ld [wV32ChunkCount], a
    ld [wV32ChunkCount+1], a

    ld a, [wV32Carry]
    cp 2
    jp nc, .invalid

    ld a, [wV32SrcBankCount]
    or a
    jp z, .invalid
    cp 14
    jp nc, .invalid
    ld a, [wV32DstBankCount]
    or a
    jp z, .invalid
    cp 14
    jp nc, .invalid

    ; A zero-length operation is a no-op, but both owners are still checked.
    ld a, [wV32Length]
    ld b, a
    ld a, [wV32Length+1]
    or b
    ld b, a
    ld a, [wV32Length+2]
    or b
    jp z, .zeroLength

    ; Compute source end = source offset + length, rejecting 24-bit overflow.
    ld a, [wV32SrcOffset]
    ld b, a
    ld a, [wV32Length]
    add a, b
    ld [wV32SrcEnd], a
    ld a, [wV32SrcOffset+1]
    ld b, a
    ld a, [wV32Length+1]
    adc a, b
    ld [wV32SrcEnd+1], a
    ld a, [wV32SrcOffset+2]
    ld b, a
    ld a, [wV32Length+2]
    adc a, b
    ld [wV32SrcEnd+2], a
    jp c, .invalid
    ld a, [wV32SrcEnd+2]
    cp 2
    jp nc, .invalid

    ; Compute destination end = destination offset + length.
    ld a, [wV32DstOffset]
    ld b, a
    ld a, [wV32Length]
    add a, b
    ld [wV32DstEnd], a
    ld a, [wV32DstOffset+1]
    ld b, a
    ld a, [wV32Length+1]
    adc a, b
    ld [wV32DstEnd+1], a
    ld a, [wV32DstOffset+2]
    ld b, a
    ld a, [wV32Length+2]
    adc a, b
    ld [wV32DstEnd+2], a
    jp c, .invalid
    ld a, [wV32DstEnd+2]
    cp 2
    jp nc, .invalid

    ; Last byte of each range must belong to the supplied owner bank count.
    ld a, [wV32SrcEnd]
    sub 1
    ld [wV32TmpOffset], a
    ld a, [wV32SrcEnd+1]
    sbc a, 0
    ld [wV32TmpOffset+1], a
    ld a, [wV32SrcEnd+2]
    sbc a, 0
    ld [wV32TmpOffset+2], a
    ld hl, wV32TmpOffset
    call V32GetBankIndex
    ld b, a
    ld a, [wV32SrcBankCount]
    cp b
    jp c, .invalid
    jp z, .invalid

    ld a, [wV32DstEnd]
    sub 1
    ld [wV32TmpOffset], a
    ld a, [wV32DstEnd+1]
    sbc a, 0
    ld [wV32TmpOffset+1], a
    ld a, [wV32DstEnd+2]
    sbc a, 0
    ld [wV32TmpOffset+2], a
    ld hl, wV32TmpOffset
    call V32GetBankIndex
    ld b, a
    ld a, [wV32DstBankCount]
    cp b
    jp c, .invalid
    jp z, .invalid

    ; Same-owner exact alias is safe; any partial overlap is rejected.
    ld a, [wV32SrcOwner]
    ld b, a
    ld a, [wV32DstOwner]
    cp b
    jr nz, .overlapOk
    ld hl, wV32SrcOffset
    ld de, wV32DstOffset
    call V32Compare24
    or a
    jr z, .overlapOk
    ld hl, wV32SrcOffset
    ld de, wV32DstEnd
    call V32Compare24
    cp 1
    jr nz, .overlapOk
    ld hl, wV32DstOffset
    ld de, wV32SrcEnd
    call V32Compare24
    cp 1
    jp z, .invalid
.overlapOk:

    ; Resolve each physical bank once before any destination mutation.
    ld a, [wV32SrcOwner]
    ld [wV32ResolveOwner], a
    ld a, [wV32SrcBankCount]
    ld [wV32ResolveCount], a
    ld hl, wV32SrcBankMap
    ld a, l
    ld [wV32ResolveMapPtr], a
    ld a, h
    ld [wV32ResolveMapPtr+1], a
    call V32ResolveBanks
    or a
    jp nz, .ownerError

    ld a, [wV32DstOwner]
    ld [wV32ResolveOwner], a
    ld a, [wV32DstBankCount]
    ld [wV32ResolveCount], a
    ld hl, wV32DstBankMap
    ld a, l
    ld [wV32ResolveMapPtr], a
    ld a, h
    ld [wV32ResolveMapPtr+1], a
    call V32ResolveBanks
    or a
    jp nz, .ownerError

    ; Preserve caller descriptors; the operation advances private cursors.
    ld a, [wV32SrcOffset]
    ld [wV32SrcCursor], a
    ld a, [wV32SrcOffset+1]
    ld [wV32SrcCursor+1], a
    ld a, [wV32SrcOffset+2]
    ld [wV32SrcCursor+2], a
    ld a, [wV32DstOffset]
    ld [wV32DstCursor], a
    ld a, [wV32DstOffset+1]
    ld [wV32DstCursor+1], a
    ld a, [wV32DstOffset+2]
    ld [wV32DstCursor+2], a
    ld a, [wV32Length]
    ld [wV32Remaining], a
    ld a, [wV32Length+1]
    ld [wV32Remaining+1], a
    ld a, [wV32Length+2]
    ld [wV32Remaining+2], a

.loop:
    ; Stop when the 24-bit remaining length reaches zero.
    ld a, [wV32Remaining]
    ld b, a
    ld a, [wV32Remaining+1]
    or b
    ld b, a
    ld a, [wV32Remaining+2]
    or b
    jp z, .done

    ; Start with 256 bytes, then cap by remaining length and both bank ends.
    xor a
    ld [wV32ChunkLenLo], a
    ld a, 1
    ld [wV32ChunkLenHi], a
    ld a, [wV32Remaining+2]
    or a
    jr nz, .limitSource
    ld a, [wV32Remaining+1]
    or a
    jr nz, .limitSource
    ld a, [wV32Remaining]
    or a
    jp z, .done
    ld [wV32ChunkLenLo], a
    xor a
    ld [wV32ChunkLenHi], a

.limitSource:
    ld hl, wV32SrcCursor
    call V32LimitChunkAtBankEnd
    ld hl, wV32DstCursor
    call V32LimitChunkAtBankEnd

    ; Select source bank from the pre-resolved map and stage source bytes in WRAM.
    ld hl, wV32SrcCursor
    call V32GetBankIndex
    ld c, a
    ld b, 0
    ld hl, wV32SrcBankMap
    add hl, bc
    ld a, [hl]
    call SRAMSelectBank
    ld a, [wV32SrcCursor+1]
    and $1f
    or $a0
    ld h, a
    ld a, [wV32SrcCursor]
    ld l, a
    ld de, wV32Stage
    ld a, [wV32ChunkLenLo]
    ld b, a
    call V32StageCopy

    ; Select destination bank and apply the same carry/borrow to this chunk.
    ld hl, wV32DstCursor
    call V32GetBankIndex
    ld c, a
    ld b, 0
    ld hl, wV32DstBankMap
    add hl, bc
    ld a, [hl]
    call SRAMSelectBank
    ld a, [wV32DstCursor+1]
    and $1f
    or $a0
    ld h, a
    ld a, [wV32DstCursor]
    ld l, a
    ld de, wV32Stage
    ld a, [wV32ChunkLenLo]
    ld b, a
    ld a, [wV32Operation]
    or a
    jr nz, .subtract
    ld a, [wV32Carry]
    rra
    call V32AddChunk
    jr .captureCarry
.subtract:
    ld a, [wV32Carry]
    rra
    call V32SubChunk
.captureCarry:
    ld a, 0
    adc a, 0
    ld [wV32Carry], a

    ; Advance both cursors by the 16-bit chunk length (256 is 01:00).
    ld a, [wV32SrcCursor]
    ld b, a
    ld a, [wV32ChunkLenLo]
    add a, b
    ld [wV32SrcCursor], a
    ld a, [wV32SrcCursor+1]
    ld b, a
    ld a, [wV32ChunkLenHi]
    adc a, b
    ld [wV32SrcCursor+1], a
    ld a, [wV32SrcCursor+2]
    adc a, 0
    ld [wV32SrcCursor+2], a

    ld a, [wV32DstCursor]
    ld b, a
    ld a, [wV32ChunkLenLo]
    add a, b
    ld [wV32DstCursor], a
    ld a, [wV32DstCursor+1]
    ld b, a
    ld a, [wV32ChunkLenHi]
    adc a, b
    ld [wV32DstCursor+1], a
    ld a, [wV32DstCursor+2]
    adc a, 0
    ld [wV32DstCursor+2], a

    ; Subtract the chunk length from the 24-bit remaining count.
    ld a, [wV32Remaining]
    ld b, a
    ld a, [wV32ChunkLenLo]
    ld c, a
    ld a, b
    sub c
    ld [wV32Remaining], a
    ld a, [wV32Remaining+1]
    ld b, a
    ld a, [wV32ChunkLenHi]
    ld c, a
    ld a, b
    sbc a, c
    ld [wV32Remaining+1], a
    ld a, [wV32Remaining+2]
    sbc a, 0
    ld [wV32Remaining+2], a

    ld hl, wV32ChunkCount
    inc [hl]
    jp nz, .loop
    inc hl
    inc [hl]
    jp .loop

.done:
    xor a
    ld [wV32Status], a
    ret

.zeroLength:
    ld a, [wV32SrcOwner]
    ld [wV32ResolveOwner], a
    ld a, [wV32SrcBankCount]
    ld [wV32ResolveCount], a
    ld hl, wV32SrcBankMap
    ld a, l
    ld [wV32ResolveMapPtr], a
    ld a, h
    ld [wV32ResolveMapPtr+1], a
    call V32ResolveBanks
    or a
    jr nz, .ownerError
    ld a, [wV32DstOwner]
    ld [wV32ResolveOwner], a
    ld a, [wV32DstBankCount]
    ld [wV32ResolveCount], a
    ld hl, wV32DstBankMap
    ld a, l
    ld [wV32ResolveMapPtr], a
    ld a, h
    ld [wV32ResolveMapPtr+1], a
    call V32ResolveBanks
    or a
    jr nz, .ownerError
    xor a
    ld [wV32Status], a
    ret

.ownerError:
    ld [wV32Status], a
    ret
.invalid:
    ld a, 2
    ld [wV32Status], a
    ret

; Resolve owner bank indexes 0..count-1 into the supplied WRAM bank map.
; Input: wV32ResolveOwner, wV32ResolveCount, wV32ResolveMapPtr.
; Output: A=status. This is the only owner-table scan in the chunk operation.
V32ResolveBanks::
    xor a
    ld [wV32ResolveIndex], a
.loop:
    ld a, [wV32ResolveOwner]
    ld [wOwnerRequest], a
    ld a, [wV32ResolveIndex]
    ld [wOwnerSelectIndex], a
    call OwnerLeaseSelectBank
    ld a, [wOwnerStatus]
    or a
    jr nz, .return

    ld a, [wV32ResolveMapPtr]
    ld l, a
    ld a, [wV32ResolveMapPtr+1]
    ld h, a
    ld a, [wV32ResolveIndex]
    ld c, a
    ld b, 0
    add hl, bc
    ld a, [wOwnerSelectedBank]
    ld [hl], a

    ld a, [wV32ResolveCalls]
    inc a
    ld [wV32ResolveCalls], a
    ld a, [wV32ResolveIndex]
    inc a
    ld [wV32ResolveIndex], a
    ld b, a
    ld a, [wV32ResolveCount]
    cp b
    jr nz, .loop
    xor a
.return:
    ret

; HL points to a little-endian 24-bit logical offset.
; Return A = floor(offset / 8192).
V32GetBankIndex::
    inc hl
    ld a, [hli]
    srl a
    srl a
    srl a
    srl a
    srl a
    ld b, a
    ld a, [hl]
    add a, a
    add a, a
    add a, a
    add a, b
    ret

; Compare little-endian 24-bit values at HL (left) and DE (right).
; Return A=0 equal, A=1 left<right, A=2 left>right.
V32Compare24::
    inc hl
    inc hl
    inc de
    inc de
    ld a, [hl]
    ld b, a
    ld a, [de]
    cp b
    jr c, .greater
    jr nz, .less
    dec hl
    dec de
    ld a, [hl]
    ld b, a
    ld a, [de]
    cp b
    jr c, .greater
    jr nz, .less
    dec hl
    dec de
    ld a, [hl]
    ld b, a
    ld a, [de]
    cp b
    jr c, .greater
    jr nz, .less
    xor a
    ret
.less:
    ld a, 1
    ret
.greater:
    ld a, 2
    ret

; HL points to a little-endian logical cursor. Cap chunk length at the
; next 8-KiB boundary. Chunk length 256 is encoded as high=1, low=0.
V32LimitChunkAtBankEnd::
    inc hl
    ld a, [hl]
    and $1f
    cp $1f
    ret nz
    dec hl
    ld a, [hl]
    cpl
    inc a
    ret z
    ld b, a
    ld a, [wV32ChunkLenHi]
    or a
    jr nz, .set
    ld a, [wV32ChunkLenLo]
    cp b
    ret c
.set:
    ld a, b
    ld [wV32ChunkLenLo], a
    xor a
    ld [wV32ChunkLenHi], a
    ret

; B=0 means 256 bytes. Source is SRAM at HL; destination is WRAM at DE.
V32StageCopy::
    ld a, [hli]
    ld [de], a
    inc de
    dec b
    jr nz, V32StageCopy
    ret
