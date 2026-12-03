; Stage 1 V32 byte-suffix kernel: bounded contiguous add/sub chunks.
; Candidate only: deliberately not linked into accepted Native ROMs.
; Input HL=destination, DE=source, B=byte count (0 encodes 256),
; carry flag=incoming carry (add) or borrow (sub), little endian.
; Caller maps cached leased bank(s) and stages source in WRAM if needed.
; Each range must be contiguous within its mapped bank/WRAM allocation;
; exact alias allowed, partial overlap forbidden. No bank selection here.
; Output HL/DE advanced, B=0, carry=outgoing carry/borrow.
; A and flags clobbered, C clobbered by subtraction only.
; DEC B preserves carry, so carry propagates across both byte and chunk boundaries.
; T-cycles including RET, excluding caller CALL: add 48*n+12; sub 56*n+12.
; No internal WRAM/SRAM allocation; no lease mutation or publication.
SECTION "V32 byte suffix contiguous arithmetic candidate", ROM0

V32AddChunk:: 
.loop:
    ld a, [de]
    adc a, [hl]
    ld [hli], a
    inc de
    dec b
    jr nz, .loop
    ret

V32SubChunk::
.loop:
    ld a, [de]
    ld c, a
    ld a, [hl]
    sbc a, c
    ld [hli], a
    inc de
    dec b
    jr nz, .loop
    ret
