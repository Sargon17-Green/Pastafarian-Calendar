# ዕቃበ መዝገብ ቅድመ scalar arithmetic

PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ

2026-12-11፡ ዕቁብ ጽሑፍ እምመስመር23፡ ምስለ መስመር41 ተነጻጸረ።
K23 ወF41 ታሪክ ኢትጠፍእ፤ F41 ቀረበ ወ50000 ወሰን።

## CHECKPOINT

[2026-12-11 | df5a6c80215149ca7215b7c09d0eba5e5ca59471] V32BankMersenneAdd ተገብረ በ256-byte arena chunks። 564/564 ሰመሩ በመካን ወCI48770250017 smoke149932233243፤ ZIP SHA256/CRC፡ 18/18 manifest፡ 564 records እኩላን። 490 B ROM፡ 22 B ሐዲስ WRAM፡ 10 B stack፡ ዐቢይ320296 T/5 frames። 6/6 ፋይላት readback። CI48767496957 27 completed logs/10 artifacts ተመርመሩ፤ verify IN_PROGRESS። ሙሉ CI ወሙሉ Native V32 ገና ኢተወከፉ፤ Stage1 ዘተርኅወ።

## NEXT

መርምር CI48767496957 verify በb30bd2f0፡ ወዘተረፉ CI48770250017 በdf5a6c80215149ca7215b7c09d0eba5e5ca59471፤ ኢትድገም dispatch ወ564 ፍትነታት ዘተወከፉ በውእቱ SHA ዘእንበለ ምክንያት። ቀጽል modular mul/div በarena ምስለ ኪዳን፡ oracle ዘርእሱ፡ 256-byte stage ወልክዐ T/stack። ድኅረዚ count/CRT/rank/unrank ወሙሉ bank/scrub/120000-frame አናቅጽ። ዕቀብ Native370..396፤ አልቦ Stage2/main/merge/release።

## SHA

df5a6c80215149ca7215b7c09d0eba5e5ca59471

## ወሰን

አልቦ ስእለተ እግዚአ ተግባር። ድምረ ተረፋት በarena ተፈትነ ባሕቲቱ፤ modular mul/div/count/CRT/rank/unrank ወሙሉ V32 T/stack/ROM ገና ኢተጸንዑ። Stage1 ዘተርኅወ፡ G=ድልው።

## ሰማዕት

ሰማዕት፡ https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/df5a6c80215149ca7215b7c09d0eba5e5ca59471
ኪዳን፡ https://github.com/Sargon17-Green/Pastafarian-Calendar/blob/df5a6c80215149ca7215b7c09d0eba5e5ca59471/docs/V32_BANKED_MERSENNE_ADD_20261211.md
ፍሬ፡ https://github.com/Sargon17-Green/Pastafarian-Calendar/blob/df5a6c80215149ca7215b7c09d0eba5e5ca59471/tests/evidence/sm83_v32_banked_mersenne_20261211.json
564/564 ሰመሩ በRGBDS1.0.4/PyBoy2.9.0፡ 556 ድምራት ምስለ Python oracle፡ 8 መከልከላት። 4 layouts፡ 14 descriptors፡ cursor73728፡ fragmented owners፡ e1..8016 በ13 ምርጡ መጠናት። 16 SRAM banks ለአሐዱ case፡ 13 banks release scrub፡ src/inputs/owner/lease/SP/caller bank ተጸንዑ። 490 B ROM ዘwrapper/helpers፡ 22 B ሐዲስ WRAM፡ 256 B stage ዘሀሎ፡ 10 B stack በcanary/3172 control-flow states። ዐቢይ 320296 T/5 frames ለcase፡ አኮ ወሰነ ኵሉ domain። ROM SHA256=2712df109f80d71e7a8822ce0b7017f7dedf9f2fbcd801d1deb9af6c1773a38f። 6/6 ፋይላት readback፡ +1/-0 commit።
CI48767496957፡ 27 completed/success logs በb30bd2f0 ተጸንዑ፤ Native395 23/23 payloads፡ Native396 72/72። 10/10 artifacts SHA256/CRC፡ 3 manifests ወRESOURCE_TRACE.sha256 ሰመሩ። verify ገና IN_PROGRESS። CI48770250017 በሐዲስ SHA ተንሥአ።
CI48770250017፡ smoke job149932233243 ተፈጸመ ወሰመረ በdf5a6c80215149ca7215b7c09d0eba5e5ca59471። 564/564 ፍሬያት እኩላን ምስለ መካን፤ artifact16516495665 60277 B፡ SHA256=4044545098f615ba12c21256a08b8a267e92c91efe8831d4af4f360d26c2e51d፡ CRC ወ18/18 manifest ሰመሩ። 11 source SHA256፡ 3 products፡ BUILD SHA256=8c229acd9bf50e0c50000dc1fc17d784467df27395159ddae576942fc71fcfc1 ተጸንዑ። ሙሉ CI ገና IN_PROGRESS፡ አኮ PASS።

