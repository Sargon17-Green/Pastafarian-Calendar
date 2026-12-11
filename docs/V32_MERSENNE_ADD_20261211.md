# V32፡ ድምረ ተረፋት በSM83

PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ

## ሰማዕተ ቀዳማዊ

HEAD ዘተመርመረ፡ `bd2e5f796e860b4ff7f53adfc4defc1c153caea2`።
[CI48756223150](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48756223150)
ገና IN_PROGRESS በጊዜ ዝንቱ ጽሑፍ። 27 jobs ተፈጸሙ ወሰመሩ፤
27 logs ይሠምሩ ምስለ SHA። `verify` ገና ኢተፈጸመ፤ አልቦ ስም
28/28 PASS ለዝንቱ run። 9/9 ZIP ተመርመሩ በSHA256 ወCRC።

`dmg-native-smoke` job `149884250105` ተፈጸመ ወሰመረ።
artifact `16507256128` SHA256፦
`fccc1f2dbdea4cf9b50b5e54ecbfd67aac582ef7b56dd0ff86ba461c8a8df238`።
`SHA256SUMS` 16/16፡ `RESOURCE_TRACE.sha256` 1/1 ወ`SOURCE_SHA` ተጸንዑ።
`RESOURCE_TRACE.json`፡ 55,713,392 T፡ stack 20 B፡ 2,111 ጥሪታት፡
oracle እኩል። ROM SHA256 `e840807030c468871e31515c62587a07430b116586739d53203b2356e86aae0d`።
ዝንቱ ይሠምር ምስለ መለኪያ ቀዳማዊ፤ አኮ ሙሉ V32።

## ክፍል ዘተገብረ

[`V32MersenneAdd`](../src/runtime/v32_mersenne_add.asm) ይገብር
`dst = (dst + src) mod (2^e - 1)` በSM83። ተኀርየ ዝንቱ ክፍል
ከመ carry፡ top mask ወተረፍ 0 ይትጸንዑ በምንጨ assembly።
`fourTight` ይጠቀም `e=[7927,7949,7993,8009]`።

ኪዳን፦ `HL=dst`፡ `DE=src`፡ `BC=W=ceil(e/8)`፡
`A=2^(1+(e-1)%8)-1`። `1<=W<=1002`። ክልኤቱ ምእትዋት
በlittle-endian፡ `0<=dst,src<M`፡ `M=2^e-1`።
ክልኤቱ ቦታት ኢይትካተቱ፤ ኢያሐልፉ 16-bit address፤ ኢይትካተቱ
ምስለ stack ወ`wV32ModTopMask`። ምንጭ ይትዐቀብ፤ AF/BC/DE/HL
ይትወለጡ። ግብር ይኩን በተራ፡ ዘእንበለ interrupt ዘይውልጥ
ዝክር ወregisters። ዝንቱ ክፍል ውስጣዊ፤ ኢይፈትን ምእትዋት
ዘእምአፍአ ኪዳን።

ማስረጃ፦ `s=a+b<2M`። ጸሐፍ `s=L+h*2^e`፡ `h∈{0,1}`።
እስመ `2^e≡1 (mod M)`፡ ተረፉ `L+h`። እመ `h=1`፡
`L+1=s-M<=M-2`፤ carry ኢያሐልፍ መጨረሻ። እመ `h=0`፡
`L<=M`፤ `L=M` ባሕቲቱ ይትወለጥ በ0። በbyte loop፡
`DEC` ዕቀብ carry፤ እስከ ADC ዘይቀጽል ኢይትጠፍእ።

## ፍትነት ወልክዕ

[`ፍትነት`](../tests/test_sm83_v32_mersenne_add.py)፤
[`ፍሬ`](../tests/evidence/sm83_v32_mersenne_add_20261211.json)።
RGBDS 1.0.4፡ PyBoy 2.9.0፡ DMG። **1,987/1,987 ሰመሩ**።
1,244 ኵሎሙ ጥንዶች ለe=2..5፤ 743 ድንበራት፡ carry፡
canonical zero ወዘተወሰነ seed። ልክዐ ትክክለኛነት በPython
`(a+b)%M`፤ አኮ በምንጨ assembly ዘተገለበጠ oracle።
ዕቀባ src፡ ቦታተ ድንበር፡ ውላጤ alignment ወመምለሰ SP
በኵሉ ጥንድ ተጸንዑ። መለኪያ 100 T/6 B ወ224 T/6 B ሰመረ።

| e | W (B) | ፍትነታት | ንኡስ T | ዐቢይ T |
| ---: | ---: | ---: | ---: | ---: |
| 7927 | 991 | 71 | 48,020 | 147,060 |
| 7949 | 994 | 71 | 48,164 | 147,504 |
| 7993 | 1000 | 71 | 48,452 | 148,392 |
| 8009 | 1002 | 71 | 48,548 | 148,688 |

T ይከትት CALL ወRET፤ እሉ ልክዓተ ፍትነት፡ አኮ ወሰነ ላዕላይ
ለኵሉ ሙሉ V32። መለኪያ 2,140 frames ምስለ boot፤ እስከ8
frames ለአሐዱ ጥንድ። 768 MiB virtual memory፡ 190 s CPU፡
200 s ግዳም፡ 180 s ውስጥ ተወሰኑ።

kernel፡ 94 B ROM፡ 1 B ዝክር ቋሚ፡ **6 B stack ምስለ CALL**።
ወሰነ ላዕላይ 6 B በ96 control-flow ኵነታት፤ ወሰነ ታሕታይ 6 B
በcanary ለኵሉ 1,987 ጥንድ። ክልኤቱ እኩላን።
1 B ኢይከትት ምእትዋት፤ QA ይጠቀም ክልኤተ 1,024-byte
WRAM ቦታት። አልቦ ማስረጃ ዘእሉ ቦታት ይሠምሩ ምስለ
ዝክረ ሙሉ calendar። ክፍሉ ኢተደመረ ውስተ production ROM።

ROM SHA256 `cb98822bd6dbfb2cd8037943a21106c11e576fd6981db81b21669af4fe9075f3`።
vector SHA256 `90504bd48ac30f7e7afb2b3161f2cbb50840453751292ed7d06423de20a9637f`።
JSON ይዕቀብ SHA256 ለኵሎሙ ምንጫት። `sourceSHA=bd2e5f7…`
ይመልክት መሠረተ ልክዕ፤ `workingTreeModified=true` ይመልክት
ምንጨ ሐዲስ ቅድመ commit። ቀዳሚ ሙከራ ተዓግተ በheader ኪዳን
MBC5፤ QA header ተስተካከለ፡ ድኅረዚ መለኪያ ሰመረ።

## NEXT

መርምር CI ዘሐዲስ SHA ወartifact ዘ`sm83-v32-mersenne-add`።
አስተዳሉ መቀጸል ምስለ 256-byte chunks፡ ወዕቀብ carry በdescriptor
ወbank ድንበራት፤ ኢትጨምር ክልኤተ 1,024-byte WRAM ቦታት
ውስተ calendar ዘእንበለ ማስረጃ ዝክር። ድኅረዚ ቀጽል modular
mul/div፡ count፡ CRT፡ rank/unrank ወልክዐ ሙሉ T/stack/bank/scrub።
ዕቀብ ወሰነ 120,000 frames። Stage1 ገና ዘተርኅወ፤
አልቦ ተወክፎ ሙሉ V32፡ Stage2፡ main፡ merge ወrelease።
