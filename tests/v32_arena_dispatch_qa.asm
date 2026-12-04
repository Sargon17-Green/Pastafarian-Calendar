SECTION "Entry", ROM0[$0100]
    nop
    jp Start
SECTION "Header", ROM0[$0104]
    ds $4c, 0

SECTION "QA state", WRAM0[$c000]
wResult: ds 1
wPhase: ds 1
wLeaseTable: ds 16
wLeaseIter: ds 1
wLeaseBank: ds 1
wLeaseStatus: ds 1
wOwnerRequest: ds 1
wOwnerCount: ds 1
wOwnerTag: ds 1
wOwnerStatus: ds 1
wOwnerAllocated: ds 1
wOwnerBanks: ds 13
wOwnerSelectIndex: ds 1
wOwnerSelectedBank: ds 1
wTestCursor: ds 3
wExpectedLenLo: ds 1
wExpectedLenHi: ds 1
wExpectedByte: ds 1
wTestMaxChunk: ds 1
wSavedSelectLo: ds 1
wSavedSelectHi: ds 1
wExpectCount: ds 1

SECTION "QA descriptors", ROMX
wArenaTable:
    db 41,0,0,0,$bc,$0f,0
    db 41,$78,$1f,0,$88,0,0
    db 42,$ee,$10,0,$12,$0f,0
    db 43,0,0,0,0,$20,0
    db 43,0,$20,0,0,$20,0
    db 43,0,$40,0,0,$20,0
    db 43,0,$60,0,0,$20,0
    db 43,0,$80,0,0,$20,0
    db 43,0,$a0,0,0,$20,0
    db 43,0,$c0,0,0,$20,0
    db 43,0,$e0,0,0,$20,0
    db 43,0,0,1,0,$20,0
    db 43,0,$20,1,0,$20,0
    db 43,0,$40,1,0,$20,0
wArenaCrossTable:
    db 43,$a4,$1f,0,$2c,1,0

SECTION "QA code", ROM0
Start:
    di
    ld sp,$dfff
    xor a
    ld [wResult],a
    ld [wPhase],a
    call SRAMEnable
    call LeaseResetAll

    ld a,41
    ld [wOwnerRequest],a
    ld a,1
    ld [wOwnerCount],a
    call OwnerLeaseAlloc
    ld a,[wOwnerStatus]
    or a
    jp nz,QA_Failure
    ld a,[wOwnerBanks]
    cp 3
    jp nz,QA_Failure

    ld a,42
    ld [wOwnerRequest],a
    ld a,1
    ld [wOwnerCount],a
    call OwnerLeaseAlloc
    ld a,[wOwnerStatus]
    or a
    jp nz,QA_Failure
    ld a,[wOwnerBanks]
    cp 4
    jp nz,QA_Failure

    ld a,43
    ld [wOwnerRequest],a
    ld a,11
    ld [wOwnerCount],a
    call OwnerLeaseAlloc
    ld a,[wOwnerStatus]
    or a
    jp nz,QA_Failure
    ld a,[wOwnerAllocated]
    cp 11
    jp nz,QA_Failure
    ld a,[wOwnerBanks]
    cp 5
    jp nz,QA_Failure
    ld a,[wOwnerBanks+10]
    cp 15
    jp nz,QA_Failure

    ; Preserve caller-owned and reserved sentinels.
    ld a,0
    call SRAMSelectBank
    ld a,$c0
    ld [$a000],a
    ld a,1
    call SRAMSelectBank
    ld a,$c1
    ld [$a000],a
    ld a,2
    call SRAMSelectBank
    ld a,$c2
    ld [$a000],a

    ld a,3
    call SRAMSelectBank
    ld hl,$a000
    ld bc,8192
    ld a,$11
    call FillRegion
    ld a,3
    call SRAMSelectBank
    ld hl,$afbc
    ld bc,4028
    ld a,$5a
    call FillRegion
    ld a,3
    call SRAMSelectBank
    ld hl,$bf78
    ld bc,136
    ld a,$22
    call FillRegion

    ld a,4
    call SRAMSelectBank
    ld hl,$a000
    ld bc,8192
    ld a,$33
    call FillRegion
    ld a,4
    call SRAMSelectBank
    ld hl,$a000
    ld bc,4334
    ld a,$5a
    call FillRegion
    ld a,4
    call SRAMSelectBank
    ld hl,$b0ee
    ld bc,3858
    ld a,$44
    call FillRegion

    ld b,11
    ld c,5
.fillScratch:
    ld a,c
    add a,$50
    push bc
    ld d,a
    ld a,c
    call SRAMSelectBank
    ld hl,$a000
    ld bc,8192
    ld a,d
    call FillRegion
    pop bc
    inc c
    dec b
    jr nz,.fillScratch

    ld a,41
    ld [wV32ArenaOwnerIds],a
    ld a,42
    ld [wV32ArenaOwnerIds+1],a
    ld a,43
    ld [wV32ArenaOwnerIds+2],a
    ld a,1
    ld [wV32ArenaOwnerCounts],a
    ld [wV32ArenaOwnerCounts+1],a
    ld a,11
    ld [wV32ArenaOwnerCounts+2],a
    xor a
    ld [wV32ArenaOwnerMapOffsets],a
    ld a,1
    ld [wV32ArenaOwnerMapOffsets+1],a
    ld a,2
    ld [wV32ArenaOwnerMapOffsets+2],a
    ld hl,wArenaTable
    ld a,l
    ld [wV32ArenaTablePtr],a
    ld a,h
    ld [wV32ArenaTablePtr+1],a
    ld a,14
    ld [wV32ArenaRows],a
    ld a,1
    ld [wPhase],a
    call V32ArenaResolveOwners
    ld a,[wV32ArenaStatus]
    or a
    jp nz,QA_Failure
    ld a,[wV32ArenaResolveCalls]
    cp 13
    jp nz,QA_Failure
    ld a,[wV32ArenaBankMap]
    cp 3
    jp nz,QA_Failure
    ld a,[wV32ArenaBankMap+1]
    cp 4
    jp nz,QA_Failure
    ld a,[wV32ArenaBankMap+2]
    cp 5
    jp nz,QA_Failure
    ld a,[wV32ArenaBankMap+12]
    cp 15
    jp nz,QA_Failure
    xor a
    ld [wExpectCount],a
    ld a,2
    ld [wPhase],a

    ; Descriptor end, 136-byte ring tail, output tail and scratch-bank edges.
    ld a,$bb
    ld [wTestCursor],a
    ld a,$0f
    ld [wTestCursor+1],a
    xor a
    ld [wTestCursor+2],a
    ld a,1
    ld [wExpectedLenLo],a
    xor a
    ld [wExpectedLenHi],a
    ld a,$11
    ld [wExpectedByte],a
    xor a
    ld [wTestMaxChunk],a
    call ExpectChunk

    ld a,$bc
    ld [wTestCursor],a
    ld a,$0f
    ld [wTestCursor+1],a
    xor a
    ld [wTestCursor+2],a
    ld a,136
    ld [wExpectedLenLo],a
    xor a
    ld [wExpectedLenHi],a
    ld a,$22
    ld [wExpectedByte],a
    call ExpectChunk

    ld hl,wV32ArenaStage
    ld b,136
    ld a,$a5
.fillStage:
    ld [hli],a
    dec b
    jr nz,.fillStage
    call V32ArenaWriteChunk
    ld a,[wV32ArenaStatus]
    or a
    jp nz,QA_Failure

    ld a,$43
    ld [wTestCursor],a
    ld a,$10
    ld [wTestCursor+1],a
    xor a
    ld [wTestCursor+2],a
    ld a,1
    ld [wExpectedLenLo],a
    xor a
    ld [wExpectedLenHi],a
    ld a,$a5
    ld [wExpectedByte],a
    call ExpectChunk

    ld a,$44
    ld [wTestCursor],a
    ld a,$10
    ld [wTestCursor+1],a
    xor a
    ld [wTestCursor+2],a
    xor a
    ld [wExpectedLenLo],a
    ld a,1
    ld [wExpectedLenHi],a
    ld a,$44
    ld [wExpectedByte],a
    call ExpectChunk

    ld a,$56
    ld [wTestCursor],a
    ld a,$1f
    ld [wTestCursor+1],a
    xor a
    ld [wTestCursor+2],a
    xor a
    ld [wExpectedLenLo],a
    ld a,1
    ld [wExpectedLenHi],a
    ld a,$55
    ld [wExpectedByte],a
    call ExpectChunk

    ld a,$55
    ld [wTestCursor],a
    ld a,$3f
    ld [wTestCursor+1],a
    xor a
    ld [wTestCursor+2],a
    ld a,1
    ld [wExpectedLenLo],a
    xor a
    ld [wExpectedLenHi],a
    ld a,$55
    ld [wExpectedByte],a
    call ExpectChunk

    ld a,$56
    ld [wTestCursor],a
    ld a,$3f
    ld [wTestCursor+1],a
    xor a
    ld [wTestCursor+2],a
    xor a
    ld [wExpectedLenLo],a
    ld a,1
    ld [wExpectedLenHi],a
    ld a,$56
    ld [wExpectedByte],a
    call ExpectChunk

    ld a,$56
    ld [wTestCursor],a
    ld a,$5f
    ld [wTestCursor+1],a
    ld a,1
    ld [wTestCursor+2],a
    xor a
    ld [wExpectedLenLo],a
    ld a,1
    ld [wExpectedLenHi],a
    ld a,$5f
    ld [wExpectedByte],a
    call ExpectChunk

    ; Caller chunk limit 37 is applied before the descriptor/bank limit.
    ld a,$56
    ld [wTestCursor],a
    ld a,$1f
    ld [wTestCursor+1],a
    xor a
    ld [wTestCursor+2],a
    ld a,37
    ld [wTestMaxChunk],a
    ld [wExpectedLenLo],a
    xor a
    ld [wExpectedLenHi],a
    ld a,$55
    ld [wExpectedByte],a
    call ExpectChunk
    xor a
    ld [wTestMaxChunk],a

    ; Cross-bank descriptor: 8192-8100=92, then 208 bytes in bank 1.
    ld hl,wArenaCrossTable
    ld a,l
    ld [wV32ArenaTablePtr],a
    ld a,h
    ld [wV32ArenaTablePtr+1],a
    ld a,1
    ld [wV32ArenaRows],a
    xor a
    ld [wTestCursor],a
    ld [wTestCursor+1],a
    ld [wTestCursor+2],a
    ld a,92
    ld [wExpectedLenLo],a
    xor a
    ld [wExpectedLenHi],a
    ld a,$55
    ld [wExpectedByte],a
    call ExpectChunk
    ld a,92
    ld [wTestCursor],a
    xor a
    ld [wTestCursor+1],a
    ld [wTestCursor+2],a
    ld a,208
    ld [wExpectedLenLo],a
    xor a
    ld [wExpectedLenHi],a
    ld a,$56
    ld [wExpectedByte],a
    call ExpectChunk

    ; The table tag is checked independently of the lease epoch.
    ld a,$70
    ld [wPhase],a
    ld a,0
    ld [wLeaseTable+5],a
    ld hl,wArenaTable
    ld a,l
    ld [wV32ArenaTablePtr],a
    ld a,h
    ld [wV32ArenaTablePtr+1],a
    ld a,14
    ld [wV32ArenaRows],a
    ld a,$56
    ld [wTestCursor],a
    ld a,$1f
    ld [wTestCursor+1],a
    xor a
    ld [wTestCursor+2],a
    ld a,[wTestCursor]
    ld [wV32ArenaCursor],a
    ld a,[wTestCursor+1]
    ld [wV32ArenaCursor+1],a
    ld a,[wTestCursor+2]
    ld [wV32ArenaCursor+2],a
    call V32ArenaReadChunk
    ld a,[wV32ArenaStatus]
    cp 3
    jr z,.tagRejected
    ld a,[wV32ArenaStatus]
    add $80
    ld [wPhase],a
    jp QA_Failure
.tagRejected:
    ld a,$71
    ld [wPhase],a
    ld a,45
    ld [wLeaseTable+5],a

    ; Seven bank changes, 13 owner-index resolutions, no per-chunk owner scan.
    ld a,[wV32ArenaSelectCalls]
    cp 7
    jp nz,QA_Failure
    ld a,$72
    ld [wPhase],a
    ld a,[wV32ArenaSelectCalls+1]
    or a
    jp nz,QA_Failure
    ld a,$73
    ld [wPhase],a
    ld a,[wV32ArenaResolveCalls]
    cp 13
    jp nz,QA_Failure
    ld a,$74
    ld [wPhase],a

    ; The rank and output caller intervals were not overwritten.
    ld a,3
    call SRAMSelectBank
    ld hl,$afbc
    ld bc,4028
    ld a,$5a
    call CheckRegion
    ld a,$75
    ld [wPhase],a
    ld a,3
    call SRAMSelectBank
    ld hl,$bf78
    ld bc,136
    ld a,$a5
    call CheckRegion
    ld a,$76
    ld [wPhase],a
    ld a,4
    call SRAMSelectBank
    ld hl,$a000
    ld bc,4334
    ld a,$5a
    call CheckRegion
    ld a,$77
    ld [wPhase],a
    ld a,4
    call SRAMSelectBank
    ld hl,$b0ee
    ld bc,3858
    ld a,$44
    call CheckRegion
    ld a,$78
    ld [wPhase],a
    call V32ArenaInvalidateSelection

    ; Cross-bank exact mulSmall/divSmall over a 300-byte all-FF operand.
    ; Logical 0x3E56 maps to owner43 bank5:1F00, then bank6:0000.
    ld a,$90
    ld [wPhase],a
    ld a,5
    call SRAMSelectBank
    ld hl,$bf00
    ld bc,256
    ld a,$ff
    call FillRegion
    ld a,6
    call SRAMSelectBank
    ld hl,$a000
    ld bc,44
    ld a,$ff
    call FillRegion
    call V32ArenaInvalidateSelection

    ld a,$56
    ld [wV32ArithSlotOffset],a
    ld a,$3e
    ld [wV32ArithSlotOffset+1],a
    xor a
    ld [wV32ArithSlotOffset+2],a
    ld a,$2c
    ld [wV32ArithLength],a
    ld a,$01
    ld [wV32ArithLength+1],a
    ld a,$40
    ld [wV32ArithCapacity],a
    ld a,$01
    ld [wV32ArithCapacity+1],a
    ld a,$92
    ld [wV32ArithFactor],a
    ld a,$16
    ld [wV32ArithFactor+1],a
    call V32MulSmall
    ld a,[wV32ArithStatus]
    or a
    jp nz,QA_Failure
    ld a,[wV32ArithLength]
    cp $2e
    jp nz,QA_Failure
    ld a,[wV32ArithLength+1]
    cp $01
    jp nz,QA_Failure
    ld a,$91
    ld [wPhase],a

    ; Capture the complete 302-byte product before the exact division pass.
    ld a,5
    call SRAMSelectBank
    ld hl,$bf00
    ld de,wV32ArithCapture
    ld bc,256
.copyProductBank5:
    ld a,[hli]
    ld [de],a
    inc de
    dec bc
    ld a,b
    or c
    jr nz,.copyProductBank5
    ld a,6
    call SRAMSelectBank
    ld hl,$a000
    ld bc,46
.copyProductBank6:
    ld a,[hli]
    ld [de],a
    inc de
    dec bc
    ld a,b
    or c
    jr nz,.copyProductBank6
    call V32ArenaInvalidateSelection

    ld a,$92
    ld [wV32ArithDivisor],a
    ld a,$16
    ld [wV32ArithDivisor+1],a
    ld a,$a0
    ld [wPhase],a
    call V32DivSmallExact
    ld a,[wV32ArithStatus]
    or a
    jp nz,QA_Failure
    ld a,[wV32ArithLength]
    cp $2c
    jp nz,QA_Failure
    ld a,[wV32ArithLength+1]
    cp $01
    jp nz,QA_Failure

    ; Quotient must restore all 300 input bytes and trim the two zero high bytes.
    ld a,5
    call SRAMSelectBank
    ld hl,$bf00
    ld bc,256
    ld a,$ff
    call CheckRegion
    ld a,6
    call SRAMSelectBank
    ld hl,$a000
    ld bc,44
    ld a,$ff
    call CheckRegion
    ld a,[$a02c]
    or a
    jp nz,QA_Failure
    ld a,[$a02d]
    or a
    jp nz,QA_Failure
    call V32ArenaInvalidateSelection
    ld a,$a1
    ld [wPhase],a

    ; Non-exact division is rejected before any SRAM write.
    ld a,5
    call SRAMSelectBank
    ld a,1
    ld [$a000],a
    call V32ArenaInvalidateSelection
    ld a,$56
    ld [wV32ArithSlotOffset],a
    ld a,$1f
    ld [wV32ArithSlotOffset+1],a
    xor a
    ld [wV32ArithSlotOffset+2],a
    ld a,1
    ld [wV32ArithLength],a
    xor a
    ld [wV32ArithLength+1],a
    ld [wV32ArithCapacity],a
    ld [wV32ArithCapacity+1],a
    inc a
    ld [wV32ArithCapacity],a
    ld a,2
    ld [wV32ArithDivisor],a
    xor a
    ld [wV32ArithDivisor+1],a
    ld a,$b0
    ld [wPhase],a
    call V32DivSmallExact
    ld a,[wV32ArithStatus]
    cp 4
    jp nz,QA_Failure
    ld a,[wV32ArithLength]
    cp 1
    jp nz,QA_Failure
    ld a,5
    call SRAMSelectBank
    ld a,[$a000]
    cp 1
    jp nz,QA_Failure
    call V32ArenaInvalidateSelection
    ld a,$b1
    ld [wPhase],a

    ; Same physical banks after release/reallocation still invalidate the handle.
    ld a,3
    ld [wPhase],a
    ld a,[wV32ArenaSelectCalls]
    ld [wSavedSelectLo],a
    ld a,[wV32ArenaSelectCalls+1]
    ld [wSavedSelectHi],a
    ld a,43
    ld [wOwnerRequest],a
    call OwnerLeaseRelease
    ld a,[wOwnerStatus]
    or a
    jp nz,QA_Failure
    ld a,43
    ld [wOwnerRequest],a
    ld a,11
    ld [wOwnerCount],a
    call OwnerLeaseAlloc
    ld a,[wOwnerStatus]
    or a
    jp nz,QA_Failure
    ld a,[wOwnerBanks]
    cp 5
    jp nz,QA_Failure

    ld a,$56
    ld [wTestCursor],a
    ld a,$1f
    ld [wTestCursor+1],a
    xor a
    ld [wTestCursor+2],a
    ld a,[wTestCursor]
    ld [wV32ArenaCursor],a
    ld a,[wTestCursor+1]
    ld [wV32ArenaCursor+1],a
    ld a,[wTestCursor+2]
    ld [wV32ArenaCursor+2],a
    call V32ArenaReadChunk
    ld a,[wV32ArenaStatus]
    cp 3
    jp nz,QA_Failure
    ld a,[wV32ArenaSelectCalls]
    ld b,a
    ld a,[wSavedSelectLo]
    cp b
    jp nz,QA_Failure
    ld a,[wV32ArenaSelectCalls+1]
    ld b,a
    ld a,[wSavedSelectHi]
    cp b
    jp nz,QA_Failure
    ld a,$77
    ld [wV32ArenaStage],a
    call V32ArenaWriteChunk
    ld a,[wV32ArenaStatus]
    cp 3
    jp nz,QA_Failure
    ld a,5
    call SRAMSelectBank
    ld a,[$a000]
    or a
    jp nz,QA_Failure

    ; Reserved banks remain intact.
    ld a,0
    call SRAMSelectBank
    ld a,[$a000]
    cp $c0
    jp nz,QA_Failure
    ld a,1
    call SRAMSelectBank
    ld a,[$a000]
    cp $c1
    jp nz,QA_Failure
    ld a,2
    call SRAMSelectBank
    ld a,[$a000]
    cp $c2
    jp nz,QA_Failure

    ; Release all owner groups; verify every byte in banks 3..15 is scrubbed.
    ld a,4
    ld [wPhase],a
    ld a,43
    ld [wOwnerRequest],a
    call OwnerLeaseRelease
    ld a,[wOwnerStatus]
    or a
    jp nz,QA_Failure
    ld a,42
    ld [wOwnerRequest],a
    call OwnerLeaseRelease
    ld a,[wOwnerStatus]
    or a
    jp nz,QA_Failure
    ld a,41
    ld [wOwnerRequest],a
    call OwnerLeaseRelease
    ld a,[wOwnerStatus]
    or a
    jp nz,QA_Failure

    ld b,13
    ld c,3
.checkScrub:
    push bc
    ld a,c
    call SRAMSelectBank
    ld hl,$a000
    ld bc,8192
    xor a
    call CheckRegion
    pop bc
    ld a,c
    ld e,a
    ld d,0
    ld hl,wLeaseTable
    add hl,de
    ld a,[hl]
    or a
    jp nz,QA_Failure
    inc c
    dec b
    jr nz,.checkScrub

    ld a,$a5
    ld [wResult],a
Done:
    jr Done

QA_Failure:
    ld a,$e0
    ld [wResult],a
    jr Done

ExpectChunk:
    ld a,[wExpectCount]
    inc a
    ld [wExpectCount],a
    add $20
    ld [wPhase],a
    ld a,[wTestCursor]
    ld [wV32ArenaCursor],a
    ld a,[wTestCursor+1]
    ld [wV32ArenaCursor+1],a
    ld a,[wTestCursor+2]
    ld [wV32ArenaCursor+2],a
    ld a,[wTestMaxChunk]
    ld [wV32ArenaMaxChunk],a
    call V32ArenaReadChunk
    ld a,[wV32ArenaStatus]
    or a
    jp nz,QA_Failure
    ld a,[wExpectCount]
    add $40
    ld [wPhase],a
    ld a,[wV32ArenaChunkLen]
    ld b,a
    ld a,[wExpectedLenLo]
    cp b
    jp nz,QA_Failure
    ld a,[wV32ArenaChunkLen+1]
    ld b,a
    ld a,[wExpectedLenHi]
    cp b
    jp nz,QA_Failure
    ld a,[wExpectCount]
    add $60
    ld [wPhase],a
    ld a,[wV32ArenaStage]
    ld b,a
    ld a,[wExpectedByte]
    cp b
    jr z,.byteOk
    ; On byte mismatch, expose the observed SRAM byte in the phase field.
    ld a,b
    ld [wPhase],a
    jp QA_Failure
.byteOk:
    ret

FillRegion:
    ld d,a
.loop:
    ld a,d
    ld [hli],a
    dec bc
    ld a,b
    or c
    jr nz,.loop
    ret

CheckRegion:
    ld d,a
.loop:
    ld a,[hli]
    cp d
    jp nz,QA_Failure
    dec bc
    ld a,b
    or c
    jr nz,.loop
    ret

INCLUDE "src/runtime/mbc5.asm"
INCLUDE "src/runtime/sram_lease.asm"
INCLUDE "src/runtime/sram_owner.asm"
INCLUDE "src/runtime/v32_arena_locate.asm"
INCLUDE "src/runtime/v32_arena_dispatch.asm"
INCLUDE "src/runtime/v32_small_arithmetic.asm"
