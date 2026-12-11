; PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
; ድምረ ተረፋት፡ (dst + src) mod (2^e - 1)።
; HL=dst፡ DE=src፡ BC=ceil(e/8)፡ A=2^(1+(e-1)%8)-1።
; ኪዳን፡ 1<=BC<=1002፡ 0<=dst,src<2^e-1።
; ክልኤቱ ቦታት ኢይትካተቱ፤ ቅደም ተከተል little-endian።
; ውጽአት፡ dst ተረፍ ትክክል፤ src ዕቁብ።
; AF/BC/DE/HL ይትወለጡ፤ 1 B ዝክር፡ 4 B stack ዘእንበለ CALL።
; ክፍል ዘፍትነት ባሕቲቱ፤ አኮ ሙሉ V32 ወአኮ bank dispatcher።

SECTION "V32 Mersenne add state", WRAM0
wV32ModTopMask:: ds 1

SECTION "V32 Mersenne add", ROM0
V32MersenneAdd::
    ld [wV32ModTopMask],a
    push hl
    push bc
    ld a,c
    or a
    jr z,.blocksReady
    inc b
.blocksReady:
    xor a
.addByte:
    ld a,[de]
    adc a,[hl]
    ld [hli],a
    inc de
    dec c
    jr nz,.addByte
    dec b
    jr nz,.addByte

    ; carry ዘbase-256 ወተረፍ ዘtop mask።
    ld d,a
    ld a,0
    adc a,0
    ld e,a
    ld a,[wV32ModTopMask]
    ld b,a
    cpl
    and d
    jr z,.foldKnown
    inc e
.foldKnown:
    ld a,d
    and b
    dec hl
    ld [hl],a
    pop bc
    pop hl
    push hl
    push bc
    ld a,e
    or a
    jr z,.foldDone
.foldByte:
    inc [hl]
    jr nz,.foldDone
    inc hl
    jr .foldByte
.foldDone:
    pop bc
    pop hl
    push hl
    push bc

    ; 2^e-1 ይኩን 0፤ ካልእ ተረፍ ይትዐቀብ።
    dec bc
    ld a,b
    or c
    jr z,.topByte
.allOnes:
    ld a,[hli]
    cp $ff
    jr nz,.canonical
    dec bc
    ld a,b
    or c
    jr nz,.allOnes
.topByte:
    ld a,[wV32ModTopMask]
    cp [hl]
    jr nz,.canonical
    pop bc
    pop hl
    xor a
.zero:
    ld [hli],a
    dec bc
    ld a,b
    or c
    jr z,.done
    xor a
    jr .zero
.canonical:
    pop bc
    pop hl
.done:
    ret
V32MersenneAddEnd::
