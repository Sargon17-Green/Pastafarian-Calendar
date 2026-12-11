# V32፡ asymmetric Karatsuba cost gate

PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ

2026-12-11፡ CI48855173653 ተፈጸመ28/28 በሰማዕት።
ኪዳነ event-poset ወፍሬ ተፈጸሙ፤ ሐዲስ CHECKPOINT/NEXT
በ[V32_EVENT_POSET_20261211.md](V32_EVENT_POSET_20261211.md) ይነበብ።

## ኪዳን ወወሰን

ምንጭ `40d95784284f52d1da17893ef468d466b9282cac`።
ምእትዋት ዘunscaled frontier ኢተወለጡ፡ S>=0፡ m<=47፡
2<=L_j<=123፡ S+sum(L)<=5778፤ L_j=2/3 ለQA ባሕቲቱ።
ውጽአት ዘዝንቱ gate፡ exact product prototype፡ operand-width
histogram፡ recursion/allocation trace፡ ወT ወሰን ዘውሱን backend።
አኮ ሙሉ Karatsuba calendar ወአኮ Native ውላጤ።

ንኡስ operand ይጽናዕ በp=next_power_of_two(bytes)፤
ረጅም operand በp-byte blocks ይክፈል። ኵሉ block ይትመላእ
በዜሮ እስከp። ለእኩላን n-byte operands፡ n=2h፡
a=a0+a1*256^h፡ b=b0+b1*256^h።

`z0=a0*b0; z2=a1*b1; zD=abs(a1−a0)*abs(b1−b0)`

`middle=z0+z2−sign((a1−a0)*(b1−b0))*zD`

`product=z0+middle*256^h+z2*256^(2h)`።

Differences እስከh bytes ባሕቲቶሙ፤ sum-form ዘh+1-byte
recursive operands ኢተጠቀመ። Thresholds 1/2/4/8/16/32 bytes።
Root operand0/1 ይኅልፍ ከመ ቀዳሚ unscaled product።
በውስጠ recursion፡ ዜሮ limbs ወpadded zeros ኢይኅልፉ፤
ኵሉ leaf loops ውሱነ ስፋት ይዕቀቡ።

Leaf ይጠቀም `Q(x+y)−Q(abs(x−y))`፡ Q(k)=floor(k*k/4)።
24-bit accumulators 2n ይትዐቀቡ፤ n<=32 ድምረ coefficients
ምስለ carry እም2^24 ይንእስ። ድኅረዚ radix256 normalization።
Wide products በprototype ኢይገበሩ በBigInt multiplication፤
BigInt multiplication ለoracle ወroot0/1 ባሕቲቱ።

## ወሰነ ዝክር

Borrowed inputs ኢይትገለበጡ ውስተ equal-width recursion።
32 B frame፡2n B output ይቀድሙ። z0/z2 ነፍስ ወከፍ n B፡
differences h+h B፡ zD n B፡ middle n+1 B።
Leaf scratch6n B ለ24-bit accumulators።

`S(n,t)=8n+32` እመ n<=t።

`S(n,t)=2n+32+max(3n+S(n/2,t),5n+1)` እመ n>t።

Asymmetric wrapper፡16 B control፡ a_bytes+b_bytes B output፡
2p B padding፡ S(p,t) B recursion።
Allocation/free trace ያጸንዕ ነፍስ ወከፍ lifetime፡ peak ወዜሮ
remaining allocations። ዝንቱ ልክዕ ዘተወሰነ copy-out schedule፡
አኮ Host heap ወአኮ ልክዐ Native allocator።
Caller frontier፡ prefix/rank፡ bank/lease/scrub አልቦ በS።

## ፍትነት ወዋጋ

[ኮድ](../tests/sm83_v32_karatsuba_gate_qa.js)፤
[ፍሬ](../tests/evidence/sm83_v32_karatsuba_gate_20261211.json)፤
[መዝገበ ግብር](../tests/evidence/sm83_v32_karatsuba_gate_host_20261211.log)፤
[መዝገበ widths](../tests/evidence/sm83_v32_karatsuba_widths_20261211.csv.gz)።

168 edge/identity products ወ126 products እምoperands ዘመዝገበ frontier
ሰመሩ። ኵሉ6 thresholds ተፈተኑ፤ leaf-call/node/depth/allocation
counts ተሣነዩ ምስለ የራሳቸው recursive/closed cost formulas።
294 products በKaratsuba ተገብሩ በትክክል።

9 counts ወ6 actual+6 synthetic words ተመርመሩ በpinned
unscaled BigInt reference፤ አኮ ሙሉ Karatsuba replacement።
ክልኤቱ product call sites ባሕቲቶሙ በunique replacement
ተመዝገቡ፤ ውጽአት ኢተወለጠ። Source SHA256
`9c13ac6ae87ca23230f5ab870a2cc9f3c73f7587072d3de5c7bd78544648a3a5`።
Row oracle blob `25ba632e849c71428dcb068b6176a0289bab2e7b`።
21 profiles ያስሩ ordered operands/products/widths በSHA256።
151071 exact width bins፡3866402 B CSV፡430765 B gzip።
Plain SHA256 `d924c7f7a3bd46a51b97776b64ef3dafa6b3ae91a668c8f5f99d2608ebd435a6`።
Gzip SHA256 `360d20581950ab6fb2fa5fc77809f6d2530214638974abb4f7a308523973091a`።
Canonical comparison በplain CSV ይኹን፤ gzip bytes ለነፍስ
ወከፍ archive በራሱ SHA256/CRC ይትጸናዕ።
[ምርመራ ዘPython](../tests/sm83_v32_karatsuba_histogram_audit.py)
ዳግመ ቈጸረ151071 bins፡21 profiles፡126 threshold totals፤
ኵሉ ተሣነዩ በexact integers።
[ሰማዕት](../tests/evidence/sm83_v32_karatsuba_histogram_audit_20261211.json)።

75.484 s በHost፡ heap640 MiB፡ wall480 s/outer490 s።
Base40d9578 ወworking tree ዘተወለጠ፤ 5 source SHA256 ተዐቀቡ።
አኮ ሩጫ ዘድኅረ commit SHA።

ለp-byte block ወthreshold t<=p፡
`leaf_calls=3^log2(p/t)*t^2`። ረጅም operand ይወስክ
ceil(b_bytes/p) blocks። ቍጽር ይትሠራዕ እምኵሉ exact widths፡
አኮ ቍጽር ዘsample ወይ አማካይ ልክዕ።

| count suite | threshold1 byte leaves | leaf152 T ወሰን | workspace B |
| --- | ---: | ---: | ---: |
| L282 | 506010 | 76913520 | 283 |
| S2000/L5690 | 1986067122 | 301882202544 | 4686 |
| L5778 | 2703243345 | 410892988440 | 5448 |
| actual1 | 1142487002 | 173658024304 | 4237 |
| actual2 | 863279398 | 131218468496 | 4088 |
| actual3 | 2417888020 | 367518979040 | 5285 |
| actual4 | 638498998 | 97051847696 | 3702 |
| actual5 | 637889042 | 96959134384 | 3535 |
| actual6 | 859123116 | 130586713632 | 3885 |

ለL5778፡ thresholds1/2/4/8/16/32 ይጠይቁ
2703243345/3604298294/4805652530/6407143650/8540572130/11374127586
byte leaves። 1-byte threshold ንኡስ leaf count ውእቱ በዝንቱ
ስብስብ። የእውነት ሙሉ T ይወስክ control/add/carry/copy።

ቀዳሚ Native `V32QSMul8` 152 T እመ x>=y፡156 T እመ x<y።
ዘእምአፍአ CALL24 T ኢተካተተ፤ RET16 T ተካተተ።
65536 ዘተጸንዐ ብዜት ኢተደግመ።
ROM SHA256 `8b42f6b01adcd147bb601cd4a07b4f0c67806458a4dda28b3128bd6c4b5eeb3d`።
ዝንቱ152 T ወሰን ለreuse ዘውእቱ routine ባሕቲቱ።

`2703243345*152=410892988440 T>8426880000 T`።
በውሑድ አሐዱ4 T instruction ለነፍስ ወከፍ fixed leaf
ቢከውን፡ `2703243345*4=10812973380 T>8426880000 T`።
ዝንቱ አኮ ፍርደ zero-aware/unpadded/Toom/transform ወኵሉ
fast multiplication፤ ውሱኑ padded fixed-leaf schedule ባሕቲቱ።

Standalone workspace5448 B ይንእስ98134 B፤ ግን unscaled
alias frontier102607 B በርእሱ ይሐልፍ ወሰኑ።
አልቦ ሙሉ memory fit ወአልቦ Native Karatsuba PASS።

## CI ወNEXT

CI48834534072 ተፈጸመ28/28፤ ቀዳሚ27 logs/18 artifacts
ኢተደግሙ፤ verify150157582050 በexact SHA d17cfdb ተጸንዐ።
[ሰማዕት](../tests/evidence/sm83_v32_newton_ci_20261211.json)።
CI48838175358 ተፈጸመ28/28፡ 28 checkout logs ወ19 ZIP SHA256/CRC
ተጸንዑ። Temporal artifact16554180143፡95571 B፡
SHA256 `ef62e7f5328fe350ee5f8ff797e33b615f360e49247a524208d645ccaa9a4ba0`።
Manifest7/7፡ SOURCE_SHA40d9578፡ deterministic RESULT ወ4 source
files ምስለ መካን ተሣነዩ።
[ሰማዕት](../tests/evidence/sm83_v32_temporal_ci_20261211.json)።

NEXT፡ መርምር ሐዲስ CI በSHA/run/job/log/RESULT/histogram/artifact።
ዝንቱ fixed-leaf backend ለfull Native count ኢይገበር።
ቀጽል ውሱን ኪዳነ count በevent-poset decomposition፤
ክልኤቱ አናቅጸ first/last ይትዐቀቡ።
Events (j,r)፡ r=0..L_j−1፤ ነፍስ ወከፍ label ይኹን chain፡
first_j<first_(j+1) ወlast_j<last_(j+1)።
የሕጋዊ words ወlinear extensions ሕብረት በአሐድ ለአሐድ
ይትጸናዕ ቅድመ ሐዲስ recurrence።
መርምር width2 cover-graph decomposition በcertificate፡
boundary-order/count state፡ exact integer convolution ወmemory/T ልክዕ።
ምእትዋት ዘቀዳሚ ይትዐቀቡ፤ ውጽአት exact N።
Oracle ዘexhaustive small words ወindependent row recurrence።
አኮ ሰማዕተ speedup እስከ ይፈጸም ግብረ ምርመራ።
አልቦ ውላጠ ወሰነ98134 B/8426880000 T/120000 frames።
Stage1 ዘተርኅወ፡ G=ድልው፤ አልቦ ስእለተ እግዚአ ተግባር።
አልቦ Stage2/main/merge/release።
