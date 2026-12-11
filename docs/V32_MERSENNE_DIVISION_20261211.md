# V32፡ ክፍለተ ተረፋት በSM83

PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ

## ኪዳን

`V32BankMersenneDivSmall`፡ M=2^e−1፡ 16<=e<=8016፡
W=ceil(e/8)<=1002፡ 1<=d<=5778። ውጽአት y=x*d^-1 mod M፡ 0<=y<M።
ኪዳነ arithmetic እም [scalar](V32_MERSENNE_SCALAR_20261211.md)።

9 B ምእትዋት፡ `wV32ModDivDst` 24-bit logical cursor፡ `Length` LE16፡
`Mask` 1/3/7/15/31/63/127/255፡ `Divisor` LE16፡ `RestoreBank`0..15።
Length2 ይቀበል Mask255 ባሕቲቱ። dst ይሰፍን W+2 bytes፤
ቀዳማይ W ይይዝ x፡ ክልኤቱ ዘተረፉ አልቦቶሙ ዋጋ ቅድመ ግብር።
በስምረት dst[0:W]=y፡ dst[W:W+2]=0። ምእትዋት ይትዐቀቡ፤
AF/BC/DE/HL፡ arena dispatcher state ወ256 B stage ይትወለጡ።

Trusted immutable descriptors1..14፡ ዘተጸንዑ logical/physical ወሰናት፡
ዘእንበለ alias ምስለ caller rank/output/metadata፡ resolved owners፡
SRAM enabled፡ ROMX bank1፡ serialized caller፡ ከመ ኪዳነ arena።
kernel ይፈትሽ canonical x፡ W+2 capacity ወlease ቅድመ ጽሕፈት።
gcd(d,M)!=1 ይትከላእ ቅድመ ጽሕፈት፡ ለx=0 ሂ።

Status0 ሰመረ፡ 2 invalid/capacity/canonical፡ 3 stale lease፡
4 arithmetic invariant፡ 5 nonunit። በመከልከል ቅድመ ጽሕፈት
SRAM ይትዐቀብ። በመከልከል ድኅረ ክፍል፡ dst ኢይትወከፍ፤
ጸዋዒ ያንጽሕ scratch በrelease። RestoreBank ይመለስ፡
bank cache ይትሠረዝ፡ owner/lease ኢይትወለጡ በkernel።

## ቅምር ወወሰናት

1. አስቀድሞ W+2 bytes ይትመርመሩ በ`V32ArenaPrepareChunk`።
   ነፍስ ወከፍ table entry 4 B፡ cursor LE24 ወlength8፡ 0=256።
   እስከ64 entries ይሰፍኑ በstage። ለW+2<=1004፡ 14 descriptors፡
   ነፍስ ወከፍ descriptor እስከ2 physical bank pieces፡ ስለዚ
   chunks<=floor((1004+255*28)/256)=31። ሀሎ ሂ 64-entry guard።
2. በreverse table ይትረከብ r=x mod d፤ ክልኤቱ extension bytes
   ኢይትነበቡ በዝንቱ pass። ነፍስ ወከፍ chunk ይፈትሽ lease
   ወlength እንደገና። በ8 restoring bit steps ይትገበር byte/d።
3. s=M mod d በe ጊዜያት s=(2*s+1) mod d። ሁለት s+1<2*d፡
   አሐዱ subtraction ይበቅዕ። 16-bit ሕሳብ ኢይሐልፍ።
4. ዑደት t=(t+s) mod d ለi=1..d−1። እመ t=0 ቅድመ d፡
   nonunit። target=−r mod d፡ እመ t=target፡ k=i። ዑደት ኢይቋረጥ
   በርክበ k፤ ይፈትሽ unit እስከ ፍጻሜ። ለtarget0 k0።
5. በforward table ይትጻሕፍ x+k*M፡ t_i=x_i+k*m_i+carry።
   carry<d፡ t_i<256*d፡ 24-bit accumulator ይበቅዕ፤ 8 shift/add
   ለm_i*k። ዘተረፈ carry ይትጻሕፍ በክልኤቱ extension bytes።
6. በreverse table ይትከፈል numerator በd። ተረፍ0፡ extension0፡
   canonical quotient ይትጸናዕ። 0<=x+k*M<d*M ያጸንዕ y<M።

አልቦ full-width WRAM ጥማር፡ host inverse ውስተ runtime፡
ወ`V32ArenaReadChunk` ዘይጠፍእ reverse table። 256 B stage ዘሀሎ
ይትጠቀም፤ ሐዲስ 39 B WRAM ምስለ9 B ምእትዋት።

## ፍሬ ዘመካን

[1427/1427 ሰመሩ](../tests/evidence/sm83_v32_banked_mersenne_div_20261211.json)።
1168 ውጽአት እኩላን ምስለ Python `x*pow(d,-1,M)%M` ወHost byte
algorithm፡ 240 nonunit መከልከላት፡ 19 invalid/capacity/lease/canonical።
11 e መጠናት፡ 8 d መጠናት፡ zero/one/max/seeded፡ 4 layouts፡
14 descriptors፡ cursor73728፡ bank/descriptor/256-byte ድንበራት።
16 SRAM banks ለcase፡ 13-bank release scrub፡ 9 B inputs፡
owner/lease/epoch/SP/restore bank/cache፡ stage tail ወ16 B guard ተጸንዑ።
ውላጠ epoch ቅድመ numerator ወድኅረ ቀዳማይ chunk ተፈትነ።
ዳግማይ ፍትነት ያጸንዕ ውላጠ አሐቲ byte ባሕቲታ ቅድመ reject።

1023 B ROM ዘkernel/helpers፡ 39 B WRAM፡ 12 B stack በcanary
ወ2400 control-flow states። ዐቢይ6597352 T/94 frames እምዝንቱ
ምርጡ cases፤ አኮ ወሰነ ኵሉ domain፡ አኮ ሙሉ calendar T።
ROM SHA256 `0dea86683f3d9fae585d0f3963fa0015b3aa4d41d8ad88b0c013c8a49c1d7ed3`።
RGBDS1.0.4/PyBoy2.9.0፡ 512 frames/case፡ 240 s wall፡ CPU250 s፡
768 MiB virtual memory። BUILD/18 manifest entries ተጸንዑ።
sourceSHA03171b98 ወworkingTreeModified=true ይርኢ ቅድመ commit ፍትነት፤
11 source SHA256 ያስር ትክክለ ፋይላት። CI ይፈትሽ ሐዲስ commit።

## ቀዳማይ CI

[ሰማዕት](../tests/evidence/sm83_v32_parent_ci_20261211.json)፡
48770250017 በdf5a6c8 ወ48775643973 በ03171b98 ተፈጸሙ ወሰመሩ28/28።
ቀዳማይ 27 logs/11 artifacts ተመርመሩ ቀዲሙ፤ ይእዜ verify149932232897
ተጸንዐ። ለ03171b98 smoke ተጸንዐ ቀዲሙ፡ ይእዜ ዘተረፉ27
checkout logs ወ11 artifacts ተጸንዑ፤ በኵሉ13 artifacts።
SHA256/CRC፡ 4 ሐዲስ manifests ወRESOURCE_TRACE.sha256።
ክልኤቱ verify AC.1 10 rows/50 fields እኩላን፡ 6 actual paths፡
L5778 rank1/middle/last ምስለ independent rank/word።
Native395 23/23 payloads፡ Native396 72/72 እኩላን።

## NEXT

መርምር ሐዲስ CI smoke በSHA/job/log/BUILD/RESULT/artifact።
ድኅረዚ ደምር add/mul/div በክፍለ count recurrence ዘተወሰነ፡
fourTight e7927/7949/7993/8009፡ independent exact oracle፡
ወትክክለ T/stack/lease/scrub ልክዕ። ቅድመ ሙሉ ረጅም ፍትነት፡
አነጻጽር measured operation trace ምስለ8426880000 T ወሰን።
ዘእንበለ ትክክለ ሙሉ count/CRT/rank/unrank ወ120000-frame ሰማዕት
V32 ወStage1 ኢይትወከፉ። ይእዜ isolated QA ROM ባሕቲቱ።
