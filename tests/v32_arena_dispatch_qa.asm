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

    ld a,$c0
    ld [wPhase],a
    ; Four labels, no singleton barriers: count(2,[2,2,2,2]) = 90.
    xor a
    ld [wV32CountS],a
    ld [wV32CountS+1],a
    ld a,2
    ld [wV32CountS],a
    ld a,4
    ld [wV32CountLabelCount],a
    ld a,2
    ld [wV32CountLengths],a
    ld [wV32CountLengths+1],a
    ld [wV32CountLengths+2],a
    ld [wV32CountLengths+3],a
    ld a,1
    ld [wV32CountExpectedLength],a
    ld hl,QA_CountExpected90
    ld a,l
    ld [wV32CountExpectedPtr],a
    ld a,h
    ld [wV32CountExpectedPtr+1],a
    call QA_CountRun

    ld a,$c1
    ld [wPhase],a
    ; Singleton barrier splits [2,1,3]; independent forward oracle = 3.
    ld a,2
    ld [wV32CountS],a
    xor a
    ld [wV32CountS+1],a
    ld a,3
    ld [wV32CountLabelCount],a
    ld a,2
    ld [wV32CountLengths],a
    ld a,1
    ld [wV32CountLengths+1],a
    ld a,3
    ld [wV32CountLengths+2],a
    xor a
    ld [wV32CountLengths+3],a
    ld a,1
    ld [wV32CountExpectedLength],a
    ld hl,QA_CountExpected3
    ld a,l
    ld [wV32CountExpectedPtr],a
    ld a,h
    ld [wV32CountExpectedPtr+1],a
    call QA_CountRun

    ld a,$c2
    ld [wPhase],a
    ; One label: C(3+3-1,3-1) = 10.
    ld a,3
    ld [wV32CountS],a
    xor a
    ld [wV32CountS+1],a
    ld a,1
    ld [wV32CountLabelCount],a
    ld a,3
    ld [wV32CountLengths],a
    xor a
    ld [wV32CountLengths+1],a
    ld [wV32CountLengths+2],a
    ld [wV32CountLengths+3],a
    ld a,1
    ld [wV32CountExpectedLength],a
    ld hl,QA_CountExpected10
    ld a,l
    ld [wV32CountExpectedPtr],a
    ld a,h
    ld [wV32CountExpectedPtr+1],a
    call QA_CountRun

    ld a,$c3
    ld [wPhase],a
    ; A trailing singleton is a barrier; count(10,[3,2,4,1]) = 75625.
    ld a,10
    ld [wV32CountS],a
    xor a
    ld [wV32CountS+1],a
    ld a,4
    ld [wV32CountLabelCount],a
    ld a,3
    ld [wV32CountLengths],a
    ld a,2
    ld [wV32CountLengths+1],a
    ld a,4
    ld [wV32CountLengths+2],a
    ld a,1
    ld [wV32CountLengths+3],a
    ld a,3
    ld [wV32CountExpectedLength],a
    ld hl,QA_CountExpected75625
    ld a,l
    ld [wV32CountExpectedPtr],a
    ld a,h
    ld [wV32CountExpectedPtr+1],a
    call QA_CountRun

    ld a,$c4
    ld [wPhase],a
    ; 66-bit result crosses S+T=256 and checks 16-bit denominator carries.
    ld a,250
    ld [wV32CountS],a
    xor a
    ld [wV32CountS+1],a
    ld a,4
    ld [wV32CountLabelCount],a
    ld a,2
    ld [wV32CountLengths],a
    ld a,3
    ld [wV32CountLengths+1],a
    ld a,4
    ld [wV32CountLengths+2],a
    ld a,5
    ld [wV32CountLengths+3],a
    ld a,9
    ld [wV32CountExpectedLength],a
    ld hl,QA_CountExpectedCrossByte
    ld a,l
    ld [wV32CountExpectedPtr],a
    ld a,h
    ld [wV32CountExpectedPtr+1],a
    call QA_CountRun

    ; Reject m=5 before touching the arena.
    ld a,$c5
    ld [wPhase],a
    ld a,5
    ld [wV32CountLabelCount],a
    call V32CountSuffix
    ld a,[wV32CountStatus]
    cp 2
    jp nz,QA_Failure
    ld a,$c6
    ld [wPhase],a
    call V32CountScrubWorkspace
    ld a,[wV32CountStatus]
    or a
    jp nz,QA_Failure
    call QA_CountCheckScrub
    ld a,$c7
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


; QA-only exact byte-suffix count kernel. The production interface remains
; isolated until this candidate passes the Native and resource gates.
DEF V32_COUNT_SLOT_BYTES EQU 2000
DEF V32_COUNT_SLOT_B EQU 2000
DEF V32_COUNT_SLOT_B2 EQU 4000
DEF V32_COUNT_SLOT_B3 EQU 6000
DEF V32_COUNT_WORKSPACE_BYTES EQU 8000

SECTION "V32 count state", WRAMX[$d430]
wV32CountS:: ds 2
wV32CountLabelCount:: ds 1
wV32CountLengths:: ds 4
wV32CountStatus:: ds 1
wV32CountResultOffset:: ds 3
wV32CountResultLength:: ds 2
wV32CountValueOffset:: ds 3
wV32CountSpareOffset:: ds 3
wV32CountB2Offset:: ds 3
wV32CountB3Offset:: ds 3
wV32CountValueLength:: ds 2
wV32CountSpareLength:: ds 2
wV32CountB2Length:: ds 2
wV32CountB3Length:: ds 2
wV32CountPriorS:: ds 2
wV32CountSegmentStart:: ds 1
wV32CountSegmentM:: ds 1
wV32CountInputIndex:: ds 1
wV32CountTempIndex:: ds 1
wV32CountReverse:: ds 4
wV32CountT:: ds 10
wV32CountTotal:: ds 2
wV32CountK:: ds 2
wV32CountEndK:: ds 2
wV32CountJ:: ds 1
wV32CountI:: ds 1
wV32CountChooseN:: ds 2
wV32CountChooseK:: ds 2
wV32CountChooseBase:: ds 2
wV32CountChooseI:: ds 2
wV32CountNumerator:: ds 2
wV32CountDenominator:: ds 2
wV32CountWorkId:: ds 1
wV32CountWorkOffset:: ds 3
wV32CountWorkLength:: ds 2
wV32CountTempOffset:: ds 3
wV32CountTempLength:: ds 2
wV32CountTempValue:: ds 2
wV32CountTempByte:: ds 1
wV32CountAddDstId:: ds 1
wV32CountAddSrcId:: ds 1
wV32CountAddDstOffset:: ds 3
wV32CountAddSrcOffset:: ds 3
wV32CountAddDstLength:: ds 2
wV32CountAddSrcLength:: ds 2
wV32CountAddMaxLength:: ds 2
wV32CountAddIndex:: ds 2
wV32CountAddCarry:: ds 1
wV32CountAddCarryTemp:: ds 1
wV32CountByteA:: ds 1
wV32CountByteB:: ds 1
wV32CountByteSum:: ds 1
wV32CountExpectedPtr:: ds 2
wV32CountExpectedLength:: ds 1
wV32CountExpectedIndex:: ds 2
wV32CountScrubCursor:: ds 3
wV32CountScrubRemaining:: ds 2
wV32CountTraceIndex:: ds 1
wV32CountTracePtr:: ds 2
wV32CountTrace:: ds 102

SECTION "V32 count QA expected", ROM0
QA_CountExpected90: db $5a
QA_CountExpected3: db $03
QA_CountExpected10: db $0a
QA_CountExpected75625: db $69,$27,$01
QA_CountExpectedCrossByte: db $91,$2d,$46,$a4,$33,$5d,$2a,$56,$02

SECTION "V32 count QA code", ROM0

; Input S, m and lengths are in wV32Count*. Result remains in one of the
; first two scratch slots and is returned as offset+length. Status: 0 ok,
; 2 invalid input, 3 arena/lease error, 4 non-exact arithmetic, 5 capacity.
V32CountSuffix::
    xor a
    ld [wV32CountStatus],a
    ld [wV32CountTraceIndex],a
    ld hl,wV32CountTrace
    ld a,l
    ld [wV32CountTracePtr],a
    ld a,h
    ld [wV32CountTracePtr+1],a
    ld a,[wV32ArenaReady]
    or a
    jp z,.notReady
    ld a,[wV32CountLabelCount]
    cp 5
    jp nc,.invalid
    ld a,[wV32CountS+1]
    cp $16
    jp c,.validateLengths
    jp nz,.invalid
    ld a,[wV32CountS]
    cp $93
    jp nc,.invalid
.validateLengths:
    ld a,[wV32CountS]
    ld [wV32CountTotal],a
    ld a,[wV32CountS+1]
    ld [wV32CountTotal+1],a
    xor a
    ld [wV32CountInputIndex],a
.validateLoop:
    ld a,[wV32CountInputIndex]
    ld b,a
    ld a,[wV32CountLabelCount]
    cp b
    jp z,.validated
    ld a,[wV32CountInputIndex]
    ld e,a
    ld d,0
    ld hl,wV32CountLengths
    add hl,de
    ld a,[hl]
    or a
    jp z,.invalid
    cp 124
    jp nc,.invalid
    ld b,a
    ld a,[wV32CountTotal]
    add a,b
    ld [wV32CountTotal],a
    ld a,[wV32CountTotal+1]
    adc a,0
    ld [wV32CountTotal+1],a
    cp $16
    jp c,.nextValidate
    jp nz,.invalid
    ld a,[wV32CountTotal]
    cp $93
    jp nc,.invalid
.nextValidate:
    ld hl,wV32CountInputIndex
    inc [hl]
    jp .validateLoop
.validated:
    ; Four 2000-byte slots fit in the 8022-byte free logical prefix (owner41+owner42).
    xor a
    ld [wV32CountValueOffset],a
    ld [wV32CountValueOffset+1],a
    ld [wV32CountValueOffset+2],a
    ld a,$d0
    ld [wV32CountSpareOffset],a
    ld a,$07
    ld [wV32CountSpareOffset+1],a
    xor a
    ld [wV32CountSpareOffset+2],a
    ld a,$a0
    ld [wV32CountB2Offset],a
    ld a,$0f
    ld [wV32CountB2Offset+1],a
    xor a
    ld [wV32CountB2Offset+2],a
    ld a,$70
    ld [wV32CountB3Offset],a
    ld a,$17
    ld [wV32CountB3Offset+1],a
    xor a
    ld [wV32CountB3Offset+2],a
    ld a,1
    ld [wV32CountValueLength],a
    xor a
    ld [wV32CountValueLength+1],a
    ld [wV32CountSpareLength],a
    ld [wV32CountSpareLength+1],a
    ld [wV32CountB2Length],a
    ld [wV32CountB2Length+1],a
    ld [wV32CountB3Length],a
    ld [wV32CountB3Length+1],a
    ; Initial accumulator is one.
    xor a
    ld [wV32ArenaCursor],a
    ld [wV32ArenaCursor+1],a
    ld [wV32ArenaCursor+2],a
    ld a,1
    ld [wV32ArenaMaxChunk],a
    ld [wV32ArenaStage],a
    call V32ArenaWriteChunk
    ld a,[wV32ArenaStatus]
    or a
    jp nz,.arenaFailure
    ld a,[wV32CountS]
    ld [wV32CountPriorS],a
    ld a,[wV32CountS+1]
    ld [wV32CountPriorS+1],a
    xor a
    ld [wV32CountSegmentStart],a
    ld [wV32CountSegmentM],a
    ld [wV32CountInputIndex],a
.scanLabels:
    ld a,[wV32CountInputIndex]
    ld b,a
    ld a,[wV32CountLabelCount]
    cp b
    jp z,.finishSegments
    ld a,[wV32CountInputIndex]
    ld e,a
    ld d,0
    ld hl,wV32CountLengths
    add hl,de
    ld a,[hl]
    cp 1
    jp z,.singleton
    ld hl,wV32CountSegmentM
    inc [hl]
    jp .nextLabel
.singleton:
    call V32CountProcessSegment
    ld a,[wV32CountStatus]
    or a
    ret nz
    ld a,[wV32CountInputIndex]
    inc a
    ld [wV32CountSegmentStart],a
    xor a
    ld [wV32CountSegmentM],a
    ld [wV32CountPriorS],a
    ld [wV32CountPriorS+1],a
.nextLabel:
    ld hl,wV32CountInputIndex
    inc [hl]
    jp .scanLabels
.finishSegments:
    call V32CountProcessSegment
    ld a,[wV32CountStatus]
    or a
    ret nz
    ld a,[wV32CountValueOffset]
    ld [wV32CountResultOffset],a
    ld a,[wV32CountValueOffset+1]
    ld [wV32CountResultOffset+1],a
    ld a,[wV32CountValueOffset+2]
    ld [wV32CountResultOffset+2],a
    ld a,[wV32CountValueLength]
    ld [wV32CountResultLength],a
    ld a,[wV32CountValueLength+1]
    ld [wV32CountResultLength+1],a
    ret
.invalid:
    ld a,2
    ld [wV32CountStatus],a
    ret
.notReady:
    ld a,3
    ld [wV32CountStatus],a
    ret
.arenaFailure:
    ld a,[wV32ArenaStatus]
    or a
    jr nz,.arenaStatusReady
    ld a,3
.arenaStatusReady:
    ld [wV32CountStatus],a
    ret

V32CountProcessSegment::
    ld a,[wV32CountSegmentM]
    or a
    ret z
    call V32CountBuildT
    ld a,[wV32CountSegmentM]
    call V32CountLoadT
    ld a,[wV32CountTempValue]
    ld [wV32CountTotal],a
    ld a,[wV32CountTempValue+1]
    ld [wV32CountTotal+1],a
    ld a,[wV32CountSegmentM]
    cp 1
    jp nz,.multiLabel
    ; One-label segment contributes C(priorS+L-1,L-1).
    ld a,[wV32CountTotal]
    sub 1
    ld [wV32CountChooseK],a
    ld a,[wV32CountTotal+1]
    sbc 0
    ld [wV32CountChooseK+1],a
    ld a,[wV32CountPriorS]
    ld b,a
    ld a,[wV32CountTotal]
    add a,b
    ld [wV32CountTempValue],a
    ld a,[wV32CountPriorS+1]
    ld b,a
    ld a,[wV32CountTotal+1]
    adc a,b
    ld [wV32CountTempValue+1],a
    ld a,[wV32CountTempValue]
    sub 1
    ld [wV32CountChooseN],a
    ld a,[wV32CountTempValue+1]
    sbc 0
    ld [wV32CountChooseN+1],a
    ld a,1
    call V32CountSetWorkSlot
    call V32CountChooseMultiply
    ret
.multiLabel:
    xor a
    ld [wV32CountSpareLength],a
    ld [wV32CountSpareLength+1],a
    ld [wV32CountB2Length],a
    ld [wV32CountB2Length+1],a
    ld [wV32CountB3Length],a
    ld [wV32CountB3Length+1],a
    ; B[1] starts as the current accumulator times the first binomial.
    ld a,[wV32CountTotal]
    sub 2
    ld [wV32CountChooseK],a
    ld a,[wV32CountTotal+1]
    sbc 0
    ld [wV32CountChooseK+1],a
    ld a,[wV32CountPriorS]
    ld b,a
    ld a,[wV32CountTotal]
    add a,b
    ld [wV32CountTempValue],a
    ld a,[wV32CountPriorS+1]
    ld b,a
    ld a,[wV32CountTotal+1]
    adc a,b
    ld [wV32CountTempValue+1],a
    ld a,[wV32CountTempValue]
    sub 2
    ld [wV32CountChooseN],a
    ld a,[wV32CountTempValue+1]
    sbc 0
    ld [wV32CountChooseN+1],a
    ld a,1
    call V32CountSetWorkSlot
    call V32CountChooseMultiply
    ld a,[wV32CountStatus]
    or a
    ret nz
    ; Multiply the seed by each remaining binomial, without a big*big product.
    ld a,2
    ld [wV32CountI],a
.chooseTail:
    ld a,[wV32CountI]
    ld b,a
    ld a,[wV32CountSegmentM]
    cp b
    ; Include i=m; exit only after i>m.
    jp c,.startRecurrence
    ; CP above leaves A=M; restore I before indexing T[I].
    ld a,[wV32CountI]
    call V32CountLoadT
    ld a,[wV32CountTempValue]
    sub 3
    ld [wV32CountChooseN],a
    ld a,[wV32CountTempValue+1]
    sbc 0
    ld [wV32CountChooseN+1],a
    ld a,[wV32CountI]
    dec a
    call V32CountLoadReverse
    sub 2
    ld [wV32CountChooseK],a
    xor a
    ld [wV32CountChooseK+1],a
    ld a,1
    call V32CountSetWorkSlot
    call V32CountChooseMultiply
    ld a,[wV32CountStatus]
    or a
    ret nz
    ld hl,wV32CountI
    inc [hl]
    jp .chooseTail
.startRecurrence:
    ld a,2
    ld [wV32CountK],a
    xor a
    ld [wV32CountK+1],a
    ld a,[wV32CountSegmentM]
    dec a
    call V32CountLoadT
    ld a,[wV32CountTempValue]
    add a,1
    ld [wV32CountEndK],a
    ld a,[wV32CountTempValue+1]
    adc 0
    ld [wV32CountEndK+1],a
.recurrenceK:
    ; part += B[m-1], where B[1]=value, B[2]=slot2, B[3]=slot3.
    ld a,[wV32CountSegmentM]
    cp 2
    jr z,.partFromValue
    cp 3
    jr z,.partFromB2
    ld b,4
    jr .partAdd
.partFromB2:
    ld b,3
    jr .partAdd
.partFromValue:
    ld b,1
.partAdd:
    ld a,2
    call V32CountAddByIds
    ld a,[wV32CountStatus]
    or a
    ret nz
    call V32CountTracePartAdd
    ld a,[wV32CountStatus]
    or a
    ret nz
    ; Stop after adding the final k row.
    ld a,[wV32CountK+1]
    ld b,a
    ld a,[wV32CountEndK+1]
    cp b
    jr nz,.notFinalK
    ld a,[wV32CountK]
    ld b,a
    ld a,[wV32CountEndK]
    cp b
    jp z,.finishRecurrence
.notFinalK:
    ld a,[wV32CountSegmentM]
    dec a
    ld [wV32CountJ],a
.recurrenceJ:
    ld a,[wV32CountJ]
    or a
    jp z,.incrementK
    cp 1
    jr z,.selectJ
    cp 3
    jr z,.addB3B2
    ; j=2: B[2] += B[1].
    ld a,3
    ld b,1
    call V32CountAddByIds
    ld a,[wV32CountStatus]
    or a
    ret nz
    jr .selectJ
.addB3B2:
    ld a,4
    ld b,3
    call V32CountAddByIds
    ld a,[wV32CountStatus]
    or a
    ret nz
.selectJ:
    ld a,[wV32CountJ]
    cp 1
    jr z,.workValue
    cp 2
    jr z,.workB2
    ld a,4
    jr .workSelected
.workB2:
    ld a,3
    jr .workSelected
.workValue:
    ld a,1
.workSelected:
    call V32CountSetWorkSlot
    ld a,[wV32CountJ]
    inc a
    ld [wV32CountI],a
.recurrenceI:
    ld a,[wV32CountI]
    ld b,a
    ld a,[wV32CountSegmentM]
    cp b
    ; Include i=m; stop only when i>m.
    jp c,.afterI
    ; threshold = T[i-1]+1; k >= threshold makes B[j] zero.
    ld a,[wV32CountI]
    dec a
    call V32CountLoadT
    ld a,[wV32CountTempValue]
    add a,1
    ld [wV32CountTempValue],a
    ld a,[wV32CountTempValue+1]
    adc 0
    ld [wV32CountTempValue+1],a
    ld a,[wV32CountK+1]
    ld b,a
    ld a,[wV32CountTempValue+1]
    cp b
    jr c,.kAtOrAboveThreshold
    jr nz,.kBelowThreshold
    ld a,[wV32CountK]
    ld b,a
    ld a,[wV32CountTempValue]
    cp b
    jr c,.kAtOrAboveThreshold
    jr nz,.kBelowThreshold
.kAtOrAboveThreshold:
    xor a
    ld [wV32CountWorkLength],a
    ld [wV32CountWorkLength+1],a
    call V32CountStoreWorkLength
    jp .afterI
.kBelowThreshold:
    ; numerator = threshold-k.
    ld a,[wV32CountTempValue]
    ld b,a
    ld a,[wV32CountK]
    ld c,a
    ld a,b
    sub c
    ld [wV32CountNumerator],a
    ld a,[wV32CountTempValue+1]
    ld b,a
    ld a,[wV32CountK+1]
    ld c,a
    ld a,b
    sbc c
    ld [wV32CountNumerator+1],a
    ; denominator = T[i]-1-k.
    ld a,[wV32CountI]
    call V32CountLoadT
    ld a,[wV32CountTempValue]
    sub 1
    ld [wV32CountTempValue],a
    ld a,[wV32CountTempValue+1]
    sbc 0
    ld [wV32CountTempValue+1],a
    ld a,[wV32CountTempValue]
    ld b,a
    ld a,[wV32CountK]
    ld c,a
    ld a,b
    sub c
    ld [wV32CountDenominator],a
    ld a,[wV32CountTempValue+1]
    ld b,a
    ld a,[wV32CountK+1]
    ld c,a
    ld a,b
    sbc c
    ld [wV32CountDenominator+1],a
    call V32CountRatio
    ld a,[wV32CountStatus]
    or a
    ret nz
    ld hl,wV32CountI
    inc [hl]
    jp .recurrenceI
.afterI:
    ld a,[wV32CountWorkLength]
    ld b,a
    ld a,[wV32CountWorkLength+1]
    or b
    jp z,.nextJ
    ; Final ratio: (T[m]-k)/(priorS+T[m]-k).
    ld a,[wV32CountTotal]
    ld b,a
    ld a,[wV32CountK]
    ld c,a
    ld a,b
    sub c
    ld [wV32CountNumerator],a
    ld a,[wV32CountTotal+1]
    ld b,a
    ld a,[wV32CountK+1]
    ld c,a
    ld a,b
    sbc c
    ld [wV32CountNumerator+1],a
    ; denominator = (priorS+Tm)-k; preserve addition carry before subtraction.
    ld a,[wV32CountPriorS]
    ld b,a
    ld a,[wV32CountTotal]
    add a,b
    ld [wV32CountTempValue],a
    ld a,[wV32CountPriorS+1]
    ld b,a
    ld a,[wV32CountTotal+1]
    adc a,b
    ld [wV32CountTempValue+1],a
    ld a,[wV32CountTempValue]
    ld b,a
    ld a,[wV32CountK]
    ld c,a
    ld a,b
    sub c
    ld [wV32CountDenominator],a
    ld a,[wV32CountTempValue+1]
    ld b,a
    ld a,[wV32CountK+1]
    ld c,a
    ld a,b
    sbc c
    ld [wV32CountDenominator+1],a
    call V32CountRatio
    ld a,[wV32CountStatus]
    or a
    ret nz
.nextJ:
    ld hl,wV32CountJ
    dec [hl]
    jp .recurrenceJ
.incrementK:
    ld hl,wV32CountK
    inc [hl]
    jp nz,.recurrenceK
    inc hl
    inc [hl]
    jp .recurrenceK
.finishRecurrence:
    ; The spare slot now contains the segment result. Swap it into value.
    ld a,[wV32CountValueOffset]
    ld b,a
    ld a,[wV32CountSpareOffset]
    ld [wV32CountValueOffset],a
    ld a,b
    ld [wV32CountSpareOffset],a
    ld a,[wV32CountValueOffset+1]
    ld b,a
    ld a,[wV32CountSpareOffset+1]
    ld [wV32CountValueOffset+1],a
    ld a,b
    ld [wV32CountSpareOffset+1],a
    ld a,[wV32CountValueOffset+2]
    ld b,a
    ld a,[wV32CountSpareOffset+2]
    ld [wV32CountValueOffset+2],a
    ld a,b
    ld [wV32CountSpareOffset+2],a
    ld a,[wV32CountValueLength]
    ld b,a
    ld a,[wV32CountSpareLength]
    ld [wV32CountValueLength],a
    ld a,b
    ld [wV32CountSpareLength],a
    ld a,[wV32CountValueLength+1]
    ld b,a
    ld a,[wV32CountSpareLength+1]
    ld [wV32CountValueLength+1],a
    ld a,b
    ld [wV32CountSpareLength+1],a
    ret

; QA-only trace of B1, part, and B2 after each part-add in S=10,[3,2,4,1].
; Each 17-byte record is: k, carry, valueLen(2), partLen(2), B2Len(2),
; then three bytes each from value, part, and B2.
V32CountTracePartAdd::
    ld a,[wV32CountS+1]
    or a
    ret nz
    ld a,[wV32CountS]
    cp 10
    ret nz
    ld a,[wV32CountLabelCount]
    cp 4
    ret nz
    ld a,[wV32CountSegmentM]
    cp 3
    ret nz
    ld a,[wV32CountSegmentStart]
    or a
    ret nz
    ld a,[wV32CountTraceIndex]
    cp 6
    ret nc

    ld a,[wV32CountTracePtr]
    ld l,a
    ld a,[wV32CountTracePtr+1]
    ld h,a
    ld a,[wV32CountK]
    ld [hli],a
    ld a,[wV32CountAddCarry]
    ld [hli],a
    ld a,[wV32CountValueLength]
    ld [hli],a
    ld a,[wV32CountValueLength+1]
    ld [hli],a
    ld a,[wV32CountSpareLength]
    ld [hli],a
    ld a,[wV32CountSpareLength+1]
    ld [hli],a
    ld a,[wV32CountB2Length]
    ld [hli],a
    ld a,[wV32CountB2Length+1]
    ld [hli],a
    ld a,l
    ld [wV32CountTracePtr],a
    ld a,h
    ld [wV32CountTracePtr+1],a

    call V32CountTraceReadValue
    ld a,[wV32CountStatus]
    or a
    ret nz
    call V32CountTraceReadSpare
    ld a,[wV32CountStatus]
    or a
    ret nz
    call V32CountTraceReadB2
    ld a,[wV32CountStatus]
    or a
    ret nz
    ld hl,wV32CountTraceIndex
    inc [hl]
    ret

V32CountTraceReadValue::
    ld a,[wV32CountValueOffset]
    ld [wV32ArenaCursor],a
    ld a,[wV32CountValueOffset+1]
    ld [wV32ArenaCursor+1],a
    ld a,[wV32CountValueOffset+2]
    ld [wV32ArenaCursor+2],a
    jp V32CountTraceReadSlot

V32CountTraceReadSpare::
    ld a,[wV32CountSpareOffset]
    ld [wV32ArenaCursor],a
    ld a,[wV32CountSpareOffset+1]
    ld [wV32ArenaCursor+1],a
    ld a,[wV32CountSpareOffset+2]
    ld [wV32ArenaCursor+2],a
    jp V32CountTraceReadSlot

V32CountTraceReadB2::
    ld a,[wV32CountB2Offset]
    ld [wV32ArenaCursor],a
    ld a,[wV32CountB2Offset+1]
    ld [wV32ArenaCursor+1],a
    ld a,[wV32CountB2Offset+2]
    ld [wV32ArenaCursor+2],a
    jp V32CountTraceReadSlot

V32CountTraceReadSlot::
    ld a,3
    ld [wV32ArenaMaxChunk],a
    call V32ArenaReadChunk
    ld a,[wV32ArenaStatus]
    or a
    jr nz,.readFailed
    call V32CountTraceCopyStage
    ret
.readFailed:
    ld a,[wV32ArenaStatus]
    ld [wV32CountStatus],a
    ret

V32CountTraceCopyStage::
    ld a,[wV32CountTracePtr]
    ld l,a
    ld a,[wV32CountTracePtr+1]
    ld h,a
    ld a,[wV32ArenaStage]
    ld [hli],a
    ld a,[wV32ArenaStage+1]
    ld [hli],a
    ld a,[wV32ArenaStage+2]
    ld [hli],a
    ld a,l
    ld [wV32CountTracePtr],a
    ld a,h
    ld [wV32CountTracePtr+1],a
    ret

V32CountBuildT::
    xor a
    ld [wV32CountT],a
    ld [wV32CountT+1],a
    ld a,[wV32CountSegmentStart]
    ld b,a
    ld a,[wV32CountSegmentM]
    add a,b
    dec a
    ld [wV32CountTempIndex],a
    xor a
    ld [wV32CountI],a
.buildTLoop:
    ld a,[wV32CountI]
    ld b,a
    ld a,[wV32CountSegmentM]
    cp b
    ret z
    ld a,[wV32CountTempIndex]
    ld e,a
    ld d,0
    ld hl,wV32CountLengths
    add hl,de
    ld a,[hl]
    ld [wV32CountTempByte],a
    ld a,[wV32CountI]
    ld e,a
    ld d,0
    ld hl,wV32CountReverse
    add hl,de
    ld a,[wV32CountTempByte]
    ld [hl],a
    ld a,[wV32CountI]
    call V32CountLoadT
    ld a,[wV32CountTempValue]
    ld b,a
    ld a,[wV32CountTempByte]
    add a,b
    ld [wV32CountTempValue],a
    ld a,[wV32CountTempValue+1]
    adc 0
    ld [wV32CountTempValue+1],a
    ld a,[wV32CountI]
    inc a
    call V32CountStoreT
    ld hl,wV32CountI
    inc [hl]
    ld hl,wV32CountTempIndex
    dec [hl]
    jp .buildTLoop

; A=index 0..4 -> wV32CountTempValue = T[index].
V32CountLoadT::
    add a,a
    ld e,a
    ld d,0
    ld hl,wV32CountT
    add hl,de
    ld a,[hli]
    ld [wV32CountTempValue],a
    ld a,[hl]
    ld [wV32CountTempValue+1],a
    ret

; A=index 0..4; stores wV32CountTempValue into T[index].
V32CountStoreT::
    add a,a
    ld e,a
    ld d,0
    ld hl,wV32CountT
    add hl,de
    ld a,[wV32CountTempValue]
    ld [hli],a
    ld a,[wV32CountTempValue+1]
    ld [hl],a
    ret

; A=index 0..3 -> A=reverse[index].
V32CountLoadReverse::
    ld e,a
    ld d,0
    ld hl,wV32CountReverse
    add hl,de
    ld a,[hl]
    ret

; A=slot id: 1=value, 2=spare, 3=B[2], 4=B[3].
V32CountLoadSlot::
    cp 1
    jr z,.value
    cp 2
    jr z,.spare
    cp 3
    jr z,.b2
    cp 4
    jr z,.b3
    xor a
    ld [wV32CountTempOffset],a
    ld [wV32CountTempOffset+1],a
    ld [wV32CountTempOffset+2],a
    ld [wV32CountTempLength],a
    ld [wV32CountTempLength+1],a
    ret
.value:
    ld a,[wV32CountValueOffset]
    ld [wV32CountTempOffset],a
    ld a,[wV32CountValueOffset+1]
    ld [wV32CountTempOffset+1],a
    ld a,[wV32CountValueOffset+2]
    ld [wV32CountTempOffset+2],a
    ld a,[wV32CountValueLength]
    ld [wV32CountTempLength],a
    ld a,[wV32CountValueLength+1]
    ld [wV32CountTempLength+1],a
    ret
.spare:
    ld a,[wV32CountSpareOffset]
    ld [wV32CountTempOffset],a
    ld a,[wV32CountSpareOffset+1]
    ld [wV32CountTempOffset+1],a
    ld a,[wV32CountSpareOffset+2]
    ld [wV32CountTempOffset+2],a
    ld a,[wV32CountSpareLength]
    ld [wV32CountTempLength],a
    ld a,[wV32CountSpareLength+1]
    ld [wV32CountTempLength+1],a
    ret
.b2:
    ld a,[wV32CountB2Offset]
    ld [wV32CountTempOffset],a
    ld a,[wV32CountB2Offset+1]
    ld [wV32CountTempOffset+1],a
    ld a,[wV32CountB2Offset+2]
    ld [wV32CountTempOffset+2],a
    ld a,[wV32CountB2Length]
    ld [wV32CountTempLength],a
    ld a,[wV32CountB2Length+1]
    ld [wV32CountTempLength+1],a
    ret
.b3:
    ld a,[wV32CountB3Offset]
    ld [wV32CountTempOffset],a
    ld a,[wV32CountB3Offset+1]
    ld [wV32CountTempOffset+1],a
    ld a,[wV32CountB3Offset+2]
    ld [wV32CountTempOffset+2],a
    ld a,[wV32CountB3Length]
    ld [wV32CountTempLength],a
    ld a,[wV32CountB3Length+1]
    ld [wV32CountTempLength+1],a
    ret

; A=slot id -> load offset/length as the current work value.
V32CountSetWorkSlot::
    ld [wV32CountWorkId],a
    call V32CountLoadSlot
    ld a,[wV32CountTempOffset]
    ld [wV32CountWorkOffset],a
    ld a,[wV32CountTempOffset+1]
    ld [wV32CountWorkOffset+1],a
    ld a,[wV32CountTempOffset+2]
    ld [wV32CountWorkOffset+2],a
    ld a,[wV32CountTempLength]
    ld [wV32CountWorkLength],a
    ld a,[wV32CountTempLength+1]
    ld [wV32CountWorkLength+1],a
    ret

V32CountStoreWorkLength::
    ld a,[wV32CountWorkId]
    cp 1
    jr z,.value
    cp 2
    jr z,.spare
    cp 3
    jr z,.b2
    cp 4
    ret nz
.b3:
    ld a,[wV32CountWorkLength]
    ld [wV32CountB3Length],a
    ld a,[wV32CountWorkLength+1]
    ld [wV32CountB3Length+1],a
    ret
.b2:
    ld a,[wV32CountWorkLength]
    ld [wV32CountB2Length],a
    ld a,[wV32CountWorkLength+1]
    ld [wV32CountB2Length+1],a
    ret
.spare:
    ld a,[wV32CountWorkLength]
    ld [wV32CountSpareLength],a
    ld a,[wV32CountWorkLength+1]
    ld [wV32CountSpareLength+1],a
    ret
.value:
    ld a,[wV32CountWorkLength]
    ld [wV32CountValueLength],a
    ld a,[wV32CountWorkLength+1]
    ld [wV32CountValueLength+1],a
    ret

; A=destination slot id, B=source slot id; result is added in-place to dst.
V32CountAddByIds::
    ld [wV32CountAddDstId],a
    ld a,b
    ld [wV32CountAddSrcId],a
    ld a,[wV32CountAddDstId]
    call V32CountLoadSlot
    ld a,[wV32CountTempOffset]
    ld [wV32CountAddDstOffset],a
    ld a,[wV32CountTempOffset+1]
    ld [wV32CountAddDstOffset+1],a
    ld a,[wV32CountTempOffset+2]
    ld [wV32CountAddDstOffset+2],a
    ld a,[wV32CountTempLength]
    ld [wV32CountAddDstLength],a
    ld a,[wV32CountTempLength+1]
    ld [wV32CountAddDstLength+1],a
    ld a,[wV32CountAddSrcId]
    call V32CountLoadSlot
    ld a,[wV32CountTempOffset]
    ld [wV32CountAddSrcOffset],a
    ld a,[wV32CountTempOffset+1]
    ld [wV32CountAddSrcOffset+1],a
    ld a,[wV32CountTempOffset+2]
    ld [wV32CountAddSrcOffset+2],a
    ld a,[wV32CountTempLength]
    ld [wV32CountAddSrcLength],a
    ld a,[wV32CountTempLength+1]
    ld [wV32CountAddSrcLength+1],a
    call V32CountAddInPlace
    ld a,[wV32CountStatus]
    or a
    ret nz
    ld a,[wV32CountAddDstId]
    call V32CountStoreSlotLength
    ret

V32CountStoreSlotLength::
    ; Input A=slot id, new length in wV32CountAddDstLength.
    cp 1
    jr z,.value
    cp 2
    jr z,.spare
    cp 3
    jr z,.b2
    cp 4
    ret nz
.b3:
    ld a,[wV32CountAddDstLength]
    ld [wV32CountB3Length],a
    ld a,[wV32CountAddDstLength+1]
    ld [wV32CountB3Length+1],a
    ret
.b2:
    ld a,[wV32CountAddDstLength]
    ld [wV32CountB2Length],a
    ld a,[wV32CountAddDstLength+1]
    ld [wV32CountB2Length+1],a
    ret
.spare:
    ld a,[wV32CountAddDstLength]
    ld [wV32CountSpareLength],a
    ld a,[wV32CountAddDstLength+1]
    ld [wV32CountSpareLength+1],a
    ret
.value:
    ld a,[wV32CountAddDstLength]
    ld [wV32CountValueLength],a
    ld a,[wV32CountAddDstLength+1]
    ld [wV32CountValueLength+1],a
    ret

; Bytewise arena addition. Correct across descriptor and bank boundaries;
; native performance optimization is a separate measured step.
V32CountAddInPlace::
    ; maxLen = max(dstLen,srcLen); require maxLen < slot capacity.
    ld a,[wV32CountAddDstLength+1]
    ld b,a
    ld a,[wV32CountAddSrcLength+1]
    cp b
    jr c,.useDstLength
    jr nz,.useSrcLength
    ld a,[wV32CountAddDstLength]
    ld b,a
    ld a,[wV32CountAddSrcLength]
    cp b
    jr c,.useDstLength
.useSrcLength:
    ld a,[wV32CountAddSrcLength]
    ld [wV32CountAddMaxLength],a
    ld a,[wV32CountAddSrcLength+1]
    ld [wV32CountAddMaxLength+1],a
    jr .lengthReady
.useDstLength:
    ld a,[wV32CountAddDstLength]
    ld [wV32CountAddMaxLength],a
    ld a,[wV32CountAddDstLength+1]
    ld [wV32CountAddMaxLength+1],a
.lengthReady:
    ld a,[wV32CountAddMaxLength+1]
    cp $07
    jp c,.capacityOk
    jp nz,.capacityFailure
    ld a,[wV32CountAddMaxLength]
    cp $d0
    jp nc,.capacityFailure
.capacityOk:
    xor a
    ld [wV32CountAddIndex],a
    ld [wV32CountAddIndex+1],a
    ld [wV32CountAddCarry],a
.addLoop:
    ; Stop when index == maxLen.
    ld a,[wV32CountAddIndex+1]
    ld b,a
    ld a,[wV32CountAddMaxLength+1]
    cp b
    jr nz,.addByte
    ld a,[wV32CountAddIndex]
    ld b,a
    ld a,[wV32CountAddMaxLength]
    cp b
    jp z,.addDone
.addByte:
    ; Read destination byte or logical zero.
    ld a,[wV32CountAddDstOffset]
    ld [wV32CountTempOffset],a
    ld a,[wV32CountAddDstOffset+1]
    ld [wV32CountTempOffset+1],a
    ld a,[wV32CountAddDstOffset+2]
    ld [wV32CountTempOffset+2],a
    ld a,[wV32CountAddDstLength]
    ld [wV32CountTempLength],a
    ld a,[wV32CountAddDstLength+1]
    ld [wV32CountTempLength+1],a
    call V32CountReadSlotByte
    ld a,[wV32CountTempByte]
    ld [wV32CountByteA],a
    ld a,[wV32CountStatus]
    or a
    ret nz
    ; Read source byte or logical zero.
    ld a,[wV32CountAddSrcOffset]
    ld [wV32CountTempOffset],a
    ld a,[wV32CountAddSrcOffset+1]
    ld [wV32CountTempOffset+1],a
    ld a,[wV32CountAddSrcOffset+2]
    ld [wV32CountTempOffset+2],a
    ld a,[wV32CountAddSrcLength]
    ld [wV32CountTempLength],a
    ld a,[wV32CountAddSrcLength+1]
    ld [wV32CountTempLength+1],a
    call V32CountReadSlotByte
    ld a,[wV32CountTempByte]
    ld [wV32CountByteB],a
    ld a,[wV32CountStatus]
    or a
    ret nz
    ; sum = A+B+carry, with carry preserved across all bytes.
    ld a,[wV32CountByteA]
    ld b,a
    ld a,[wV32CountByteB]
    add a,b
    ld [wV32CountByteSum],a
    ld a,0
    adc a,0
    ld [wV32CountAddCarryTemp],a
    ld a,[wV32CountByteSum]
    ld b,a
    ld a,[wV32CountAddCarry]
    add a,b
    ld [wV32CountByteSum],a
    ld a,0
    adc a,0
    ld b,a
    ld a,[wV32CountAddCarryTemp]
    or b
    ld [wV32CountAddCarry],a
    ; Write the result byte to the destination slot.
    call V32CountBuildDstCursor
    ld a,[wV32CountByteSum]
    ld [wV32ArenaStage],a
    ld a,1
    ld [wV32ArenaMaxChunk],a
    call V32ArenaWriteChunk
    ld a,[wV32ArenaStatus]
    or a
    jp nz,.arenaFailure
    ld hl,wV32CountAddIndex
    inc [hl]
    jp nz,.addLoop
    inc hl
    inc [hl]
    jp .addLoop
.addDone:
    ; Append the final carry if required.
    ld a,[wV32CountAddCarry]
    or a
    jr z,.lengthNoCarry
    call V32CountBuildDstEndCursor
    ld a,1
    ld [wV32ArenaStage],a
    ld a,1
    ld [wV32ArenaMaxChunk],a
    call V32ArenaWriteChunk
    ld a,[wV32ArenaStatus]
    or a
    jp nz,.arenaFailure
    ld a,[wV32CountAddMaxLength]
    add a,1
    ld [wV32CountAddDstLength],a
    ld a,[wV32CountAddMaxLength+1]
    adc 0
    ld [wV32CountAddDstLength+1],a
    ret
.lengthNoCarry:
    ld a,[wV32CountAddMaxLength]
    ld [wV32CountAddDstLength],a
    ld a,[wV32CountAddMaxLength+1]
    ld [wV32CountAddDstLength+1],a
    ret
.capacityFailure:
    ld a,5
    ld [wV32CountStatus],a
    ret
.arenaFailure:
    ld a,[wV32ArenaStatus]
    ld [wV32CountStatus],a
    ret

; Uses wV32CountTempOffset/Length and AddIndex; returns byte or zero.
V32CountReadSlotByte::
    ld a,[wV32CountAddIndex+1]
    ld b,a
    ld a,[wV32CountTempLength+1]
    cp b
    jr c,.zero
    jr nz,.read
    ld a,[wV32CountAddIndex]
    ld b,a
    ld a,[wV32CountTempLength]
    cp b
    jr c,.zero
    jr z,.zero
.read:
    ld a,[wV32CountTempOffset]
    ld [wV32ArenaCursor],a
    ld a,[wV32CountTempOffset+1]
    ld [wV32ArenaCursor+1],a
    ld a,[wV32CountTempOffset+2]
    ld [wV32ArenaCursor+2],a
    ld a,[wV32CountAddIndex]
    ld b,a
    ld a,[wV32ArenaCursor]
    add a,b
    ld [wV32ArenaCursor],a
    ld a,[wV32CountAddIndex+1]
    ld b,a
    ld a,[wV32ArenaCursor+1]
    adc a,b
    ld [wV32ArenaCursor+1],a
    ld a,[wV32ArenaCursor+2]
    adc a,0
    ld [wV32ArenaCursor+2],a
    ld a,1
    ld [wV32ArenaMaxChunk],a
    call V32ArenaReadChunk
    ld a,[wV32ArenaStatus]
    or a
    jr nz,.arenaFailure
    ld a,[wV32ArenaStage]
    ld [wV32CountTempByte],a
    ret
.zero:
    xor a
    ld [wV32CountTempByte],a
    ret
.arenaFailure:
    ld a,[wV32ArenaStatus]
    ld [wV32CountStatus],a
    ret

V32CountBuildDstCursor::
    ld a,[wV32CountAddDstOffset]
    ld [wV32ArenaCursor],a
    ld a,[wV32CountAddDstOffset+1]
    ld [wV32ArenaCursor+1],a
    ld a,[wV32CountAddDstOffset+2]
    ld [wV32ArenaCursor+2],a
    ld a,[wV32CountAddIndex]
    ld b,a
    ld a,[wV32ArenaCursor]
    add a,b
    ld [wV32ArenaCursor],a
    ld a,[wV32CountAddIndex+1]
    ld b,a
    ld a,[wV32ArenaCursor+1]
    adc a,b
    ld [wV32ArenaCursor+1],a
    ld a,[wV32ArenaCursor+2]
    adc a,0
    ld [wV32ArenaCursor+2],a
    ret

V32CountBuildDstEndCursor::
    ld a,[wV32CountAddDstOffset]
    ld [wV32ArenaCursor],a
    ld a,[wV32CountAddDstOffset+1]
    ld [wV32ArenaCursor+1],a
    ld a,[wV32CountAddDstOffset+2]
    ld [wV32ArenaCursor+2],a
    ld a,[wV32CountAddMaxLength]
    ld b,a
    ld a,[wV32ArenaCursor]
    add a,b
    ld [wV32ArenaCursor],a
    ld a,[wV32CountAddMaxLength+1]
    ld b,a
    ld a,[wV32ArenaCursor+1]
    adc a,b
    ld [wV32ArenaCursor+1],a
    ld a,[wV32ArenaCursor+2]
    adc a,0
    ld [wV32ArenaCursor+2],a
    ret

; Work-slot ratio: value *= numerator / denominator, exact by recurrence.
V32CountRatio::
    ld a,[wV32CountWorkLength]
    ld b,a
    ld a,[wV32CountWorkLength+1]
    or b
    ret z
    ld a,[wV32CountNumerator]
    ld b,a
    ld a,[wV32CountNumerator+1]
    or b
    jr nz,.nonZeroNumerator
    xor a
    ld [wV32CountWorkLength],a
    ld [wV32CountWorkLength+1],a
    call V32CountStoreWorkLength
    ret
.nonZeroNumerator:
    ld a,[wV32CountNumerator+1]
    or a
    jr nz,.multiply
    ld a,[wV32CountNumerator]
    cp 1
    jr z,.skipMultiply
.multiply:
    call V32CountLoadArith
    ld a,[wV32CountNumerator]
    ld [wV32ArithFactor],a
    ld a,[wV32CountNumerator+1]
    ld [wV32ArithFactor+1],a
    call V32MulSmall
    ld a,[wV32ArithStatus]
    or a
    jr nz,.arithFailure
    ld a,[wV32ArithLength]
    ld [wV32CountWorkLength],a
    ld a,[wV32ArithLength+1]
    ld [wV32CountWorkLength+1],a
.skipMultiply:
    ld a,[wV32CountDenominator+1]
    or a
    jr nz,.divide
    ld a,[wV32CountDenominator]
    cp 1
    jr z,.store
.divide:
    call V32CountLoadArith
    ld a,[wV32CountDenominator]
    ld [wV32ArithDivisor],a
    ld a,[wV32CountDenominator+1]
    ld [wV32ArithDivisor+1],a
    call V32DivSmallExact
    ld a,[wV32ArithStatus]
    or a
    jr nz,.arithFailure
    ld a,[wV32ArithLength]
    ld [wV32CountWorkLength],a
    ld a,[wV32ArithLength+1]
    ld [wV32CountWorkLength+1],a
.store:
    call V32CountStoreWorkLength
    ret
.arithFailure:
    ld a,[wV32ArithStatus]
    ld [wV32CountStatus],a
    ret

; Work-slot multiplication by C(n,k), using only mulSmall/divSmall.
V32CountChooseMultiply::
    ; base = n-k.
    ld a,[wV32CountChooseN]
    ld b,a
    ld a,[wV32CountChooseK]
    ld c,a
    ld a,b
    sub c
    ld [wV32CountChooseBase],a
    ld a,[wV32CountChooseN+1]
    ld b,a
    ld a,[wV32CountChooseK+1]
    ld c,a
    ld a,b
    sbc c
    ld [wV32CountChooseBase+1],a
    ; If k > n-k, swap k and base.
    ld a,[wV32CountChooseBase+1]
    ld b,a
    ld a,[wV32CountChooseK+1]
    cp b
    jr c,.chooseReady
    jr nz,.swapChoose
    ld a,[wV32CountChooseBase]
    ld b,a
    ld a,[wV32CountChooseK]
    cp b
    jr c,.chooseReady
    jr z,.chooseReady
.swapChoose:
    ld a,[wV32CountChooseK]
    ld [wV32CountTempValue],a
    ld a,[wV32CountChooseK+1]
    ld [wV32CountTempValue+1],a
    ld a,[wV32CountChooseBase]
    ld [wV32CountChooseK],a
    ld a,[wV32CountChooseBase+1]
    ld [wV32CountChooseK+1],a
    ld a,[wV32CountTempValue]
    ld [wV32CountChooseBase],a
    ld a,[wV32CountTempValue+1]
    ld [wV32CountChooseBase+1],a
.chooseReady:
    ld a,1
    ld [wV32CountChooseI],a
    xor a
    ld [wV32CountChooseI+1],a
.chooseLoop:
    ; Continue while i <= chosen k.
    ld a,[wV32CountChooseI+1]
    ld b,a
    ld a,[wV32CountChooseK+1]
    cp b
    jr c,.chooseDone
    jr nz,.chooseBody
    ld a,[wV32CountChooseI]
    ld b,a
    ld a,[wV32CountChooseK]
    cp b
    jr c,.chooseDone
.chooseBody:
    ; factor = base+i.
    ld a,[wV32CountChooseBase]
    ld b,a
    ld a,[wV32CountChooseI]
    add a,b
    ld [wV32ArithFactor],a
    ld a,[wV32CountChooseBase+1]
    ld b,a
    ld a,[wV32CountChooseI+1]
    adc a,b
    ld [wV32ArithFactor+1],a
    call V32CountLoadArith
    call V32MulSmall
    ld a,[wV32ArithStatus]
    or a
    jr nz,.arithFailure
    ld a,[wV32ArithLength]
    ld [wV32CountWorkLength],a
    ld a,[wV32ArithLength+1]
    ld [wV32CountWorkLength+1],a
    ; Divide by i; i=1 is an identity.
    ld a,[wV32CountChooseI+1]
    or a
    jr nz,.doChooseDivide
    ld a,[wV32CountChooseI]
    cp 1
    jr z,.skipChooseDivide
.doChooseDivide:
    call V32CountLoadArith
    ld a,[wV32CountChooseI]
    ld [wV32ArithDivisor],a
    ld a,[wV32CountChooseI+1]
    ld [wV32ArithDivisor+1],a
    call V32DivSmallExact
    ld a,[wV32ArithStatus]
    or a
    jr nz,.arithFailure
    ld a,[wV32ArithLength]
    ld [wV32CountWorkLength],a
    ld a,[wV32ArithLength+1]
    ld [wV32CountWorkLength+1],a
.skipChooseDivide:
    ld hl,wV32CountChooseI
    inc [hl]
    jr nz,.chooseLoop
    inc hl
    inc [hl]
    jp .chooseLoop
.chooseDone:
    call V32CountStoreWorkLength
    ret
.arithFailure:
    ld a,[wV32ArithStatus]
    ld [wV32CountStatus],a
    ret

V32CountLoadArith::
    ld a,[wV32CountWorkOffset]
    ld [wV32ArithSlotOffset],a
    ld a,[wV32CountWorkOffset+1]
    ld [wV32ArithSlotOffset+1],a
    ld a,[wV32CountWorkOffset+2]
    ld [wV32ArithSlotOffset+2],a
    ld a,$d0
    ld [wV32ArithCapacity],a
    ld a,$07
    ld [wV32ArithCapacity+1],a
    ld a,[wV32CountWorkLength]
    ld [wV32ArithLength],a
    ld a,[wV32CountWorkLength+1]
    ld [wV32ArithLength+1],a
    ret

; Explicitly scrub the four fixed slots after the caller has consumed result.
V32CountScrubWorkspace::
    ld hl,wV32ArenaStage
    ld bc,256
    xor a
.scrubStage:
    ld [hli],a
    dec bc
    ld a,b
    or c
    jr z,.scrubStageDone
    xor a
    jr .scrubStage
.scrubStageDone:
    xor a
    ld [wV32CountScrubCursor],a
    ld [wV32CountScrubCursor+1],a
    ld [wV32CountScrubCursor+2],a
    ld a,$40
    ld [wV32CountScrubRemaining],a
    ld a,$1f
    ld [wV32CountScrubRemaining+1],a
.scrubLoop:
    ld a,[wV32CountScrubRemaining]
    ld b,a
    ld a,[wV32CountScrubRemaining+1]
    or b
    jr z,.scrubDone
    ld a,[wV32CountScrubCursor]
    ld [wV32ArenaCursor],a
    ld a,[wV32CountScrubCursor+1]
    ld [wV32ArenaCursor+1],a
    ld a,[wV32CountScrubCursor+2]
    ld [wV32ArenaCursor+2],a
    ld a,[wV32CountScrubRemaining+1]
    or a
    jr nz,.scrubFullChunk
    ld a,[wV32CountScrubRemaining]
    ld [wV32ArenaMaxChunk],a
    jr .scrubChunkReady
.scrubFullChunk:
    xor a
    ld [wV32ArenaMaxChunk],a
.scrubChunkReady:
    call V32ArenaWriteChunk
    ld a,[wV32ArenaStatus]
    or a
    jr nz,.scrubFailure
    ; remaining -= actual chunk length.
    ld a,[wV32CountScrubRemaining]
    ld b,a
    ld a,[wV32ArenaChunkLen]
    ld c,a
    ld a,b
    sub c
    ld [wV32CountScrubRemaining],a
    ld a,[wV32CountScrubRemaining+1]
    ld b,a
    ld a,[wV32ArenaChunkLen+1]
    ld c,a
    ld a,b
    sbc c
    ld [wV32CountScrubRemaining+1],a
    ; cursor += actual chunk length.
    ld a,[wV32CountScrubCursor]
    ld b,a
    ld a,[wV32ArenaChunkLen]
    add a,b
    ld [wV32CountScrubCursor],a
    ld a,[wV32CountScrubCursor+1]
    ld b,a
    ld a,[wV32ArenaChunkLen+1]
    adc a,b
    ld [wV32CountScrubCursor+1],a
    ld a,[wV32CountScrubCursor+2]
    adc a,0
    ld [wV32CountScrubCursor+2],a
    jp .scrubLoop
.scrubDone:
    xor a
    ld [wV32CountValueLength],a
    ld [wV32CountValueLength+1],a
    ld [wV32CountSpareLength],a
    ld [wV32CountSpareLength+1],a
    ld [wV32CountB2Length],a
    ld [wV32CountB2Length+1],a
    ld [wV32CountB3Length],a
    ld [wV32CountB3Length+1],a
    ld [wV32CountStatus],a
    ret
.scrubFailure:
    ld a,[wV32ArenaStatus]
    ld [wV32CountStatus],a
    ; Encode the failing logical cursor in 32-byte units.
    ld a,[wV32CountScrubCursor+1]
    and $0f
    swap a
    srl a
    ld b,a
    ld a,[wV32CountScrubCursor]
    and $e0
    srl a
    srl a
    srl a
    srl a
    srl a
    or b
    ld [wPhase],a
    ret

; QA helper: expected bytes are a Python-forward-oracle fixture in ROM.
QA_CountRun::
    call V32CountSuffix
    ld a,[wV32CountStatus]
    or a
    jr z,.statusOk
    add a,$a0
    ld [wPhase],a
    jp QA_Failure
.statusOk:
    ld a,$d1
    ld [wPhase],a
    ld a,[wV32CountResultLength]
    ld b,a
    ld a,[wV32CountExpectedLength]
    cp b
    jr z,.lengthOk
    ld a,$b0
    ld [wPhase],a
    jp QA_Failure
.lengthOk:
    ld a,$d3
    ld [wPhase],a
    call QA_CountAssert
    ld a,$d4
    ld [wPhase],a
    call V32CountScrubWorkspace
    ld a,[wV32CountStatus]
    or a
    jr z,.scrubOk
    jp QA_Failure
.scrubOk:
    call QA_CountCheckScrub
    ld a,$d6
    ld [wPhase],a
    ret

QA_CountAssert::
    xor a
    ld [wV32CountExpectedIndex],a
    ld [wV32CountExpectedIndex+1],a
.assertLoop:
    ld a,[wV32CountExpectedIndex]
    ld b,a
    ld a,[wV32CountExpectedLength]
    cp b
    ret z
    ; Read resultOffset+index.
    ld a,[wV32CountResultOffset]
    ld [wV32ArenaCursor],a
    ld a,[wV32CountResultOffset+1]
    ld [wV32ArenaCursor+1],a
    ld a,[wV32CountResultOffset+2]
    ld [wV32ArenaCursor+2],a
    ld a,[wV32CountExpectedIndex]
    ld b,a
    ld a,[wV32ArenaCursor]
    add a,b
    ld [wV32ArenaCursor],a
    ld a,[wV32CountExpectedIndex+1]
    ld b,a
    ld a,[wV32ArenaCursor+1]
    adc a,b
    ld [wV32ArenaCursor+1],a
    ld a,[wV32ArenaCursor+2]
    adc a,0
    ld [wV32ArenaCursor+2],a
    ld a,1
    ld [wV32ArenaMaxChunk],a
    call V32ArenaReadChunk
    ld a,[wV32ArenaStatus]
    or a
    jr z,.readOk
    ld a,$d7
    ld [wPhase],a
    jp QA_Failure
.readOk:
    ld a,[wV32CountExpectedPtr]
    ld l,a
    ld a,[wV32CountExpectedPtr+1]
    ld h,a
    ld a,[hli]
    ld [wV32CountTempByte],a
    ld a,l
    ld [wV32CountExpectedPtr],a
    ld a,h
    ld [wV32CountExpectedPtr+1],a
    ld a,[wV32ArenaStage]
    ld b,a
    ld a,[wV32CountTempByte]
    cp b
    jr z,.byteOk
    ld a,[wV32CountExpectedIndex]
    add a,$e0
    ld [wPhase],a
    jp QA_Failure
.byteOk:
    ld hl,wV32CountExpectedIndex
    inc [hl]
    jr nz,.assertLoop
    inc hl
    inc [hl]
    jp .assertLoop

QA_CountCheckScrub::
    xor a
    ld [wV32CountScrubCursor],a
    ld [wV32CountScrubCursor+1],a
    ld [wV32CountScrubCursor+2],a
    ld a,$40
    ld [wV32CountScrubRemaining],a
    ld a,$1f
    ld [wV32CountScrubRemaining+1],a
.checkLoop:
    ld a,[wV32CountScrubRemaining]
    ld b,a
    ld a,[wV32CountScrubRemaining+1]
    or b
    ret z
    ld a,[wV32CountScrubCursor]
    ld [wV32ArenaCursor],a
    ld a,[wV32CountScrubCursor+1]
    ld [wV32ArenaCursor+1],a
    ld a,[wV32CountScrubCursor+2]
    ld [wV32ArenaCursor+2],a
    ld a,[wV32CountScrubRemaining+1]
    or a
    jr nz,.checkFullChunk
    ld a,[wV32CountScrubRemaining]
    ld [wV32ArenaMaxChunk],a
    jr .checkChunkReady
.checkFullChunk:
    xor a
    ld [wV32ArenaMaxChunk],a
.checkChunkReady:
    call V32ArenaReadChunk
    ld a,[wV32ArenaStatus]
    or a
    jr z,.scrubReadOk
    ld a,$d8
    ld [wPhase],a
    jp QA_Failure
.scrubReadOk:
    ld a,[wV32ArenaChunkLen]
    ld b,a
    ld a,[wV32ArenaChunkLen+1]
    ld c,a
    ld hl,wV32ArenaStage
    ; Check exactly the returned 1..256 bytes for zero.
    ld a,b
    or c
    jr z,.advance
    ld d,b
    ld e,c
    ; BC = chunk length; B may be 0 for 256, so use 16-bit counter.
    ld c,b
    ld b,e
.zeroCheck:
    ld a,[hli]
    or a
    jr z,.scrubByteOk
    ld a,$d9
    ld [wPhase],a
    jp QA_Failure
.scrubByteOk:
    dec bc
    ld a,b
    or c
    jr nz,.zeroCheck
.advance:
    ld a,[wV32CountScrubRemaining]
    ld b,a
    ld a,[wV32ArenaChunkLen]
    ld c,a
    ld a,b
    sub c
    ld [wV32CountScrubRemaining],a
    ld a,[wV32CountScrubRemaining+1]
    ld b,a
    ld a,[wV32ArenaChunkLen+1]
    ld c,a
    ld a,b
    sbc c
    ld [wV32CountScrubRemaining+1],a
    ld a,[wV32CountScrubCursor]
    ld b,a
    ld a,[wV32ArenaChunkLen]
    add a,b
    ld [wV32CountScrubCursor],a
    ld a,[wV32CountScrubCursor+1]
    ld b,a
    ld a,[wV32ArenaChunkLen+1]
    adc a,b
    ld [wV32CountScrubCursor+1],a
    ld a,[wV32CountScrubCursor+2]
    adc a,0
    ld [wV32CountScrubCursor+2],a
    jp .checkLoop

