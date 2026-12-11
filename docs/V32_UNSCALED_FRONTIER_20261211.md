# V32፡ frontier ዘእንበለ ዐቢይ division

PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ

## ኪዳነ ውላጤ

ምእትዋት፡ 0<=S፡ 0<=m<=47፡ 2<=L_j<=123፡ S+sum(L)<=5778።
ዘምርት ወሰን L_j>=4 ኢተወለጠ፤ L_j=2/3 ለQA ባሕቲቱ።
v_j=L_j−1፡ y_0=S፡ y_(j+1)=y_j+v_j፡ x_j=y_j−d።
F_m(x)=1፤

`F_j(x)=F_j(x−1)+C(x+v_j−1,v_j−1)*F_(j+1)(x+v_j)`።

F_j(−1)=0 በመግቢያ ዘንዑስ x። ሐዲስ frontier ይዕቀብ
`U_j(d)=F_j(y_j−d)`፡ ዘእንበለ multinomial scale ዘቀዳሚ B።
እምላዕለ j እስከታሕተ j፡ ሕዋስ ይገብር
`U_j += C(x_j+v_j−1,v_j−1)*U_(j+1)`። ዘመጨረሻ right=1።
ውጽአት፡ exact N=U_0፡ ኵሉ frontier፡ ወቃለ unrank ዘተወሰነ።

ለinverse፡ እምታሕተ j እስከላዕለ j፡
`U_j -= C(x_j+v_j−1,v_j−1)*U_(j+1)`።
Right ገና ዘቀዳሚ d ይኹን። ሶበ ይጀምር ስም ሐዲስ፡
u ይወስክ፡ ቀዳሚ slot ይትነሣእ፤ ካልኦቱ ኢይትቀየሩ።
ስለዚ ዐቢይ division ዘfrontier ወrebase አልቦ።
ዐቢይ exact division ዘprefix P/rank ግን ይነብር።
አኮ ሙሉ division-free calendar።

Coefficients በprime valuations ይትሠርዑ፡
`e_p=ν_p(n!)−ν_p(k!)−ν_p((n−k)!)`፡ `C(n,k)=product(p^e_p)`።
ν_p በsmall integer floor division እስከ5778 ይትቈጸር፤ ዐቢይ
coefficient በብዜት ባሕቲቱ ይሠራዕ። አልቦ coefficient cache።
ዝንቱ አኮ ምክረ ወሰነ ጊዜ፤ ኵሉ ዋጋ በመዝገብ ተቈጽረ።

## ሰማዕተ Host

[ኮደ QA](../tests/sm83_v32_unscaled_frontier_qa.js)፤
[ፍሬ](../tests/evidence/sm83_v32_unscaled_frontier_20261211.json)፤
[ምእትዋተ CI](../tests/evidence/sm83_v32_unscaled_inputs_20261211.json)።
160 ንኡሳን counts፡ 567 ሕጋውያን words በሙሉ፡
3321 binomial coefficients፡ 6 actual words ወ6 synthetic words ሰመሩ።
ሰማዕተ row oracle blob `25ba632e849c71428dcb068b6176a0289bab2e7b`።
Actual counts/ranks ወword SHA256 እምcompleted CI48811217004፡
job150074783226 በ195f13c7fd0b3d2e525d4d3eead5a23d88a623bb።
rank1/middle/last ለL282 ወL5778 ተሣነዩ፤ S2000/L5690 count ሰመረ።
ነፍስ ወከፍ diagonal ተመልሰ ምስለ prior frontier በትክክል።
Ordered trace SHA256 ያስር d/j፡ coefficient/right/output widths ወoutput SHA256።
ዘHost QA ግልባጠ frontier አኮ target allocation።
55.083 s ዘመካናዊ ሩጫ፤ አኮ ልክዐ SM83 T።
ሩጫው በbase c0c682a08a45de44e000e32a61d260b5fb73408f ወworking tree
ዘተወለጠ ተገብረ፤ 3 source SHA256 ያስሩ ትክክለኛ ምንጫት።

| ምእትዋት | raw frontier B | alias ድኅረ B | schoolbook byte-pairs |
| --- | ---: | ---: | ---: |
| L282 | 3,691 | 3,558 | 670,979 |
| S2000/L5690 | 46,312 | 46,312 | 9,107,553,405 |
| L5778 | 106,543 | 102,607 | 12,184,266,218 |
| actual1 | 70,278 | 67,469 | 4,604,385,706 |
| actual2 | 51,188 | 48,615 | 3,628,125,972 |
| actual3 | 100,022 | 96,252 | 10,750,425,963 |
| actual4 | 50,296 | 48,006 | 2,542,405,428 |
| actual5 | 57,205 | 54,936 | 2,435,425,259 |
| actual6 | 66,921 | 64,374 | 3,391,986,856 |

Alias ይፈቀድ በx_active=0፡ U_active=U_(active+1)፤
ድኅረ ውላጠ እኩልነት ይፈልግ copy-on-write።
ካልእ compression ኢተጠቀመ። ልክዓት ይቈጽሩ trimmed LE byte
payload ባሕቲቱ፡ አኮ Host heap ወአኮ ሙሉ SM83 live memory።

ለL5778፡ ቀዳሚ scaled frontier185366 B፤ ሐዲስ raw106543 B።
ድኅረ alias 102607 B ገና ይበልጥ98134 B በ4473 B።
Descriptors፡ coefficient/work buffers፡ rank ወcaller state ኢተካተቱ።
ስለዚ ዝንቱ flat exact representation ኢይትወከፍ በወሰነ SRAM።
አኮ ፍርደ ካልእ encoding፡ checkpoint/replay ወblock state።

## ወሰነ ጊዜ ወማዕዘን

L5778 ይገብር131929 cells፡ coefficient እስከ105 B።
12,184,266,218 byte-pair partial products ለflat radix256 schoolbook።
አሐዱ 4 T instruction ባሕቲቱ ቢትከል ለነፍስ ወከፍ pair፡
`T>=48,737,064,872>8,426,880,000`።
ዝንቱ ንኡስ ወሰን ለዝንቱ schoolbook schedule ባሕቲቱ፡
አኮ Native ልክዕ፡ አኮ ወሰነ ኵሉ fast multiplication አልጎሪዝም።
206,872,281 small divisions፡ 10,491,813 coefficient multiplies፡
603,680,038 coefficient byte-pairs፡ 184,504,744 add bytes፡
I/O፡ addressing፡ bank/lease፡ scrub ወunrank ኢተካተቱ በወሰኑ።
ኵሉ6 actual paths ሂ ይሐልፉ ወሰኑ በዝንቱ schoolbook ሕግ።

Unit-coefficient addition በdiagonal scalar normalization ባሕቲቱ
ኢይገበር ለv>1። እመ T_j(x)=a_j(x)F_j(x) ወክልኤቱ
የrecurrence coefficients ይኹኑ1፡ ቀዳማይ ግንኙነት ያዝዝ
a_j(x)=a_j(x−1)። ካልአይ ግንኙነት ያዝዝ
a_(j+1)(x+v)=a_j(x)*C(x+v−1,v−1)።
በሁለቱ ፍኖተ ማዕዘን እኩልነት ያስፈልግ
`C(x+v−1,v−1)/C(x+v−2,v−1)=(x+v−1)/x=1`።
ዝንቱ ይሰምር እመ v=1 ባሕቲቱ። 697413 ሕጋውያን x/v ጥንዶች፡
691636 nonunit ተጸንዑ። ማዕዘኑ ይመለከት ክልኤቱ ሕያዋን
neighbor states፤ አኮ ፍርደ terminal constant፡ block transform ወ
ካልእ ኪዳን ዘnonunit coefficients።

## CI ወNEXT

CI48811217004 ተፈጸመ28/28 success፤ 28 checkout logs ተነበቡ፡
SHA ተጸንዐ እም`git log -1 --format=%H`፤ 15/15 ZIP/CRC ተመርመሩ።
count-cell387 ዘተወከፈ ኢተደግመ።
CI48815300336 smoke150089260904 ሰመረ65536/962፤ artifact16538381962፡
74205 B፡ SHA256 `959668eb2a94d08388c6da18c3e53fb0d4385283e552b6e4bdebef03b42968bf`።
CRC፡ 16/16 manifest፡ ኵሉ records/batches/units ወ4 schedule traces
ተሣነዩ ምስለ መካን። ድኅረዚ verify150089260748 ሂ ተፈጸመ፤
CI48815300336 28/28 completed/success፡ 28 checkout logs ወ16 ZIP/CRC
ተጸንዑ። [ሰማዕት](../tests/evidence/sm83_v32_fused_digit_ci_20261211.json)።

NEXT፡ መርምር ሐዲስ CI በSHA/job/log/artifact፡ ኢትድገም dispatch።
2026-12-11፡ CI48824856578 ተፈጸመ28/28፡ 17 artifacts SHA256/CRC
ተጸንዑ፤ unscaled deterministic fields ተሣነዩ ምስለ መካን።
Non-diagonal Newton/Pascal block ምርመራ ተፈጸመ፤
[ሐዲስ ኪዳን፡ ፍሬ ወNEXT](V32_NEWTON_BLOCK_20261211.md)።
6 static encodings ኢሐለዉ ወሰነ ዝክር፤ ቀጽል temporal
binomial block kernel ውሱን ምርመራ በexact degree ኪዳን።
ምእትዋት ዘኪዳን ይትዐቀቡ፤ ውጽአት exact N ወinverse frontier
ይኹኑ እኩላን ምስለ ዝንቱ ዘተጸንዐ U። ቅድመ Native አስቀድም
integer change-of-basis ኪዳን፡ ኪሳራ/እድገተ coefficients፡
ሙሉ live-byte ወoperation trace፡ row oracle ወ6 pinned actual words።
አናቅጽ፡ 98134 B scratch ወ8426880000 T/120000 frames።
ኢትግበር ሙሉ Native በዝንቱ flat schoolbook candidate።
Stage1 ዘተርኅወ፡ G=ድልው፤ አልቦ ስእለተ እግዚአ ተግባር።
አልቦ main/merge/release/Stage2።
