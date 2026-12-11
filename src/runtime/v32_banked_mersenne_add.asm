; PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
; ኪዳን፡ docs/V32_BANKED_MERSENNE_ADD_20261211.md።
; ድምረ ተረፋት በarena፤ 256-byte stage ዘሀሎ ባሕቲቱ።
SECTION "V32 banked Mersenne state", WRAM0
wV32BankModDst:: ds 3
wV32BankModSrc:: ds 3
wV32BankModLength:: ds 2
wV32BankModTopMask:: ds 1
wV32BankModRestoreBank:: ds 1
wV32BankModStatus:: ds 1
wV32BankModDstCursor:: ds 3
wV32BankModSrcCursor:: ds 3
wV32BankModRemaining:: ds 2
wV32BankModCarry:: ds 1
wV32BankModCount:: ds 2
wV32BankModStateEnd::

SECTION "V32 banked Mersenne add", ROM0
V32BankMersenneAdd::
    ld a,[wV32BankModLength+1]
    cp 4
    jp nc,.invalid
    cp 3
    jr nz,.lengthLow
    ld a,[wV32BankModLength]
    cp $eb
    jp nc,.invalid
.lengthLow:
    ld a,[wV32BankModLength+1]
    ld b,a
    ld a,[wV32BankModLength]
    or b
    jp z,.invalid
    ld a,[wV32BankModTopMask]
    or a
    jp z,.invalid
    ld b,a
    inc a
    and b
    jp nz,.invalid
    ld a,[wV32BankModRestoreBank]
    cp 16
    jp nc,.invalid
    xor a
    ld [wV32BankModCarry],a
    call V32BankModResetDst
    ld hl,wV32BankModSrc
    ld de,wV32BankModSrcCursor
    call V32BankModCopy3
.add:
    call V32BankModSetMax
    ld hl,wV32BankModSrcCursor
    ld de,wV32ArenaCursor
    call V32BankModCopy3
    call V32ArenaReadChunk
    ld a,[wV32ArenaStatus]
    or a
    jp nz,.finish
    ld a,[wV32ArenaChunkLen]
    ld [wV32ArenaMaxChunk],a
    call V32BankModPrepareDst
    or a
    jp nz,.finish
    call V32BankModSaveCount
    ld de,wV32ArenaStage
    ld a,[wV32BankModCount]
    ld b,a
    ld a,[wV32BankModCarry]
    rrca
    call V32AddChunk
    ld a,0
    adc a,0
    ld [wV32BankModCarry],a
    ld hl,wV32BankModSrcCursor
    call V32BankModAdvanceCursor
    call V32BankModAdvanceDst
    jr nz,.add

    ; ምረጥ መጨረሻ ባይት፡ ወአሥር በtop mask።
    call V32BankModResetDst
    ld a,[wV32BankModLength]
    ld c,a
    ld a,[wV32BankModLength+1]
    ld b,a
    dec bc
    ld a,c
    ld [wV32BankModCount],a
    ld a,b
    ld [wV32BankModCount+1],a
    call V32BankModAdvanceDst
    ld a,1
    ld [wV32ArenaMaxChunk],a
    call V32BankModPrepareDst
    or a
    jp nz,.finish
    ld a,[wV32BankModTopMask]
    ld b,a
    cpl
    and [hl]
    jr z,.mask
    ld a,1
    ld [wV32BankModCarry],a
.mask:
    ld a,[hl]
    and b
    ld [hl],a
    ld a,[wV32BankModCarry]
    or a
    jr z,.canonical
    call V32BankModResetDst
.fold:
    call V32BankModSetMax
    call V32BankModPrepareDst
    or a
    jp nz,.finish
    call V32BankModSaveCount
    ld a,[wV32BankModCount]
    ld b,a
.foldByte:
    inc [hl]
    jr nz,.canonical
    inc hl
    dec b
    jr nz,.foldByte
    call V32BankModAdvanceDst
    jr nz,.fold
    ld a,4
    jp .finish

.canonical:
    call V32BankModResetDst
    ld a,[wV32BankModRemaining]
    sub 1
    ld [wV32BankModRemaining],a
    ld a,[wV32BankModRemaining+1]
    sbc a,0
    ld [wV32BankModRemaining+1],a
    ld b,a
    ld a,[wV32BankModRemaining]
    or b
    jr z,.canonicalTop
.scan:
    call V32BankModSetMax
    call V32BankModPrepareDst
    or a
    jp nz,.finish
    call V32BankModSaveCount
    ld a,[wV32BankModCount]
    ld b,a
.scanByte:
    ld a,[hli]
    cp $ff
    jr nz,.success
    dec b
    jr nz,.scanByte
    call V32BankModAdvanceDst
    jr nz,.scan
.canonicalTop:
    ld a,1
    ld [wV32ArenaMaxChunk],a
    call V32BankModPrepareDst
    or a
    jr nz,.finish
    ld a,[wV32BankModTopMask]
    cp [hl]
    jr nz,.success
    call V32BankModResetDst
.zero:
    call V32BankModSetMax
    call V32BankModPrepareDst
    or a
    jr nz,.finish
    call V32BankModSaveCount
    ld a,[wV32BankModCount]
    ld b,a
    xor a
.zeroByte:
    ld [hli],a
    dec b
    jr nz,.zeroByte
    call V32BankModAdvanceDst
    jr nz,.zero
.success:
    xor a
    jr .finish
.invalid:
    ld a,2
.finish:
    ld [wV32BankModStatus],a
    ld a,[wV32BankModRestoreBank]
    call SRAMSelectBank
    call V32ArenaInvalidateSelection
    ld a,[wV32BankModStatus]
    ret

V32BankModCopy3:
    ld b,3
.copy:
    ld a,[hli]
    ld [de],a
    inc de
    dec b
    jr nz,.copy
    ret

V32BankModResetDst:
    ld hl,wV32BankModDst
    ld de,wV32BankModDstCursor
    call V32BankModCopy3
    ld a,[wV32BankModLength]
    ld [wV32BankModRemaining],a
    ld a,[wV32BankModLength+1]
    ld [wV32BankModRemaining+1],a
    ret

V32BankModSetMax:
    ld a,[wV32BankModRemaining+1]
    or a
    ld a,0
    jr nz,.set
    ld a,[wV32BankModRemaining]
.set:
    ld [wV32ArenaMaxChunk],a
    ret

V32BankModPrepareDst:
    ld hl,wV32BankModDstCursor
    ld de,wV32ArenaCursor
    call V32BankModCopy3
    call V32ArenaPrepareChunk
    ld a,[wV32ArenaStatus]
    or a
    ret nz
    ld a,[wV32ArenaSramPtr]
    ld l,a
    ld a,[wV32ArenaSramPtr+1]
    ld h,a
    xor a
    ret

V32BankModSaveCount:
    ld a,[wV32ArenaChunkLen]
    ld [wV32BankModCount],a
    ld a,[wV32ArenaChunkLen+1]
    ld [wV32BankModCount+1],a
    ret

V32BankModAdvanceCursor:
    ld a,[wV32BankModCount]
    add [hl]
    ld [hli],a
    ld a,[wV32BankModCount+1]
    adc a,[hl]
    ld [hli],a
    ld a,[hl]
    adc a,0
    ld [hl],a
    ret

V32BankModAdvanceDst:
    ld hl,wV32BankModDstCursor
    call V32BankModAdvanceCursor
    ld a,[wV32BankModCount]
    ld b,a
    ld a,[wV32BankModRemaining]
    sub b
    ld [wV32BankModRemaining],a
    ld a,[wV32BankModCount+1]
    ld b,a
    ld a,[wV32BankModRemaining+1]
    sbc a,b
    ld [wV32BankModRemaining+1],a
    ld b,a
    ld a,[wV32BankModRemaining]
    or b
    ret
V32BankMersenneAddEnd::
