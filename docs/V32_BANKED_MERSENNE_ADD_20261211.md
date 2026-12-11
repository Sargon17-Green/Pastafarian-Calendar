# V32፡ ድምረ ተረፋት በchunk/bank

PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ

## ኪዳን

ዝንቱ ክፍል ዘፍትነት ባሕቲቱ፤ አኮ ሙሉ Native V32 ወአኮ
ተወክፎ Stage1። ይትጠቀም በV32Arena ዘሀሎ ወ256-byte stage
ባሕቲቱ፤ አልቦ 2×1024 B ሐዲስ WRAM።

ምእትዋት፡ `wV32BankModDst`/`Src` 24-bit logical cursors፡
`Length` 1..1002 bytes፡ `TopMask` 1/3/7/15/31/63/127/255፡
`RestoreBank` 0..15። e=8*(Length-1)+bit_length(TopMask)።
ክልኤቱ ቁጥራት little-endian፡ 0<=x,y<2^e-1።
ውጽአት፡ dst=(x+y) mod (2^e-1)፡ src ዕቁብ።
ምእትዋተ WRAM ዕቁባት፤ AF/BC/DE/HL ይትወለጡ።

የሐልዉ መካናተ ክልኤቱ ቁጥራት በtrusted immutable descriptor table፤
ኢይትካተቱ በphysical SRAM፡ ወኢይትደባለቁ ምስለ rank/output።
ዝንቱ ኪዳን ዘጸዋዒ፤ አኮ ፍትነተ alias ውስተ kernel።
Owner map ቀድሞ ይትፈታሕ፡ SRAM ይትከፈት፡ ROMX bank1 ይሃሉ፡
አልቦ መሐበረ ግብር ወውላጤ lease ውስተ አሐዱ chunk።
ጸዋዒ ያጽንዕ መጠነ table፡ physical owner capacity ወ24-bit ወሰን።

Status 0 ድምር ተፈጸመ፤ 2 ምእትዋት/descriptor ዘኢሰምረ፤
3 lease ዘአረገ/ትእምርት ዘኢተሣነየ፤ 4 fold እምወሰን።
Length/mask ይትፈተኑ ቅድመ ጽሕፈተ SRAM። እመ ተዓግተ ድኅረ
ክፍለ ጽሕፈት፡ dst ኢይትወከፍ፤ ጸዋዒ ያጥፍእ scratch በrelease።
አልቦ atomic publication ውስተ ዝንቱ ክፍል። በኵሉ ምላሽ
RestoreBank ይመለስ፡ selected-bank cache ይትሠረዝ፤ lease ኢይትወለጥ።

## መንገድ

1. Read source chunk እስከ256፡ descriptor/bank ድንበር።
2. Prepare destination በውእቱ ወዘእምኔሁ ንኡስ መጠን።
3. V32AddChunk ይገብር ድምር፤ carry ይዕቀብ እስከ ካልእ chunk።
4. Top mask፡ end-around carry፡ ወcanonical zero ይትገበሩ
   በውእቱ arena፡ ዘእንበለ ቦታ ዘምሉእ ቁጥር።

## አናቅጸ ፍትነት

Python integer `(a+b)%((1<<e)-1)` oracle ይኩን ዘርእሱ።
ይትፈተኑ full256፡ descriptor 1/255/256፡ bank8191/8192፡
fragmented owner maps፡ e7927/7949/7993/8009፡ carry/fold/zero፡
src ወኵሉ SRAM ዘእንበለ dst፡ inputs፡ owner/lease፡ selected bank፡
SP/stack፡ መከልከል ቀዳማዊ ወድኅረ ክፍል፡ release scrub።
ልክዐ T ይኩን እምPyBoy hook ዘተፈተነ፡ stack እምcanary ወcontrol-flow።
ለcase 512 frames፡ ለrun 180 s፡ CPU190 s፡ 768 MiB virtual memory።
build ወrun ይትለዩ ከመ ፍትሐ b30bd2f0። አልቦ ውላጤ
120000-frame ወሰነ calendar፡ Native370..396፡ main ወmerge።

## ፍሬ 2026-12-11

[564/564 ሰመሩ](../tests/evidence/sm83_v32_banked_mersenne_20261211.json)።
556 ድምራት ምስለ oracle፡ 8 መከልከላት፤ 4 layouts፡
PLAIN/BANK/ROWS14/CURSOR24። ይከትቱ 13 ምርጡ e እም1 እስከ8016፡ 14 descriptors፡
cursor73728፡ owners41=[3,5]/42=[4,6]/43=[7..15]።
ኵሎሙ 16 SRAM banks ለአሐዱ case ተመርመሩ፤ 13 scratch banks
በrelease ነጽሑ። ምእትዋት፡ src፡ owner/lease፡ reserved banks፡
caller bank ወSP ተዐቀቡ። መከልከል ቀዳማዊ ኢጸሐፈ SRAM፤
ክልኤቱ ድኅረ-ክፍል መከልከላት ጸሐፉ አሐደ ባይት ባሕቲቱ
ከመ ኪዳን፡ ወውጽአት ኢተወከፈ።

490 B ROM ለዝንቱ wrapper ወhelpers፤ 22 B ሐዲስ WRAM
ምስለ 10 B ምእትዋት። 256 B stage እምarena ዘሀሎ፤
490 B ኢይከትቱ ቀዳማይ arena/lease/add kernel። 10 B stack
በcanary ወ3172 control-flow states ተጸንዐ፤ ወሰነ መርመራ
BeforeCall..AfterCall፡ ምስለ CALL ዘጸዋዒ።

RGBDS1.0.4/PyBoy2.9.0፡ ዐቢይ 320296 T ወ5 frames ለcase።
ዝንቱ ዐቢይ እም564 ምእትዋት ባሕቲቱ፡ አኮ ወሰነ ኵሉ
domain ወአኮ ሙሉ V32 ልክዕ። ROM SHA256፡
`2712df109f80d71e7a8822ce0b7017f7dedf9f2fbcd801d1deb9af6c1773a38f`።
ፍሬ ይርኢ base SHA b30bd2f0 ወworkingTreeModified=true፤
እውነተ ምንጭ በ11 SHA256 ዕቁብ። መንገደ Docker ይትፈተን
በCI ሐዲስ፤ ፍትነት ዘመካን ተገብረ በRGBDS binaries።

## NEXT

መርምር CI በሐዲስ SHA፡ ወአጽንዕ BUILD/RESULT/manifests።
ቀጽል modular mul/div በዝንቱ arena፡ ከመ ኪዳን ውሱን፡
ዘእንበለ ሙሉ ቁጥር በWRAM። ድኅረዚ count/CRT/rank/unrank፡
ሙሉ T/stack/bank/scrub አናቅጽ ይትደለዩ። Stage1 ዘተርኅወ።
