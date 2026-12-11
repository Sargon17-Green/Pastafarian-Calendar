# V32፡ exact temporal kernel ወlazy checkpoint

PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ

## ኪዳን

ምእትዋት ኢተወለጡ፡ 0<=S፡ m<=47፡ 2<=L_j<=123፡
S+sum(L)<=5778። ምርት L_j>=4፤ L_j=2/3 ለQA ባሕቲቱ።
ምንጭ `d17cfdb53547e126440d059d82865a878cb2b8c2`።
ውጽአት exact N፡ frontier ወቃለ unrank ይትዐቀቡ።
ኮድ ዘSM83 ኢተወለጠ፤ Host ምርመራ ባሕቲቱ።

የጊዜ window ተኀርየ ምክንያቱ አሐዱ inverse step
bidiagonal ውእቱ። የh እርምጃት ውላጤ ይትወሰን
በbandwidth h፡ ዘእንበለ dense polynomial ዘdegree5731።
አኮ የdegree truncation፤ ኵሉ ዘwindow ግብር ይትካተት።

## ሕገ kernel

v_j=L_j−1፡ y_0=S፡ y_(j+1)=y_j+v_j፡ x_j=y_j−d።
c_j(d)=C(x_j+v_j−1,v_j−1)። ወስክ terminal coordinate U_m=1።
አሐዱ inverse ይገብር `U(d+1)=B_d U(d)`፡
`B_d=I−diag(c_j(d))*shift`።

`K(d,h)=B_(d+h−1) ... B_d`

K ይኹን unit upper triangular፡ bandwidth<=h።
ጸሐፍ `K_(j,j+k)=(-1)^k H_(j,k)`፡ H_(j,0)=1።
በt=0፡ ካልኦቱ H=0። ለt→t+1፡

`H_(j,k) += c_j(d+t)*H_old_(j+1,k−1)`።

Ascending j ይዕቀብ ቀዳሚ right row እስከ ይትጠቀም።
H አልቦቱ ዐቢይ division። እመ W=max c ውስተ window፡
`0<=H_(j,k)<=C(h,k)*W^k`። ምክንያቱ H ድምረ
እስከC(h,k) ፍሬያተ k ውእቱ።

H_(j,1) በhockey-stick ይትጸናዕ፦
`C(y_j−d+v_j,v_j)−C(y_j−d−h+v_j,v_j)`።
ዝንቱ ምርመራ በordinary multiplicative binomial oracle፡
generation ግን በቀዳሚ prime valuations ይገበር።

Inverse፡ ascending j ያብዝኅ K*U።
Forward፡ descending j ይፈትሕ K*U_new=U_old።
ክልኤቱ በsigned integer sums ይገበሩ፤ ዐቢይ division አልቦ።
Count windows በactivation boundary ይክፈሉ፤ ኢይሐልፉ
መግቢያ ዘሐዲስ active slot።

## Lazy unrank

አቅም checkpoint U(d0) ወoffset። ቅድመ ነፍስ ወከፍ
continuation አስፋፍሕ K እስከoffset+1፤ ቀዳሚ active row
ባሕቲቱ ይሁብ F ለrank decision። ሶበ offset=B፡ ተግብር
K ላዕለ ኵሉ active frontier ወአሐድስ checkpoint።
ሶበ new label ይጀምር፡ ቀዳሚ prefix slot/row ይትነሣእ።
Upper triangularity ያጸንዕ ከመ ዝንቱ ኢይውልጥ ካልኦተ suffix rows።
Speculative K ይትጠቀም ዳግመ እመ label ተጀመረ
ዘእንበለ continuation፤ አልቦ ዳግማይ ጊዜ ዘተገብረ step።
Prefix P/rank exact division ይነብር።

## ሰማዕተ Host

[ኮድ](../tests/sm83_v32_temporal_kernel_qa.js)፤
[ፍሬ](../tests/evidence/sm83_v32_temporal_kernel_20261211.json)፤
[መዝገበ ሩጫ](../tests/evidence/sm83_v32_temporal_kernel_host_20261211.log)።
480 small counts በB=2/4/8፡ 567 exhaustive words፡
81 basis transfers፡ 27 large windows ወ12 ሙሉ words ሰመሩ።
ዘሙሉ9 count suites ወ6 actual+6 synthetic unrank ይጠቀሙ B2።
B4/B8 በንኡሳን ምእትዋት ወlarge windows ባሕቲቶሙ ተፈተኑ፤
አኮ ሙሉ large-word ተወክፎ ዘB4/B8።

Oracle ዘrow recurrence blob `25ba632e849c71428dcb068b6176a0289bab2e7b`።
Actual word hashes ወranks ዘcompleted CI48811217004 ተዐቀቡ።
ነፍስ ወከፍ count block ምስለ scalar steps ተነጻጸረ፡
inverse አስተመለሰ ቀዳሚ frontier። ነፍስ ወከፍ lazy query
ወcheckpoint ምስለ direct U ተሣነየ።

81.100 s ዘHost፡ heap640 MiB፡ wall480 s/outer490 s።
ሩጫ በbase d17cfdb ወworking tree ዘተወለጠ፤
4 source SHA256 ያስሩ ትክክለኛ ምንጫት።
አኮ Native ልክዕ ወአኮ ሩጫ ዘድኅረ commit SHA።

| ምእትዋት | count blocks | state B | alias state B | kernel B | module B | apply byte-pairs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| L282 | 139 | 3691 | 3558 | 420 | 5727 | 883506 |
| S2000/L5690 | 2770 | 46312 | 46312 | 8460 | 64304 | 13092760215 |
| L5778 | 2807 | 106543 | 102607 | 11694 | 127471 | 17762610088 |
| actual1 | 2057 | 70278 | 67469 | 8338 | 85539 | 6696300710 |
| actual2 | 1994 | 51188 | 48615 | 7611 | 64947 | 5222885633 |
| actual3 | 2711 | 100022 | 96252 | 11199 | 120095 | 15647100899 |
| actual4 | 1760 | 50296 | 48006 | 6791 | 62770 | 3675818697 |
| actual5 | 1736 | 57205 | 54936 | 6777 | 69771 | 3523525312 |
| actual6 | 1888 | 66921 | 64374 | 7550 | 80838 | 4918577415 |

Metadata=`12m+66+8*sum_j min(B,m−j)` B። State/kernel trimmed
magnitude bytes፡ coefficient/product/old/new accumulator በcopy-out
ledger ይቈጸሩ። ለB2/m47 metadata1374 B።
Alias state ለንጽጽር ባሕቲቱ፤ module ይቈጽር raw state።
Kernel weights ዘQA፡ scalar oracle copies፡ SHA traces ወHost heap
ኢኮኑ target allocation። Coefficient generation አልቦቱ cache።
ሙሉ frontier/kernel module ሕያው ጊዜ ይመዘን፤ prefix/rank/word፡
Native bank allocator ወlease/scrub ኢተካተቱ።
ስለዚ module fit ባሕቲቱ ኢያጸንዕ full-calendar fit።

L5778 application ባሕቲቱ ይጠይቅ
`17762610088*4=71050440352 T>8426880000 T`።
ቀዳሚ unscaled ይጠይቅ12184266218 byte-pairs፤ B2 ወሰከ።
387189347 kernel-generation byte-pairs፡ የbinomial generation፡
add/read/copy/bank/lease/scrub ገና አልቦ በዝንቱ ንኡስ T ወሰን።
4 T ለbyte-pair ዘschoolbook ባሕቲቱ፡ አኮ Native benchmark፡
አኮ ወሰነ fast multiplication በኵሉ።

L5778 window B8 ያስፈልግ129377 B kernel ባሕቲቱ፡
max coefficient6603 bits። ዝንቱ ይከልእ materialized B8 kernel
በዝንቱ window፤ አኮ ፍርደ streamed/factored implementation።
Lazy B2 በ6 actual paths የapply byte-pairs ወሰከ እምቀዳሚ
unscaled inverse፤ last-rank synthetic ባሕቲቱ ተሣነየ ወአልቦ checkpoint።
አልቦ ሰማዕተ ዘዋጋ ንክስ።

## CI ወNEXT

CI48834534072 smoke150157582567 ተፈጸመ success።
Newton artifact16550457931፡131689 B፡
SHA256 `98dc5f80eed64e7cb81e71d5e605351e4f4eb8683de6be35b091d6026d0c22ab`።
Manifest11/11፡ SOURCE_SHA d17cfdb፡ RESULT/DEGREE deterministic
fields ወ6 source files ምስለ መካን ተሣነዩ።
27 completed jobs/logs ወ18 artifact SHA256/CRC ተጸንዑ፤
verify150157582050 ገና in_progress በጊዜ ዝንቱ ምርመራ።
አኮ full-CI PASS። [ሰማዕት](../tests/evidence/sm83_v32_newton_ci_20261211.json)።

NEXT፡ መርምር ቀዳሚ verify ወሐዲስ CI በSHA/run/job/log/artifact።
2026-12-11፡ ክልኤቱ CI48834534072/48838175358 ተፈጸሙ28/28።
Karatsuba cost gate ተፈጸመ፤ 294 exact products ሰመሩ፡
6 thresholds በ21 profiles ተቈጽሩ፤ fixed-leaf T ወሰን ኢሰመረ።
[ሐዲስ ኪዳን፡ ፍሬ ወNEXT](V32_KARATSUBA_GATE_20261211.md)።
ቀዳሚ ኪዳን ይትዐቀብ፦ asymmetric Karatsuba cost gate ላዕለ ዘተጸንዐ
unscaled frontier፤ temporal materialization ዋጋ ኢነከሰ።
ምእትዋት፡ exact operand widths/values ዘ9 count suites ወ6 actual words።
ውጽአት፡ exact products፡ ordered width histogram፡ recursion/scratch
trace፡ ወዋጋ ዘleaf በቀዳሚ Native ሰማዕት።
ኅረይ ውሱን thresholds፤ ተጠቀም BigInt oracle ወrow oracle።
ኢትገልብጥ ኮደ ካልእ ቅርንጫፍ። አልቦ ሙሉ Native controller
ቅድመ ዋጋ/ዝክር አናቅጽ፤ ንኡስ T ወሰን ባሕቲቱ አኮ PASS።
ወሰናት98134 B፡8426880000 T፡120000 frames ኢይትወለጡ።
Stage1 ዘተርኅወ፡ G=ድልው፤ አልቦ ስእለተ እግዚአ ተግባር።
አልቦ Stage2/main/merge/release።
