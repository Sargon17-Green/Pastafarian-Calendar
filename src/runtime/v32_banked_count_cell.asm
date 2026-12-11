; PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
; ኪዳን፡ docs/V32_COUNT_CELL_20261211.md።
SECTION "V32 count cell state", WRAM0
wV32CellOld:: ds 3
wV32CellRight:: ds 3
wV32CellOut:: ds 3
wV32CellWork0:: ds 3
wV32CellWork1:: ds 3
wV32CellLength:: ds 2
wV32CellMask:: ds 1
wV32CellN0:: ds 2
wV32CellD0:: ds 2
wV32CellN1:: ds 2
wV32CellD1:: ds 2
wV32CellRestoreBank:: ds 1
wV32CellStatus:: ds 1
wV32CellPhase:: ds 1
wV32CellSrc:: ds 3
wV32CellDst:: ds 3
wV32CellRemaining:: ds 2
wV32CellCount:: ds 2
wV32CellStateEnd::

SECTION "V32 count cell", ROM0
V32BankCountCell::
    ld a,[wV32CellLength+1]
    cp 3
    jp nz,.invalid
    ld a,[wV32CellLength]
    ld d,a
    ld a,[wV32CellMask]
    ld e,a
    ld hl,V32CellWidths
    ld b,4
.width:
    ld a,[hli]
    cp d
    jr nz,.skipMask
    ld a,[hli]
    cp e
    jr z,.widthOk
    jr .nextWidth
.skipMask:
    inc hl
.nextWidth:
    dec b
    jr nz,.width
    jp .invalid
.widthOk:
    ld a,[wV32CellRestoreBank]
    cp 16
    jp nc,.invalid
    ld hl,wV32CellN0
    ld b,4
.scalar:
    ld a,[hli]
    ld e,a
    ld a,[hli]
    ld d,a
    cp $16
    jr c,.boundOk
    jp nz,.invalid
    ld a,e
    cp $93
    jp nc,.invalid
.boundOk:
    bit 0,b
    jr z,.nextScalar
    ld a,d
    or e
    jp z,.invalid
.nextScalar:
    dec b
    jr nz,.scalar

; ኵሉ5 ranges ቅድመ ጽሕፈት፤ 3*W ወ2*(W+2)።
    xor a
    ld [wV32CellPhase],a
.preflightRange:
    ld a,[wV32CellPhase]
    ld c,a
    add a,a
    add a,c
    ld c,a
    ld b,0
    ld hl,wV32CellOld
    add hl,bc
    ld de,wV32CellSrc
    call V32CellCopy3
    call V32CellResetLength
    ld a,[wV32CellPhase]
    cp 3
    jr c,.preflightChunk
    ld hl,wV32CellRemaining
    ld a,[hl]
    add 2
    ld [hli],a
    ld a,[hl]
    adc a,0
    ld [hl],a
.preflightChunk:
    call V32CellSetMax
    ld hl,wV32CellSrc
    ld de,wV32ArenaCursor
    call V32CellCopy3
    call V32ArenaPrepareChunk
    ld a,[wV32ArenaStatus]
    or a
    jp nz,.finish
    call V32CellSaveCount
    ld hl,wV32CellSrc
    call V32CellAdvanceCursor
    call V32CellAdvanceRemaining
    jr nz,.preflightChunk
    ld hl,wV32CellPhase
    inc [hl]
    ld a,[hl]
    cp 5
    jr nz,.preflightRange

    xor a
    ld [wV32CellPhase],a
.term:
    ld a,[wV32CellPhase]
    or a
    ld hl,wV32CellOld
    ld de,wV32CellWork0
    jr z,.termPointers
    ld hl,wV32CellRight
    ld de,wV32CellWork1
.termPointers:
    push de
    ld de,wV32CellSrc
    call V32CellCopy3
    pop hl
    ld de,wV32CellDst
    call V32CellCopy3
    call V32CellCopyRange
    or a
    jp nz,.finish
    ld hl,wV32CellDst
    ld de,wV32ModMulDst
    call V32CellCopy3
    ld hl,wV32CellDst
    ld de,wV32ModDivDst
    call V32CellCopy3
    ld a,[wV32CellLength]
    ld [wV32ModMulLength],a
    ld [wV32ModDivLength],a
    ld a,[wV32CellLength+1]
    ld [wV32ModMulLength+1],a
    ld [wV32ModDivLength+1],a
    ld a,[wV32CellMask]
    ld [wV32ModMulMask],a
    ld [wV32ModDivMask],a
    ld a,[wV32CellRestoreBank]
    ld [wV32ModMulRestoreBank],a
    ld [wV32ModDivRestoreBank],a
    ld a,[wV32CellPhase]
    add a,a
    add a,a
    ld c,a
    ld b,0
    ld hl,wV32CellN0
    add hl,bc
    ld a,[hli]
    ld [wV32ModMulFactor],a
    ld c,a
    ld a,[hli]
    ld [wV32ModMulFactor+1],a
    ld b,a
    ld a,[hli]
    ld [wV32ModDivDivisor],a
    ld e,a
    ld a,[hl]
    ld [wV32ModDivDivisor+1],a
    ld d,a
    ld a,b
    cp d
    jr nz,.multiply
    ld a,c
    cp e
    jr z,.nextTerm
.multiply:
    call V32BankMersenneMulSmall
    or a
    jp nz,.finish
    ld a,[wV32ModMulFactor]
    ld b,a
    ld a,[wV32ModMulFactor+1]
    or b
    jr z,.nextTerm
    ld a,[wV32ModDivDivisor+1]
    or a
    jr nz,.divide
    ld a,[wV32ModDivDivisor]
    cp 1
    jr z,.nextTerm
.divide:
    call V32BankMersenneDivSmall
    or a
    jp nz,.finish
.nextTerm:
    ld hl,wV32CellPhase
    inc [hl]
    ld a,[hl]
    cp 2
    jp nz,.term

    ld hl,wV32CellWork0
    ld de,wV32BankModDst
    call V32CellCopy3
    ld hl,wV32CellWork1
    ld de,wV32BankModSrc
    call V32CellCopy3
    ld a,[wV32CellLength]
    ld [wV32BankModLength],a
    ld a,[wV32CellLength+1]
    ld [wV32BankModLength+1],a
    ld a,[wV32CellMask]
    ld [wV32BankModTopMask],a
    ld a,[wV32CellRestoreBank]
    ld [wV32BankModRestoreBank],a
    call V32BankMersenneAdd
    or a
    jr nz,.finish
.beforePublish:
    ld hl,wV32CellWork0
    ld de,wV32CellSrc
    call V32CellCopy3
    ld hl,wV32CellOut
    ld de,wV32CellDst
    call V32CellCopy3
    call V32CellCopyRange
    jr .finish
.invalid:
    ld a,2
.finish:
    ld [wV32CellStatus],a
    ld a,[wV32CellRestoreBank]
    call SRAMSelectBank
    call V32ArenaInvalidateSelection
    ld a,[wV32CellStatus]
    ret

; ዕቀብ Src/Dst ዘጸዋዒ፤ በworking cursors ይቀጽል።
V32CellCopyRange:
    ld hl,wV32CellSrc
    ld de,wV32BankModSrcCursor
    call V32CellCopy3
    ld hl,wV32CellDst
    ld de,wV32BankModDstCursor
    call V32CellCopy3
    call V32CellResetLength
.chunk:
    call V32CellSetMax
    ld hl,wV32BankModSrcCursor
    ld de,wV32ArenaCursor
    call V32CellCopy3
    call V32ArenaReadChunk
    ld a,[wV32ArenaStatus]
    or a
    ret nz
    ld a,[wV32ArenaChunkLen]
    ld [wV32ArenaMaxChunk],a
    ld hl,wV32BankModDstCursor
    ld de,wV32ArenaCursor
    call V32CellCopy3
    call V32ArenaWriteChunk
    ld a,[wV32ArenaStatus]
    or a
    ret nz
    call V32CellSaveCount
    ld hl,wV32BankModSrcCursor
    call V32CellAdvanceCursor
    ld hl,wV32BankModDstCursor
    call V32CellAdvanceCursor
    call V32CellAdvanceRemaining
    jr nz,.chunk
    ret
V32CellCopy3:
    ld b,3
.copy:
    ld a,[hli]
    ld [de],a
    inc de
    dec b
    jr nz,.copy
    ret
V32CellResetLength:
    ld a,[wV32CellLength]
    ld [wV32CellRemaining],a
    ld a,[wV32CellLength+1]
    ld [wV32CellRemaining+1],a
    ret
V32CellSetMax:
    ld a,[wV32CellRemaining+1]
    or a
    ld a,0
    jr nz,.set
    ld a,[wV32CellRemaining]
.set:
    ld [wV32ArenaMaxChunk],a
    ret
V32CellSaveCount:
    ld a,[wV32ArenaChunkLen]
    ld [wV32CellCount],a
    ld a,[wV32ArenaChunkLen+1]
    ld [wV32CellCount+1],a
    ret
V32CellAdvanceCursor:
    ld a,[wV32CellCount]
    add [hl]
    ld [hli],a
    ld a,[wV32CellCount+1]
    adc a,[hl]
    ld [hli],a
    ld a,[hl]
    adc a,0
    ld [hl],a
    ret
V32CellAdvanceRemaining:
    ld a,[wV32CellCount]
    ld b,a
    ld a,[wV32CellRemaining]
    sub b
    ld [wV32CellRemaining],a
    ld a,[wV32CellCount+1]
    ld b,a
    ld a,[wV32CellRemaining+1]
    sbc a,b
    ld [wV32CellRemaining+1],a
    ld b,a
    ld a,[wV32CellRemaining]
    or b
    ret
V32CellWidths:
    db $df,$7f,$e2,$1f,$e8,1,$ea,1
V32BankCountCellEnd::
