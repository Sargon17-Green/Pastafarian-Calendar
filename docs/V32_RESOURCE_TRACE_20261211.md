# V32፡ ልክዐ T ወstack

PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ

## ሰማዕት

HEAD ዘተመርመረ፡ `74f77c3150553e7471bd7ab87f67d89d9e04980e`።
[CI48743158817](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48743158817)
ተፈጸመ፡ 28/28 ሰመሩ፤ 28/28 logs ይሠምሩ ምስለ SHA።
verify `149840136761`፡ AC.1 10/10 መስመራት፡ 50/50 ውጽአት፤
exact-prefix 6/6 መንገድ፡ rank1/middle/last ለL=5778 ሰመሩ።
9/9 ZIP ተመርመሩ በSHA256 ወCRC፤ 2/2 QA manifests ሰመሩ።

CI48663985624 ዘቀደመ፡ 28/28 ሰመሩ። ወሰነ ታሕታይ ዘኀሙስቱ
ሞዱሎ 8,524,114,624 T፡ 97,234,624 T እምbudget ይበልጥ።

## fourTight

`[7927,7949,7993,8009]`፤ checkpoint `d=2900`።
ወሰነ ብዝኃት 31,877 bits፤ ምርተ CRT 31,878 bits።

| ሕሳብ | T |
| --- | ---: |
| budget | 8,426,880,000 |
| count + CRT floor + ring floor + output | 8,372,334,764 |
| ተረፍ | 54,545,236 |
| count + CRT model + ring floor + output | 8,535,021,936 |
| count + CRT model + ring design + output | 9,209,450,720 |

ወሰነ ታሕታይ አኮ ወሰነ ላዕላይ። ዝንቱ ተረፍ ኢያጸንዕ
ተወክፎ 120,000 frames። ክልኤቱ ድኅረኞች ሕሳባት አኮ ልክዐ ROM።
count scratch `89,148/98,134 B`። ሙሉ V32 T ወstack ገና ኢተለክዑ።

## መለኪያ ዘተገብረ

[ፍሬ JSON](../tests/evidence/sm83_v32_resource_trace_20261211.json)፤
[መለኪያ](../tests/test_sm83_v32_resource_trace.py)።

ROM እምartifact `16499866706`፤ ZIP SHA256
`bd28a3ecd4e4dc8a6ff7f3b0f1939e99b39138055bee4963f7bd542f1b99d421`።
ROM SHA256 `e840807030c468871e31515c62587a07430b116586739d53203b2356e86aae0d`።
PyBoy 2.9.0፡ DMG። ልክዕ ተገብረ በLinux፡ 768 MiB ወሰነ virtual memory፡
190 s ወሰነ CPU፡ 200 s ወሰነ ግዳም፡ 180 s ወ12,000 frames ወሰነ ውስጥ።

| ልክዕ | ፍሬ |
| --- | ---: |
| Start → Done፡ boot ዘእንበለ | 55,713,392 T |
| frames፡ boot ምስለ | 859 |
| ጥሪታት ዘተመዘገቡ | 2,111 |
| hook addresses | 39 |
| SP samples | 4,224 |
| ወሰነ ታሕታይ እምstack writes | 20 B |
| ወሰነ ላዕላይ እምcontrol flow | 20 B |
| ኵነታት ዘተመርመሩ | 411,949 |

ክልኤቱ ወሰናት እኩላን፤ ጥልቀተ stack ዘዝንቱ ROM 20 B በግልጽ።
SP ተመልሰ `$DFFF`፤ ንጽጽረ 302-byte product ምስለ Python integer ሰመረ።
`sampledMaxStackBytes=14` ናሁ ውጽአተ 4,224 ንኡሳን ልክዓት፤
አኮ ጥልቀተ stack ኵሉ። 20 B ተጸንዐ በክልኤቱ ወሰናት።

| ተግባር | ጥሪታት | ዐቢይ T ለአሐዱ ጥሪ |
| --- | ---: | ---: |
| V32MulSmall | 121 | 1,043,924 |
| V32DivSmallExact | 117 | 2,660,448 |
| V32CountSuffix | 6 | 10,220,524 |
| V32ArenaReadChunk | 1,122 | 16,072 |
| V32ArenaWriteChunk | 744 | 13,940 |
| V32ArenaResolveOwners | 1 | 18,212 |

ልክዐ ጥሪ እምመግቢያ እስከ መምለስ፡ RET ምስለ፡ CALL ዘእምአፍአ
ዘእንበለ። ተግባራት ይትካተቱ፤ ኢትደምር ጊዜያቶሙ ከመ ጊዜ ነፍስ።
መለኪያ ንኡስ ሰመረ፦ 100 T/6 B ወ224 T/6 B፡ ካልእ ድግም ጥሪ ምስለ።

## ኪዳን

መለኪያ ያነብብ `SHA256SUMS`፡ `SOURCE_SHA`፡ ROM፡ map ወsymbols።
7 ምንጫተ assembly ያነጻጽር ምስለ ምንጨ ቅርንጫፍ።
መንገደ opcode ያጸንዕ እም`Start`። ዘኢታወቀ opcode፡ indirect jump፡
interrupt፡ ውላጤ SP ዘኢተወሰነ፡ ወrecursion ዘየሕልፍ ወሰነ ይትከላእ።
ጽሑፈ ROM ኢይትወለጥ በፋይል። በWRAM `$DDFF..$DFFE` ይጸሐፍ
`FF` ቅድመ ቀዳሚ CALL፤ map ያጸንዕ አልቦ ካልእ allocation በዝንቱ ቦታ።
ውላጤ ዘተረክበ ይሁብ ወሰነ ታሕታይ፤ control flow ይሁብ ወሰነ ላዕላይ።
እኩልነት ባሕቲቱ ያስምይ `isolatedStackHighWaterExact=true`።

hook ዘሙሉ hot path ቀደም ተዓግተ ዘእንበለ ሕልፈተ CPU counter።
መለኪያ ዘይእዜ 39 ድንበራት ባሕቲቶሙ ይጠቀም፤
32 እኩላን counter samples ያቋርጡ ግብረ በ`E_HOOK_CLOCK_STALL`።
ዘኢሰምረ መለኪያ ኢኮነ ፍርደ አልጎሪዝም።

## NEXT

መርምር CI ዘሐዲስ SHA፡ ወ`RESOURCE_TRACE.json` ዘartifact።
እምድኅረዚ አስተዳሉ modular kernel ዘfourTight፡ ወመለክዕ ሙሉ
count/CRT/rank/unrank፡ bank፡ scrub ወstack። ዝንቱ ፍሬ አኮ
መለኪያ modular kernel፡ አኮ ሙሉ Native V32። Stage1 ዘተርኅወ።
ዕቀብ Native370..396፤ አልቦ Stage2/main/merge/release።

[PyBoy 2.9.0](https://github.com/Baekalfen/PyBoy/blob/v2.9.0/pyboy/pyboy.py)፤
[SM83 opcodes](https://github.com/gbdev/gb-opcodes/blob/master/Opcodes.json)።
