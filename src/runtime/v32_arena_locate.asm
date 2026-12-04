; V32 arena locator: isolated source candidate, not a calendar Native gate.
; A trusted WRAM descriptor table has 1..14 rows of seven bytes:
; owner (u8), owner-relative offset (LE24), nonzero segment length (LE24).
; The caller must validate table construction, ownership and total capacity.
; Input HL=first descriptor, B=row count, A:DE=unsigned logical cursor.
; Success: CF=0, HL=selected descriptor, A:DE=offset WITHIN that segment.
; Failure: CF=1, registers undefined; no SRAM, lease or bank writes.
; BC clobbered; stack balanced. No scratch except 2-byte pushed HL.
; Zero-length descriptors are harmless (skipped), but not required by ABI.
SECTION "V32 arena locator", ROMX
V32ArenaLocate::
    ld c, a
    ld a, b
    or a
    jr z, .invalid
    cp 15
    jr nc, .invalid
.loop:
    push hl
    inc hl
    inc hl
    inc hl
    inc hl
    ld a, e
    sub [hl]
    ld e, a
    inc hl
    ld a, d
    sbc [hl]
    ld d, a
    inc hl
    ld a, c
    sbc [hl]
    ld c, a
    jr c, .found
    pop hl
    inc hl
    inc hl
    inc hl
    inc hl
    inc hl
    inc hl
    inc hl
    dec b
    jr nz, .loop
.invalid:
    scf
    ret
.found:
    ; Restore the cursor before the borrowed subtraction, modulo 2^24.
    dec hl
    dec hl
    ld a, e
    add [hl]
    ld e, a
    inc hl
    ld a, d
    adc [hl]
    ld d, a
    inc hl
    ld a, c
    adc [hl]
    pop hl
    and a
    ret
