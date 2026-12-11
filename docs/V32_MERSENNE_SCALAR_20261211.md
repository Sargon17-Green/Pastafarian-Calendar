# V32፡ ብዜት ወክፍለት በቁጥር ንኡስ

PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ

## ወሰን ወምክንያት

እምኪዳነ `sm83_v32_multi_modulus_qa.js`፡ መብዝኂ/መክፈሊ
ዘcoefficient እስከ5778። ስለዚ ዝንቱ መንገድ ይገብር
scalar arithmetic፡ አኮ ብዜተ ክልኤቱ full-width ቁጥራት።
ይዕቀብ M=2^e-1፡ fourTight e7927/7949/7993/8009።

## ኪዳነ SM83 multiplication

`wV32ModMulDst` 24-bit logical cursor፡ `Length` 2..1002 bytes፡
`Mask` 1/3/7/15/31/63/127/255፡ `Factor` 0..5778፡ `RestoreBank`0..15።
e=8*(Length-1)+bit_length(Mask)፡ e>=16፤ ለLength2 Mask255 ባሕቲቱ።
dst=x፡ 0<=x<M፡ little-endian። ውጽአት dst=(x*Factor)%M።
9 B ምእትዋት ይትዐቀቡ፤ AF/BC/DE/HL ይትወለጡ።

Trusted immutable arena table፡ logical/physical ወሰናት፡ ዘእንበለ
alias ወrank/output፡ resolved owners፡ SRAM enabled፡ ROMX bank1፡
serialized ግብር ከመ ኪዳነ banked addition። ጸዋዒ ያጽንዕ canonical
input፤ kernel ኢይፈትሽ ሙሉ ቁጥር ቅድመ ግብር።
Status0 ሰመረ፡ 2 invalid፡ 3 stale lease፡ 4 fold እምወሰን።
በመከልከል ድኅረ ክፍል፡ dst ኢይትወከፍ፡ ጸዋዒ ያንጽሕ
scratch በrelease። RestoreBank ይመለስ፡ bank cache ይትሠረዝ።
አልቦ ሐዲስ full-width WRAM፡ አልቦ extension bytes በSRAM።

## ቅምረ multiplication

በbase256፡ t_i=q*x_i+c_i፡ y_i=t_i mod256፡ c_(i+1)=floor(t_i/256)።
c_i<q፡ t_i<256*q፤ 24-bit ዝክር ይበቅዕ። 8-bit input ×16-bit q
ይትገበር በ8 shift/add ጊዜያት። ክፍላት እስከ256 bytes፡
carry ይቀጽል በdescriptor/bank ድንበር።

P=q*x፤ P=L+H*2^e፡ 0<=L<=M፡ 0<=H<q። 2^e≡1 (mod M)፡
ስለዚ ይትገበር L+H። H<=5777<M እስመ e>=16። ዳግማይ
overflow እመ ሀሎ፡ high=1 ባሕቲቱ፤ ሁለት fold ይበቅዑ።
M ይትቀየር ወ0 በcanonical pass። አልቦ full-width product ጥማር።

## ኪዳነ division ዘሐዲስ ምዕራፈ ክፍል

1<=d<=5778፡ gcd(d,M)=1። ውጽአት y≡x*d^-1 (mod M)፡ 0<=y<M።
እመ gcd!=1፡ ይትከላእ ቅድመ ጽሕፈት፤ ኢይኅረይ አሐደ እምብዙኃን
ሥረወ ሕሳብ። fourTight ይረክብ ኵሎ 1..5778 መክፈሊ አሐደኛ።

r=x mod d፡ s=M mod d። ኅረይ 0<=k<d ዘr+k*s≡0 (mod d)።
y=(x+k*M)/d ትክክል፡ እስመ 0<=x+k*M<d*M።
Native ምክር፡ remainder በreverse byte sweep፤ s በe ጊዜያት
s=(2*s+1) mod d፤ k በbounded additive cycle። ዑደት እመ
ተመልሰ ወ0 ቅድመ d፡ gcd!=1። ዝንቱ አኮ host inverse ዘruntime።

ለnumerator ይበቅዑ W+2 SRAM bytes፤ አልቦ full-width WRAM።
በባይት ይትፈጠር x+k*M፡ ድኅረዚ long division እምላዕለ ወታሕተ።
ቅድመ ጽሕፈት ይትፈተን capacity፡ unit ወlease።
መመለስ በchunk ይጠቀም 256-byte stage ከtable ዘcursor/length፤
አልቦ Native division ውስተ ቀዳማይ commit03171b98። ቅምሩ በHost byte QA
ይትፈተን ምስለ Python `pow(d,-1,M)` oracle።

## አናቅጽ

SM83 multiplication፡ oracle `(x*q)%M`፡ 4 arena layouts፡
descriptor/bank/carry/fold/zero፡ 16 SRAM banks ለcase፡ 13-bank scrub፡
inputs/owner/lease/SP/bank ዕቃበ፡ መከልከል ቀዳማዊ ወድኅረ ክፍል።
512 frames/case፡ 180 s/run፡ CPU190 s፡ virtual memory768 MiB።
ብዜት ሰመረ እመ ተጸንዐ ROM/SHA/log/artifact። Host division PASS
አኮ Native division PASS። ሙሉ count/CRT/rank/unrank ወ120000-frame
calendar ገና ይትደለዩ፤ Stage1 ዘተርኅወ።

## ፍሬ ዘመካን

[SM83 multiplication](../tests/evidence/sm83_v32_banked_mersenne_mul_20261211.json)፡
1436/1436 ሰመሩ፡ 1424 ድምረ ብዜት ምስለ oracle፡ 12 መከልከላት።
136 cases ክልኤተ fold ገብሩ። 579 B ROM ዘkernel/helpers፡
23 B ሐዲስ WRAM ምስለ9 B ምእትዋት፡ 10 B stack በcanary
ወ2814 control-flow states። አልቦ stage ጽሕፈት ወSRAM extension።
16 banks ለcase ተመርመሩ፡ 13 banks በrelease ነጽሑ።
ዐቢይ 1255532 T/18 frames እምዝንቱ ምርጡ cases ባሕቲቱ፤
አኮ ወሰነ ኵሉ domain ወአኮ ሙሉ calendar ልክዕ።
ROM SHA256 `b39f7f33df7c18ca84c7552a1b256bf515debaf9fab4c395a553360a39992d68`።
RGBDS1.0.4/PyBoy2.9.0፡ በbinaries ተፈትነ፤ Docker እምCI ይትጸናዕ።
ፍሬ ይርኢ base SHA df5a6c8፡ workingTreeModified=true፡ 10 source SHA256።

[Host division](../tests/evidence/sm83_v32_modular_division_bytes_20261211.json)፡
10588 small exact cases፡ 4943 nonunit መከልከላት፡ 5 invalid፡
23112 fourTight unit ፍትነታት፡ 128 full-width ውጽአት ምስለ
Python modular inverse ተሣነዩ። numerator እስከ1004 bytes፡
አኮ ዝክረ Native ልክዕ። ዘSM83 division ግብር ይእዜ ተገብረ፤ ኪዳን ወ1427 ፍትነታት
በ[V32_MERSENNE_DIVISION_20261211.md](V32_MERSENNE_DIVISION_20261211.md)።

## NEXT

መርምር ሐዲስ division CI በSHA/log/BUILD/RESULT/manifests።
ድኅረዚ ደምር add/mul/div በክፍለ count recurrence ዘተወሰነ፡
fourTight ወindependent exact oracle፡ measured T/stack/lease/scrub።
ዘእንበለ ሙሉ count/CRT/rank/unrank ወT/stack/ROM አናቅጽ
Stage1 ኢይትወከፍ።
