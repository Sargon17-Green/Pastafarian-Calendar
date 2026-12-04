; V32 arena dispatcher — isolated candidate, not a calendar Native gate.
; The caller supplies a trusted, immutable descriptor table with 1..14 rows,
; each row: owner(u8), owner-relative offset(LE24), segment length(LE24).
; Three distinct owner groups are resolved once into a cached physical-bank
; map. Every chunk rechecks the 16-bit lease generation and the bank owner tag.
; Read/Write return one contiguous chunk, capped at 256 bytes, the descriptor
; end, and the 8-KiB bank end. The caller advances the logical cursor.
; No owner-table scan occurs in the chunk hot path.
; Contract: SRAM enabled; serialized caller; no lease mutation during a chunk;
; call V32ArenaInvalidateSelection after any external SRAMSelectBank.
; Status: 0 success, 2 invalid descriptor/owner/index, 3 stale/missing lease.
; This module does not implement the BigInt count algorithm or Native publish.

SECTION "V32 arena dispatcher state", WRAMX[$d000]
wV32ArenaTablePtr:: ds 2
wV32ArenaRows:: ds 1
wV32ArenaCursor:: ds 3
wV32ArenaMaxChunk:: ds 1
wV32ArenaChunkLen:: ds 2
wV32ArenaDescriptor:: ds 2
wV32ArenaDelta:: ds 3
wV32ArenaOwnerOffset:: ds 3
wV32ArenaSegmentRemaining:: ds 3
wV32ArenaBankOffset:: ds 2
wV32ArenaBankIndex:: ds 1
wV32ArenaOwner:: ds 1
wV32ArenaPhysicalBank:: ds 1
wV32ArenaSramPtr:: ds 2
wV32ArenaStatus:: ds 1
wV32ArenaOwnerIds:: ds 3
wV32ArenaOwnerCounts:: ds 3
wV32ArenaOwnerMapOffsets:: ds 3
wV32ArenaBankMap:: ds 13
wV32ArenaEpoch:: ds 2
wV32ArenaResolveCalls:: ds 1
wV32ArenaSelectCalls:: ds 2
wV32ArenaLastBank:: ds 1
wV32ArenaReady:: ds 1
wV32ArenaResolveSlot:: ds 1
wV32ArenaResolveIndex:: ds 1
wV32ArenaResolveOwner:: ds 1
wV32ArenaResolveCount:: ds 1
wV32ArenaResolveMapOffset:: ds 1
wV32ArenaResolveTotal:: ds 1
wV32ArenaResolveNewTotal:: ds 1
wV32ArenaLookupOwner:: ds 1
wV32ArenaLookupIndex:: ds 1
wV32ArenaLookupCount:: ds 1
wV32ArenaLookupOffset:: ds 1
wV32ArenaStage:: ds 256

SECTION "V32 arena dispatcher", ROM0

; Capture and resolve the three owner groups:
; owner IDs/counts/map offsets must be distinct and packed contiguously.
; Input arrays: wV32ArenaOwnerIds[3], OwnerCounts[3], OwnerMapOffsets[3].
; Output: wV32ArenaBankMap, wV32ArenaEpoch, status.
V32ArenaResolveOwners::
    xor a
    ld [wV32ArenaReady], a
    ld [wV32ArenaResolveCalls], a
    ld [wV32ArenaSelectCalls], a
    ld [wV32ArenaSelectCalls+1], a
    ld [wV32ArenaResolveTotal], a
    ld [wV32ArenaResolveSlot], a
    ld a, $ff
    ld [wV32ArenaLastBank], a
    ld a, 2
    ld [wV32ArenaStatus], a

    ; Reject zero, reserved, duplicate, or out-of-range owner IDs.
    ld a, [wV32ArenaOwnerIds]
    or a
    jr z, .invalid
    cp 254
    jr nc, .invalid
    ld b, a
    ld a, [wV32ArenaOwnerIds+1]
    or a
    jr z, .invalid
    cp 254
    jr nc, .invalid
    cp b
    jr z, .invalid
    ld c, a
    ld a, [wV32ArenaOwnerIds+2]
    or a
    jr z, .invalid
    cp 254
    jr nc, .invalid
    cp b
    jr z, .invalid
    cp c
    jr z, .invalid

    ; Snapshot the generation before any owner-map resolution.
    ld a, [wLeaseEpoch]
    ld [wV32ArenaEpoch], a
    ld a, [wLeaseEpoch+1]
    ld [wV32ArenaEpoch+1], a

.slot:
    ld a, [wV32ArenaResolveSlot]
    cp 3
    jr z, .resolved
    ld c, a
    ld b, 0
    ld hl, wV32ArenaOwnerIds
    add hl, bc
    ld a, [hl]
    ld [wV32ArenaResolveOwner], a
    ld hl, wV32ArenaOwnerCounts
    add hl, bc
    ld a, [hl]
    or a
    jr z, .invalid
    cp 14
    jr nc, .invalid
    ld [wV32ArenaResolveCount], a
    ld hl, wV32ArenaOwnerMapOffsets
    add hl, bc
    ld a, [hl]
    ld [wV32ArenaResolveMapOffset], a
    ld b, a
    ld a, [wV32ArenaResolveTotal]
    cp b
    jr nz, .invalid
    ld a, [wV32ArenaResolveCount]
    ld b, a
    ld a, [wV32ArenaResolveTotal]
    add a, b
    cp 14
    jr nc, .invalid
    ld [wV32ArenaResolveNewTotal], a
    xor a
    ld [wV32ArenaResolveIndex], a

.resolveIndex:
    ld a, [wV32ArenaResolveOwner]
    ld [wOwnerRequest], a
    ld a, [wV32ArenaResolveIndex]
    ld [wOwnerSelectIndex], a
    call OwnerLeaseSelectBank
    ld a, [wOwnerStatus]
    or a
    jr nz, .ownerError
    ld a, [wOwnerSelectedBank]
    cp 3
    jr c, .ownerError
    cp 16
    jr nc, .ownerError
    ld [wV32ArenaPhysicalBank], a

    ; Store the resolved physical bank at mapOffset + ownerIndex.
    ld a, [wV32ArenaResolveMapOffset]
    ld b, a
    ld a, [wV32ArenaResolveIndex]
    add a, b
    ld c, a
    ld b, 0
    ld hl, wV32ArenaBankMap
    add hl, bc
    ld a, [wV32ArenaPhysicalBank]
    ld [hl], a
    ld hl, wV32ArenaResolveCalls
    inc [hl]

    ld a, [wV32ArenaResolveIndex]
    inc a
    ld [wV32ArenaResolveIndex], a
    ld b, a
    ld a, [wV32ArenaResolveCount]
    cp b
    jr nz, .resolveIndex

    ld a, [wV32ArenaResolveNewTotal]
    ld [wV32ArenaResolveTotal], a
    ld hl, wV32ArenaResolveSlot
    inc [hl]
    jr .slot

.resolved:
    ld a, [wV32ArenaResolveTotal]
    or a
    jr z, .invalid
    call V32ArenaCheckEpoch
    or a
    jr nz, .stale
    ld a, 1
    ld [wV32ArenaReady], a
    xor a
    ld [wV32ArenaStatus], a
    ret

.ownerError:
    ld a, 3
    ld [wV32ArenaStatus], a
    ret
.stale:
    ld a, 3
    ld [wV32ArenaStatus], a
    ret
.invalid:
    ld a, 2
    ld [wV32ArenaStatus], a
    ret

; A=0 if the captured generation is current, otherwise A=3.
V32ArenaCheckEpoch::
    ld a, [wLeaseEpoch]
    ld b, a
    ld a, [wV32ArenaEpoch]
    cp b
    jr nz, .stale
    ld a, [wLeaseEpoch+1]
    ld b, a
    ld a, [wV32ArenaEpoch+1]
    cp b
    jr nz, .stale
    xor a
    ret
.stale:
    ld a, 3
    ret

; A=owner ID, C=owner-relative bank index.
; Selects a cached physical bank only after generation and tag validation.
; Return A=status; wV32ArenaPhysicalBank receives the physical bank on success.
V32ArenaSelectCached::
    ld [wV32ArenaLookupOwner], a
    ld a, c
    ld [wV32ArenaLookupIndex], a
    ld a, [wV32ArenaReady]
    or a
    jr z, .invalid
    call V32ArenaCheckEpoch
    or a
    jr nz, .stale

    ld a, [wV32ArenaOwnerIds]
    ld b, a
    ld a, [wV32ArenaLookupOwner]
    cp b
    jr z, .slot0
    ld a, [wV32ArenaOwnerIds+1]
    ld b, a
    ld a, [wV32ArenaLookupOwner]
    cp b
    jr z, .slot1
    ld a, [wV32ArenaOwnerIds+2]
    ld b, a
    ld a, [wV32ArenaLookupOwner]
    cp b
    jr z, .slot2
    jr .invalid

.slot0:
    ld a, [wV32ArenaOwnerCounts]
    ld [wV32ArenaLookupCount], a
    ld a, [wV32ArenaOwnerMapOffsets]
    ld [wV32ArenaLookupOffset], a
    jr .map
.slot1:
    ld a, [wV32ArenaOwnerCounts+1]
    ld [wV32ArenaLookupCount], a
    ld a, [wV32ArenaOwnerMapOffsets+1]
    ld [wV32ArenaLookupOffset], a
    jr .map
.slot2:
    ld a, [wV32ArenaOwnerCounts+2]
    ld [wV32ArenaLookupCount], a
    ld a, [wV32ArenaOwnerMapOffsets+2]
    ld [wV32ArenaLookupOffset], a

.map:
    ld a, [wV32ArenaLookupIndex]
    ld b, a
    ld a, [wV32ArenaLookupCount]
    cp b
    jr c, .invalid
    jr z, .invalid
    ld a, [wV32ArenaLookupOffset]
    add a, b
    ld c, a
    ld b, 0
    ld hl, wV32ArenaBankMap
    add hl, bc
    ld a, [hl]
    cp 3
    jr c, .stale
    cp 16
    jr nc, .stale
    ld [wV32ArenaPhysicalBank], a

    ; The tag check catches direct table corruption even if the epoch is intact.
    ld c, a
    ld b, 0
    ld hl, wLeaseTable
    add hl, bc
    ld a, [hl]
    ld b, a
    ld a, [wV32ArenaLookupOwner]
    add a, 2
    cp b
    jr nz, .stale

    ld a, [wV32ArenaPhysicalBank]
    ld b, a
    ld a, [wV32ArenaLastBank]
    cp b
    jr z, .selected
    ld a, b
    call SRAMSelectBank
    ld a, b
    ld [wV32ArenaLastBank], a
    ld hl, wV32ArenaSelectCalls
    inc [hl]
    jr nz, .selected
    inc hl
    inc [hl]
.selected:
    xor a
    ld [wV32ArenaStatus], a
    ret
.invalid:
    ld a, 2
    ld [wV32ArenaStatus], a
    ret
.stale:
    ld a, 3
    ld [wV32ArenaStatus], a
    ret

; Invalidate the selected-bank cache after any external SRAMSelectBank call.
V32ArenaInvalidateSelection::
    ld a, $ff
    ld [wV32ArenaLastBank], a
    ret

; Prepare one contiguous chunk at wV32ArenaCursor.
; wV32ArenaMaxChunk=0 means 256; otherwise 1..255.
; On success: wV32ArenaChunkLen, wV32ArenaSramPtr and selected bank are set.
V32ArenaPrepareChunk::
    ld a, 2
    ld [wV32ArenaStatus], a
    ld a, [wV32ArenaRows]
    or a
    jr z, .invalid
    cp 15
    jr nc, .invalid
    ld a, [wV32ArenaTablePtr]
    ld b, a
    ld a, [wV32ArenaTablePtr+1]
    or b
    jr z, .invalid
    call V32ArenaCheckEpoch
    or a
    jr nz, .stale

    ; V32ArenaLocate input is A:DE=cursor, B=row count, HL=table pointer.
    ld a, [wV32ArenaTablePtr]
    ld l, a
    ld a, [wV32ArenaTablePtr+1]
    ld h, a
    ld a, [wV32ArenaRows]
    ld b, a
    ld a, [wV32ArenaCursor]
    ld e, a
    ld a, [wV32ArenaCursor+1]
    ld d, a
    ld a, [wV32ArenaCursor+2]
    call V32ArenaLocate
    jr c, .invalid

    ; Preserve descriptor pointer and within-segment delta.
    ld [wV32ArenaDelta+2], a
    ld a, l
    ld [wV32ArenaDescriptor], a
    ld a, h
    ld [wV32ArenaDescriptor+1], a
    ld a, e
    ld [wV32ArenaDelta], a
    ld a, d
    ld [wV32ArenaDelta+1], a

    ; Read owner, owner-relative base offset, and segment length.
    ld a, [wV32ArenaDescriptor]
    ld l, a
    ld a, [wV32ArenaDescriptor+1]
    ld h, a
    ld a, [hli]
    ld [wV32ArenaOwner], a
    ld de, wV32ArenaOwnerOffset
    ld b, 3
.baseCopy:
    ld a, [hli]
    ld [de], a
    inc de
    dec b
    jr nz, .baseCopy
    ld de, wV32ArenaSegmentRemaining
    ld b, 3
.lengthCopy:
    ld a, [hli]
    ld [de], a
    inc de
    dec b
    jr nz, .lengthCopy

    ; ownerOffset = descriptorBase + delta (24-bit).
    ld a, [wV32ArenaOwnerOffset]
    ld b, a
    ld a, [wV32ArenaDelta]
    add a, b
    ld [wV32ArenaOwnerOffset], a
    ld a, [wV32ArenaOwnerOffset+1]
    ld b, a
    ld a, [wV32ArenaDelta+1]
    adc a, b
    ld [wV32ArenaOwnerOffset+1], a
    ld a, [wV32ArenaOwnerOffset+2]
    ld b, a
    ld a, [wV32ArenaDelta+2]
    adc a, b
    ld [wV32ArenaOwnerOffset+2], a
    jr c, .invalid

    ; segmentRemaining = descriptorLength - delta; reject cursor at/after end.
    ld a, [wV32ArenaSegmentRemaining]
    ld b, a
    ld a, [wV32ArenaDelta]
    ld c, a
    ld a, b
    sub c
    ld [wV32ArenaSegmentRemaining], a
    ld a, [wV32ArenaSegmentRemaining+1]
    ld b, a
    ld a, [wV32ArenaDelta+1]
    ld c, a
    ld a, b
    sbc a, c
    ld [wV32ArenaSegmentRemaining+1], a
    ld a, [wV32ArenaSegmentRemaining+2]
    ld b, a
    ld a, [wV32ArenaDelta+2]
    ld c, a
    ld a, b
    sbc a, c
    ld [wV32ArenaSegmentRemaining+2], a
    jr c, .invalid
    ld a, [wV32ArenaSegmentRemaining]
    ld b, a
    ld a, [wV32ArenaSegmentRemaining+1]
    or b
    ld b, a
    ld a, [wV32ArenaSegmentRemaining+2]
    or b
    jr z, .invalid

    ; bankIndex = ownerOffset >> 13; bankOffset = ownerOffset & $1fff.
    ld a, [wV32ArenaOwnerOffset+1]
    srl a
    srl a
    srl a
    srl a
    srl a
    ld b, a
    ld a, [wV32ArenaOwnerOffset+2]
    add a, a
    add a, a
    add a, a
    add a, b
    ld [wV32ArenaBankIndex], a
    ld a, [wV32ArenaOwnerOffset]
    ld [wV32ArenaBankOffset], a
    ld a, [wV32ArenaOwnerOffset+1]
    and $1f
    ld [wV32ArenaBankOffset+1], a

    ; Start with caller limit (0 encodes 256).
    ld a, [wV32ArenaMaxChunk]
    or a
    jr nz, .shortLimit
    xor a
    ld [wV32ArenaChunkLen], a
    ld a, 1
    ld [wV32ArenaChunkLen+1], a
    jr .bankCap
.shortLimit:
    ld [wV32ArenaChunkLen], a
    xor a
    ld [wV32ArenaChunkLen+1], a

.bankCap:
    ; Only the final 256-byte page can be closer than the 256-byte max chunk.
    ; A low-byte page boundary is not an SRAM-bank boundary.
    ld a, [wV32ArenaBankOffset+1]
    cp $1f
    jr nz, .segmentCap
    ld a, [wV32ArenaBankOffset]
    or a
    jr z, .segmentCap
    cpl
    inc a
    ld b, a
    ld a, [wV32ArenaChunkLen+1]
    or a
    jr nz, .setBankCap
    ld a, [wV32ArenaChunkLen]
    cp b
    jr c, .segmentCap
    jr z, .segmentCap
.setBankCap:
    ld a, b
    ld [wV32ArenaChunkLen], a
    xor a
    ld [wV32ArenaChunkLen+1], a

.segmentCap:
    ; If segment remainder is <256, cap to its low byte.
    ld a, [wV32ArenaSegmentRemaining+2]
    or a
    jr nz, .select
    ld a, [wV32ArenaSegmentRemaining+1]
    or a
    jr nz, .select
    ld a, [wV32ArenaSegmentRemaining]
    or a
    jr z, .invalid
    ld b, a
    ld a, [wV32ArenaChunkLen+1]
    or a
    jr nz, .setSegmentCap
    ld a, [wV32ArenaChunkLen]
    cp b
    jr c, .select
    jr z, .select
.setSegmentCap:
    ld a, b
    ld [wV32ArenaChunkLen], a
    xor a
    ld [wV32ArenaChunkLen+1], a

.select:
    ld a, [wV32ArenaBankIndex]
    ld c, a
    ld a, [wV32ArenaOwner]
    call V32ArenaSelectCached
    or a
    jr nz, .return

    ; SRAM window address = $a000 + (ownerOffset & $1fff).
    ld a, [wV32ArenaBankOffset]
    ld [wV32ArenaSramPtr], a
    ld a, [wV32ArenaBankOffset+1]
    or $a0
    ld [wV32ArenaSramPtr+1], a
    xor a
    ld [wV32ArenaStatus], a
.return:
    ret
.invalid:
    ld a, 2
    ld [wV32ArenaStatus], a
    ret
.stale:
    ld a, 3
    ld [wV32ArenaStatus], a
    ret

; Read the prepared chunk into wV32ArenaStage. No cursor advancement.
V32ArenaReadChunk::
    call V32ArenaPrepareChunk
    ld a, [wV32ArenaStatus]
    or a
    ret nz
    ld a, [wV32ArenaSramPtr]
    ld l, a
    ld a, [wV32ArenaSramPtr+1]
    ld h, a
    ld de, wV32ArenaStage
    ld a, [wV32ArenaChunkLen]
    ld b, a
.copy:
    ld a, [hli]
    ld [de], a
    inc de
    dec b
    jr nz, .copy
    xor a
    ld [wV32ArenaStatus], a
    ret

; Write wV32ArenaStage to the prepared chunk. No cursor advancement.
V32ArenaWriteChunk::
    call V32ArenaPrepareChunk
    ld a, [wV32ArenaStatus]
    or a
    ret nz
    ld a, [wV32ArenaSramPtr]
    ld l, a
    ld a, [wV32ArenaSramPtr+1]
    ld h, a
    ld de, wV32ArenaStage
    ld a, [wV32ArenaChunkLen]
    ld b, a
.copy:
    ld a, [de]
    ld [hli], a
    inc de
    dec b
    jr nz, .copy
    xor a
    ld [wV32ArenaStatus], a
    ret
