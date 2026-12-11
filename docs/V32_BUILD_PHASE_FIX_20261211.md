# V32፡ መለያየተ build ወፍትነት

PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ

## ፍሬያተ CI

[CI48756223150](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48756223150)
ተፈጸመ ወሰመረ፡ 28/28 jobs፡ SHA `bd2e5f796e860b4ff7f53adfc4defc1c153caea2`።
verify job `149884249969`፡ AC.1 10/10 መስመራት፡ 50/50 ውጽአት፡
6/6 መንገድ፡ exact-prefix ወL5778 rank1/middle/last ሰመሩ።
9/9 ZIP በSHA256 ወCRC ተጸንዑ። ሰማዕተ 27 ካልኦት jobs ወZIP
እምቀዳሚ መርመራ ዕቁብ፤ አልቦ ድግም ፍትነት።

[CI48761201413](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48761201413)
ተፈጸመ በFAILURE፡ 27 jobs ሰመሩ፡ `dmg-native-smoke` ተዓግተ።
28/28 checkout SHA ተጸንዑ፤ 10/10 ZIP በSHA256 ወCRC ተመርመሩ።
verify ሰመረ፤ resource trace 55,713,392 T/20 B ሰመረ።
[`መዝገበ መከልከል`](../tests/evidence/sm83_ci_build_failure_48761201413.json)።

job `149901288971`፡ ሐዲስ መንገደ ድምረ ተረፋት ተዓግተ
ቅድመ ስብስበ assembly። artifact `16509344153` ይዕቀብ `rgbds.log`
ባሕቲቱ፤ SHA256 `4087f2b1a62535eb9ede50be4a3197240376263aad9e5dd4fe2a8e98f3d171bb`።
log፡ `runtime/cgo: pthread_create failed: Resource temporarily unavailable`።
ዝንቱ ፍሬ ዘመነሻ Docker client፤ አኮ ስሕተተ ሕሳብ SM83።
client ተወርሰ `ulimit -v 786432`። ሐሳበ ምክንያት፡ ወሰነ address
space ዘፍትነት ተገብረ ለGo client ዐዲ፤ log ባሕቲቱ ኢያጸንዕ
ዘወሰነ ርእሱ ዘከልአ pthread። አልቦ ዳግማይ dispatch ለውእቱ SHA።

## ውላጤ

`--phase build` ይገብር ስብስበ ወያጽሕፍ `BUILD.json`።
RGBDS container፡ 256 MiB memory፡ 1 CPU፡ 64 PIDs፤
Docker client፡ `GOMAXPROCS=2`፡ `GOMEMLIMIT=256MiB`።
GOMEMLIMIT መምርሒ ዘGo እንጂ አኮ ወሰነ virtual memory።
ወሰነ CPU 190 s፡ ግዳም 200 s ወCI step 4 minutes ዕቁብ።

`--phase run` ይጀምር ፍትነተ PyBoy ባሕቲቱ።
ይዕቀብ 768 MiB virtual memory፡ 190 s CPU፡ 200 s ግዳም፡
180 s ውስጥ፡ 8 frames ለጥንድ። ቅድመ ፍትነት ያነጻጽር
`BUILD.json` ምስለ HEAD፡ 4 SHA256 ዘምንጭ፡ ROM፡ map ወsymbols።
ዘኢተሣነየ ይትከላእ። አልቦ ውላጤ assembly፡ oracle፡ ምእትዋት
ወ120,000-frame ወሰነ calendar።

build ይዕቀብ ፍሬ ቀዳማዊ በ`*_previous_*`፤ አልቦ መሐበረ PASS
ቀዳማዊ ምስለ build ሐዲስ። እመ ተዓግተ፡ `FAIL.json` ወ`RESULT.json`
ያርእዩ ፍሬ FAIL፡ phase ወsourceSHA፤ አኮ PASS ዘቀደመ።

## ፍትነት ዘተገብረ

[`ፍሬ`](../tests/evidence/sm83_v32_build_split_20261211.json)፡
**1,987/1,987 ሰመሩ** በክልኤቱ ዘተለየዩ ግብራት።
build በRGBDS 1.0.4 binaries፤ run በPyBoy 2.9.0 ምስለ ኵሎሙ
ወሰናት ዘላዕለ። 1,987 መዝገባት እኩላን በኵሉ ምስለ ፍሬ ቀዳማዊ።
ROM SHA256 `cb98822bd6dbfb2cd8037943a21106c11e576fd6981db81b21669af4fe9075f3`።
stack 6 B፤ 94 B ROM፡ 1 B ዝክር ቋሚ፤ ምእትዋት ዘእንበለ።
መንገደ Docker በዝንቱ መካን ኢተፈተነ፤ ሰማዕቱ እምCI ሐዲስ
ይትደለይ። ዝንቱ ልክዕ አኮ ሙሉ Native V32።

## NEXT

መርምር CI ዘሐዲስ SHA፡ build ወrun ዘተለየዩ፡ `BUILD.json`፡
`RESULT.json`፡ logs ወSHA256SUMS። እምድኅረ ሰማዕተ መቀጸል፡
ቀጽል 256-byte chunk/bank መቀጸል። Stage1 ዘተርኅወ፤
አልቦ main፡ merge፡ release ወስእለተ እግዚአ ተግባር።
