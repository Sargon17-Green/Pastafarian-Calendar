# QA Barrett: rekiperasyon PATCH06 ak tranche Stage16–17 — 2026-12-12

## Idantite ak limit

A cc31044a71c63703af5e65dfeebcb8898e351f04; B 20a18e0b327e88e81f2a392cde872dc7f599235f. Git blob orijinal Stage13 66cf9aadb3d2b5ef5db596ce9999723a5a6d0e0a. Source lock f1ad7578c4e5b520fb991a899db2733202d362f0; 394/395 blob verifye anvan/apre toude kanpay yo. Lua 5.3.6 SHA256 fbad3fa661bdc5d8d2c71250ecb4689a398d9515d2059554db3bf4ccabfdcd92. Sandbox Linux sèlman, pa sou 2024/2021. CPU110s/miray120s/AS768MiB/FSIZE16MiB pa pwosesis, 900s pa kanpay. Patisyon: 2 pwosesis maksimòm an menm tan sou CPU separe, cgroup 4 GiB, headroom anvan chak lansman pè >=3 GiB; CPU/AS/FSIZE verifye nan /proc pou 2 dènye pwosesis yo. Tranche2a: seri A/B, headroom >=1.5 GiB. Pa gen chanjman src/test, CI, benchmark, Soak, P03, FullDate, pwomosyon oswa merge/release.

## Stage13 PATCH06: rekiperasyon A sèlman

RECONSTRUCTED_PARTITION_A_PASS: 6 gwoup disjwen, 4 pè chak, 24/24 pè, 1344/1344 ka (672 hidden, 672 visible), 6 exit0, 6 stderr vid, 0 timeout. Kanpay 69.619340952s; max patisyon 23.438126635s. Wrapper separe SHA256 4f897513d9709c4ad92ccad030069a7c1d711bc9f383a831dca8d49843f67b72; tès orijinal pa chanje; diferans ranvèse egzak, luac parse-only PASS. Odit endepandan verifye kò assertion byte-idantik, 12 pè fiks ak 12 pè jeneratè seed117, idantite/inyon disjwen, tout kontè, 16 fichye brit (12 nouvo, 4 prior). B pa relanse; PASS B anvan an rete 19.642473191s. Timeout orijinal A120.012630494s rete TIMEOUT_NOT_PASS; sa pa yon nouvo PASS monolitik ni yon benchmark. Nouvo prèv kouvri tout ka yo ak oracle orijinal la, pa yon konparezon stdout brit A/B pou chak ka.

## Tranche2a Stage16–17

17/17 MATCH_PASS (Stage16 11/11, Stage17 6/6), 34/34 exit0, stderr vid, 0 timeout, stdout egzak pou chak pè, 20.343700749s. Odit endepandan 68 fichye brit ak resi, sous, hach ak envantè PASS. Yon audit Stage16 rele temwen test/stage16_regression_tests.lua nan kontra EXPECTED_RED li; temwen pa lanse apa. Plan Stage16–25 gen 63 tès, tout 17 seleksyone san replay; 22 Stage18–21 ak 24 Stage22–25 rete. Plan SHA256 23b31f8b2a0f63dace57a18af472e344cb421952ef8991affdaccfddf0f11068. Patisyon Stage13 te fini anvan tranche2a kòmanse.

## Prèv ak NEXT

PC_LUA_BARRETT_STAGE13_PARTITION_TRANCHE2A_20261212.zip 41429 bytes, SHA256 1159a9c19a82ccdb5298d607d2ecdbaababdbc40783b5c74dc714892e4ef90cc; CRC105/105, manifest104/104, kopi prive Drive verifye. Achiv gen script, diff, plan, resi, odit, stdout/stderr nouvo ak 4 fichye prior. Kenbe regresyon orijinal 34/37, twa konfli scope NOT_PASS; tranche1 35/36 ak timeout istorik, rekiperasyon separe 1344/1344; tranche2a 17/17; benchmark48/48; QA siplemantè1272/1272. P02 pwodiksyon NOT_ACCEPTED. NEXT: tranche2b Stage18–21 (22 pè), apre sa tranche2c Stage22–25 (24 pè), lòt kontra ak fences istorik toujou pou revizyon. 86 nan 103 fichye fèy/audit/resource ki te rete apre tranche1 poko pase nouvo kanpay dirèk; pa deklare yo PASS. Pa repete B Stage13, 17 pè Stage16–17, oswa okenn kanpay ki deja fini.
