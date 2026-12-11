# V32፡ fused numerator digit ወፍርደ quarter-square

PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ

## ኪዳን

ዝንቱ ክፍል ይመርምር ብዜተ ባይት ዘእንበለ 8-bit shift/add።
`V32QSMul8` ይሁብ `DE=B*C`፡ B/C ዕቁባን፡ AF/HL ይትወለጡ።
`Q(k)=floor(k*k/4)`፡ `B*C=Q(B+C)-Q(abs(B-C))`።
512 መግቢያት፡ low/high planes፡ 1024 B ROM፤ አልቦ WRAM table።

`V32FusedNumeratorDigit` ይገብር
`s=carry+c0*x+c1*y+lift*mask`፡ `digit=s mod256`፡
`carry=floor(s/256)`። x/y/mask 0..255፤ c0/c1 0..33554431፤
lift −67108863..67108863፤ carry −134217727..134217727።
ምእትዋት 19 B፡ 3 bytes ወ4 LE32፤ c0/c1 unsigned፡ lift/carry signed።
ቀዳማይ15 B ዕቁባን፤ carry4 B ይትወለጥ፡ digit1 B ይወፅእ።
Total/Product ክልኤቱ LE40 5 B፤ ኵሉ state30 B።
ጸዋዒ ያጽንዕ ወሰናተ ምእትዋት፤ አልቦ ውስጣዊ range validation።
አልቦ SRAM/arena/bank መግቢያ፡ አልቦ ውስጣዊ lease ፈተና።
Serialized caller፡ ROM0 table/code፡ ዕቁብ SP፡ AF/BC/DE/HL ይትወለጡ።

`abs(s)<2^35`፤ LE40 ይበቅዕ። ውጽአተ carry ይነብር ውስተ
ኪዳኑ፤ ታሕታይ ባይት ይወፅእ፡ አርባዕቱ ዘላዕለ ይኾኑ
signed carry። በlift<0 ዘእንበለ ምልክት LE32 ብዜት ይትጸገን
በ`Product[4]-=mask`። ዝንቱ አኮ quotient፡ አኮ modular reduction፡
አኮ ሙሉ count controller። አልቦ ውላጠ ምንጨ ምርት።

## ሰማዕት

[Native ፍሬ](../tests/evidence/sm83_v32_fused_digit_20261211.json)።
65,536/65,536 ብዜታት ሰመሩ፡ ኵሉ B/C 0..255።
962/962 fused digits ሰመሩ፡ 450 ወሰናት ወ512 ዘseed ዘተወሰነ።
Python integer ይኩን oracle ዘርእሱ፤ ኵሉ512 table entries ተጸንዑ።
Native quarter-square 152 T እመ B>=C፡ 156 T እመ B<C፤
CALL24 T ዘእምአፍአ ኢተካተተ፡ RET16 T ተካተተ።
8 መለኪያት ዘbranch ወsum255/256 ይሠምሩ ምስለ opcode ቍጽር።
fused digit ዐቢይ5008 T ምስለ CALL በዘተፈተኑ፤ አኮ ወሰነ ኵሉ domain።
code250 B፡ table1024 B፡ state30 B፡ stack8 B በcanary ወ589
control-flow states። 100/224 T calibration ዳግመ ሰመረ።
RGBDS1.0.4፡ PyBoy2.9.0፡ DMG፡ wall120 s፡ CPU130 s፡ VM768 MiB።
ROM SHA256 `8b42f6b01adcd147bb601cd4a07b4f0c67806458a4dda28b3128bd6c4b5eeb3d`።

## ፍጹም መዝገበ paired schedule

[ፍሬ schedule](../tests/evidence/sm83_v32_fused_digit_schedule_20261211.json)፤
[መዝጋቢ](../tests/sm83_v32_fused_digit_schedule_qa.js)።
S0/L=[123]*46+[120]፡ N5778፡ fourTight7927/7949/7993/8009።
31533 prefix cells እስከd2900 ተገብሩ በHost exact integers።
Modular paired sweep ይጀምር d2899፡ አኮ d2900 ዳግመ።
100396 cells በነፍስ ወከፍ modulus፡ 401584 ኵሎሙ።
ሕዋስ ኢጎደለ ወኢተደግመ፤ ነፍስ ወከፍ ውጽአት ተነጻጸረ
ምስለ modular inverse oracle፤ ውጽአተ ሙሉ ተሣነየ ምስለ exact seed።
Ordered trace SHA256 ያስር d/j/stage፡ D፡ lift፡ ኵሉ coefficients፡
widths፡ operand/output SHA256። ምንጨ pair እምዝንቱ ቅርንጫፍ፡
exact unique replacements ለinstrumentation ባሕቲቶሙ።

| ልክዕ | ዐቢይ |
| --- | ---: |
| coefficient | 30,776,583፡ 25 bits |
| denominator | 667,471፡ 20 bits |
| paired denominator product | 103,858,085,565፡ 37 bits |
| abs(lift) | 29,706,635 |
| sum(coefficients)+abs(lift) | 60,497,736 |

81,385 coefficient terms ይሐልፉ16 bits ለነፍስ ወከፍ modulus፤
24,393 denominators ይሐልፉ16 bits፤ 7,751 paired products ይሐልፉ32 bits።
ስለዚ 16-bit coefficient ወ32-bit paired-metadata ኪዳን ኢይበቅዕ።
ዘይእዜ 25-bit coefficient/26-bit lift/27-bit carry ኪዳን ይበቅዕ
ለዝንቱ መዝገብ፤ አኮ ፍርደ ኵሉ S/L ወሰን።

## ፍርደ ጊዜ

ለquarter-square radix256 መንገድ፡ ብዜት በነፍስ ወከፍ input byte
ወcoefficient byte ይገበር። ቢኅልፍ coefficient=1 ወዜሮ coefficient
limbs፡ ገና 1,808,999,150 ብዜታት ያስፈልጉ።
ዜሮ input bytes ውስተ ስፋተ operand ኢይኅልፉ በዝንቱ መንገድ።

`T >= 1,808,999,150 * 152 = 274,967,870,800 > 8,426,880,000`።

ዝንቱ ወሰን ኢይቈጽር CALL፡ carry፡ quotient፡ lift፡ prefix፡ CRT፡
metadata፡ I/O፡ bank/lease፡ scrub ወrank/unrank። ስለዚ ዝንቱ
quarter-square candidate ኢይትወከፍ ለሙሉ count።
አኮ ፍርደ ኵሉ paired አልጎሪዝም፡ አኮ ሙሉ Native ልክዕ።
962 PASS አኮ ተወክፎ full-budget፤ ኮዱ ለQA ባሕቲቱ ይነብር።

## CI ወNEXT

CI48806965630 በ5bfd7b011f362bd578c744809ce80de52f57b8d3
ተፈጸመ 28/28 success። verify150059834426 ዳግመ ተነበበ፡
AC.1 10/10 ወ50/50፡ 6/6 መንገድ፡ rank1/middle/last ለN5778።
ቀዳማይ27 checkout logs ወ14 ZIP/CRC/manifest ሰማዕት ተዐቅቡ።
CI48811217004 በ195f13c7fd0b3d2e525d4d3eead5a23d88a623bb
ገና IN_PROGRESS በዝንቱ መዝገብ፤ smoke 387/387 ዘተሰመረ ኢተደግመ።

መርምር ዘተፈጸመ CI በSHA/job/log/artifact፤ ኢትድገም dispatch።
ኢትግበር ሙሉ quotient/controller ላዕለ quarter-square መንገድ።
NEXT፡ ውሱነ ምርመራ ዘdivision-free frontier normalization።
ምእትዋት S/L በዘተፈቅደ ወሰን፤ ውጽአት እኩል N ወfrontier።
አስቀድም ሒሳበ ውላጠ ምልክት፡ ወሰነ coefficients፡ ፍጹም
live-memory/operation trace፡ ንጽጽር ምስለ row recurrence ዘርእሱ።
ለN5778 ወ6 መንገዳት ዕቀብ98134 B scratch ወ8426880000 T።
ቅድመ Native ስብስብ አጽንዕ መንገዱ ኢይገብር ዝንቱ ብዜተ
ሙሉ ስፋት በኵሉ ratio። Stage1 ዘተርኅወ፡ G=ድልው።
አልቦ ስእለተ እግዚአ ተግባር፤ አልቦ main/merge/release/Stage2።
