# V32፡ integer Newton block ወወሰነ degree

PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ

## ኪዳን ወምክንያት

ምእትዋት ዘV32 ኢተወለጡ፡ 0<=S፡ m<=47፡ 2<=L_j<=123፡
S+sum(L)<=5778። L_j=2/3 ለQA ባሕቲቱ፤ ምርት L_j>=4።
ምንጭ ዘተጸንዐ `53ee8ab7644d53c0c01312a17bbc868716ac407b`።
ውጽአት exact N፡ ኵሉ frontier ወቃለ unrank ይትዐቀቡ።

እምቀዳሚ scalar gauge ምርመራ ድኅረ፡ ተኀርየ integer
Newton/Pascal block፤ መለወጫው triangular/unimodular ውእቱ፡
ዐቢይ division ኢይፈልግ፡ ወinverse ሀሎቱ። ይመርምር
እመ መለወጫ ዘneighbor states ያነክስ payload።
በርእሱ ኢያጠፍእ ብዜተ coefficient×right ዘቀዳሚ recurrence።

ለነፍስ ወከፍ block ዘb=2,4,8፡ አድርግ አንድ ስርዓት
forward ወካልእ reverse። ሶበ z_i ይኹኑ U_j ዘblock በዝንቱ
ስርዓት፡ አቅም `V_k=Δ^k z_0`። ዝንቱ አኮ diagonal scale።

`V_k=sum_(i=0)^k (-1)^(k-i) C(k,i) z_i`

`z_t=sum_(k=0)^t C(t,k) V_k`

ስለ Pascal inversion ክልኤቱ ይመለሱ በinteger ባሕቲቱ።
ዘመጨረሻ ንኡስ block ይጠቀም ትክክለኛ n<=b።
ለውላጠ `z_t+=δ`፡ `V_k+=(-1)^(k-t) C(k,t) δ` ለk>=t።
ለinverse `δ=-C(x+v-1,v-1)*right`። ለnew label፡ ቀዳሚ U_u
ይከውን0 በዝንቱ ሕግ፤ አልቦ ዐቢይ rebase division።
Prefix P/rank division ይነብር።

ለእድገተ coefficients፡ `abs(V_k)<=2^k*max_i(abs(z_i))`።
ስለዚ በblock ይወስክ እስከb-1 bits በልዕለ ትልቅ ዘblock፤
ዝንቱ አኮ ወሰነ ድምር payload። ኵሉ diagonal በ6 ዓይነታት
ተመለሰ ወዝንቱ ወሰን ተፈተነ።

## ፍትነት ወልክዕ

[ኮድ](../tests/sm83_v32_newton_block_qa.js)፤
[ፍሬ](../tests/evidence/sm83_v32_newton_block_20261211.json)።
6 ዓይነታት ዘrepresentation ተፈተኑ በኵሉ forward diagonal።
ሙሉ ውላጠ forward/inverse/unrank ይጠቀም B2_REVERSE፤
ካልኦቱ5 ዓይነታት ሙሉ unrank schedule ኢተገብሩ።
B2_REVERSE ተኀርየ ለdirect schedule በቅድመ ሩጫ፡
በንኡስ block ወcoefficients±1፤ አኮ ማረጋገጫ ዘሁሉ ይበልጥ።

216 basis vectors፡ 1080 signed lift updates፡ 160 counts፡
567 exhaustive words፡ 6 actual+6 synthetic words ሰመሩ።
237.412 s በHost፡ heap640 MiB፡ wall480 s/outer490 s።
ሩጫው በbase53ee8ab ወworking tree ዘተወለጠ ተገብረ፤
5 source SHA256 ያስሩ ትክክለኛ ምንጫት። አኮ ሩጫ
ዘድኅረ commit SHA፤ ሐዲስ CI ይፈልግ የራሱ ሰማዕት።
[መዝገበ ሩጫ](../tests/evidence/sm83_v32_newton_block_host_20261211.log)።

Oracle ዘrow recurrence blob `25ba632e849c71428dcb068b6176a0289bab2e7b`።
ኵሉ forward cell ወinverse cell ተነጻጸረ ምስለ U፤
whole-word SHA256 ይትነጻጸር ምስለ 6 pinned actual ወ6 synthetic።
ዘQA U copy፡ ካልኦቱ profiles፡ trace hashes ወHost heap ኢኮኑ
target allocations።

Payload በtrimmed magnitude bytes ይቈጸር፤ sign ውስተ descriptor።
Direct frontier module ልክዕ ይጠቀም copy-out ሕግ፡
8 B descriptor/slot፡ 2 B L/slot፡ 2 B y/boundary፡ 64 B control።
ድምር metadata=`12m+66` B። ቀዳሚ value፡ coefficient፡ right፡
δ፡ lift term ወሐዲስ sum በጊዜ ይቈጸሩ፤ አልቦ alias ወbuffer reuse።
ግብረ coefficient ይጠቀም ዘቀዳሚ prime valuations፤
2*coefficient bytes+2 B ይወሰን ለዘሐዲስ ብዜት።
በዝንቱ ሕግ argument copies ሂ ይቈጸሩ፤ ልክዕ ዘመካነ
Native allocator አኮ። ሙሉ module scratch ይቈጸር፤ bank/lease
ወሙሉ calendar integration ገና አልቦ።

Caller trace ይወስክ N/P/rank፡ prefix temporaries፡ 2m B rem፡
sum(L) B word። ዝንቱ ለምርመራ ባሕቲቱ፤ አኮ ሙሉ Native
memory-fit ሰማዕት። ወሰነ payload ባሕቲቱ በቂ ውእቱ ለእምቢ
ዘዝንቱ candidate፤ አልቦ ጥቅም ዘያልተቈጸረ scratch ለተወክፎ።

ለL5778፡ B2_FORWARD104490 B፡ B2_REVERSE106534 B፡
B4_FORWARD108210 B፡ B4_REVERSE106543 B፡
B8_FORWARD115496 B፡ B8_REVERSE106543 B።
ንኡስ እምኵሎሙ104490 B>98134 B በ6356 B።
ቀዳሚ structural alias ዘU 102607 B ሂ ይንእስ እምዝንቱ።
እሉ6 ልክዓት ዘተፈጸመ diagonal እሙንቱ። በውስጠ cell
B2_REVERSE state እስከ106543 B ይበልጥ፡ module copy-out
ልክዕ126851 B። actual3 B2_FORWARD 98110 B ባሕቲቱ ቢኾን፡
630 B metadata ሶበ ይጨመር 98740 B>98134፤ payload fit አኮ
ሙሉ memory fit።
እምዚ 6 static contiguous Newton encodings ኢይትወከፉ።
አኮ ፍርደ ኵሉ integer basis፡ arbitrary permutation፡
temporal block፡ checkpoint/replay ወfactored representation።

Direct B2_REVERSE ይዕቀብ 12,184,266,218 frontier byte-pairs።
ዝንቱ ይሣነይ ምስለ ቀዳሚ በኵሉ9 suites፤ ተጨማሪ
lift/read/add ግብር ሀሎ። የschoolbook 4 T ንኡስ ወሰን
48,737,064,872 T>8,426,880,000 T ይነብር።
አኮ Native ልክዕ ወአኮ ወሰነ fast multiplication በኵሉ።

## ምርመራ ዘጊዜ polynomial

[ኮድ](../tests/sm83_v32_temporal_degree_qa.js)፤
[ፍሬ](../tests/evidence/sm83_v32_temporal_degree_20261211.json)።
`D_j=sum_(k=j)^(m-1) v_k` ይኹን። F_m=1 ወD_m=0።
እመ leading coefficient ዘF_(j+1) ይኹን a_(j+1)፡
የF_j ወሰነ degree በትክክል D_j፡
`a_j=a_(j+1)/((v_j-1)!*D_j)`።
ምክንያቱ፡ right product degree D_j-1፡ discrete sum ይወስክ1።
ኵሉ leading coefficients አዎንታዊ እሙንቱ፤ አልቦ cancellation።

Top Newton coefficient በinteger ይከውን
`D_j! / product_(k=j)^(m-1) ((v_k-1)!*D_k)`።
40 ንኡሳን tuples ወ200 evaluations ተመርመሩ፤
Δ^(D+1)=0 ወΔ^D=top>0 ተጸንዑ። ለL5778 D_0=5731፡
top31419 bits፤ dense full-polynomial vector 5732 coefficients ይፈልግ።
ዝንቱ አኮ ምክንያተ ግዴታ ዘdense storage፡ አኮ ወሰነ
ዘኵሉ finite-window representation። Polynomial extension ኢያስፋፋ
ሕጋዊ ወሰነ ምእትዋት።

## CI ወNEXT

CI48824856578 ተፈጸመ28/28፡ 28 checkout logs በSHA ተጸንዑ፡
17 artifacts SHA256/CRC ተመርመሩ። Unscaled artifact16543339773፡
82143 B፡ SHA256 `2034aafdf6918fa2acd5424d1ed30ae478207ddff2f33b74e7755bca179050d9`።
Manifest6/6፡ SOURCE_SHA53ee8ab፡ ኵሉ deterministic fields ምስለ
መካናዊ ፍሬ ተሣነዩ፤ elapsedMS ወprecommit sourceSHA ባሕቲቶሙ
ከcomparison ተፈልዩ። [ሰማዕት](../tests/evidence/sm83_v32_unscaled_ci_20261211.json)።

NEXT፡ መርምር ሐዲስ CI በSHA/run/job/log/artifact።
2026-12-11፡ temporal binomial block kernel ምርመራ ተፈጸመ፤
480 counts፡567 words፡81 basis transfers፡27 windows፡12 ሙሉ words
ሰመሩ። Exact bandwidth h ተጸንዐ፤ B2 materialization ዋጋ ወሰከ።
[ሐዲስ ኪዳን፡ ፍሬ ወNEXT](V32_TEMPORAL_KERNEL_20261211.md)።
ቀዳሚ ኪዳን ይትዐቀብ፦
አስቀድም exact finite-window transfer ወinverse ኪዳን፡
coefficient generation ወamortized operation count፡ checkpoint bytes።
ኢትግበር ንኡስ degree truncation ዘእንበለ ሰማዕት፤
ኢትዕቀብ ሙሉ dense polynomial በዝክር ዘእንበለ ልክዕ።
Oracle ዘrow ወ6 pinned actual words ይትዐቀቡ።
ወሰናት98134 B፡8426880000 T፡120000 frames ኢይትወለጡ።
ሙሉ Native ዘዝንቱ static-block schoolbook candidate ኢይገበር።
Stage1 ዘተርኅወ፡ G=ድልው፤ አልቦ ስእለተ እግዚአ ተግባር።
አልቦ Stage2/main/merge/release።
