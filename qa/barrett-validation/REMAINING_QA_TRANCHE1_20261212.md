# Revizyon regresyon Barrett — tranche Stage04–15 — 2026-12-12

**INCOMPLETE_OR_NOT_FULL_PASS; P02 pwodiksyon NOT_ACCEPTED.**

## Klasifikasyon

315/315 fichye Lua klase, 277 anplis 38 tès deja nonmen: 38 prior; 9 temwen prior; 35 wrapper rekirsif; 20 temwen atravè 14 audit ki rete; 117 tès fèy kandida; 8 tès fèy resous/I/O; 29 scope istorik; 20 tès endepandan Stage36–55; 19 kontra espesyalize; 3 helper/fixture; 1 jeneratè; 2 tès katalog/lang. Klasifikasyon se plan, pa Native PASS. Analiz literal pa pwouve tout depandans dinamik. Pa lanse wrapper ni temwen apa ki double tès; pa abandone ka long.

## Tranche1

Baz A cc31044a71c63703af5e65dfeebcb8898e351f04; kandida B 20a18e0b327e88e81f2a392cde872dc7f599235f. Source lock f1ad7578c4e5b520fb991a899db2733202d362f0; 394/395 blob verifye anvan/apre. Lua5.3.6 SHA256 fbad3fa661bdc5d8d2c71250ecb4689a398d9515d2059554db3bf4ccabfdcd92. Sandbox Linux sèlman; CPU110s/miray120s/AS768MiB/FSIZE16MiB, kanpay900s; headroom>=1.5GiB. 36 tès nouvo Stage04–15, 72 pwosesis; 71 exit0, 1 timeout, 72 stderr vid, 35/36 MATCH_PASS ak stdout idantik; 269.2895774630001s. Sis audit EXPECTED_RED te verifye temwen respektif yo san lanse yo ankò apa. Odit endepandan 144/144 fichye sòti ak resi, hach, lòd, klasifikasyon ak sous. Okenn pè pa rete san kòmanse.

## Timeout

test/stage13_patch_tests.lua: A timeout120.012630494s, exit -9, stdout vid; B exit0 nan 19.642473191s, stdout: PASS PATCH 06: 1344 lekti sou 24 pè, 672 hidden, 672 vizib, de komit ak legacy prezève. Pa deklare diferansyèl PASS ni nouvo benchmark. Pa repete B. Patisyon A sèlman nan yon nouvo kanpay: 24 pè orijinal (12 fiks + 12 jeneratè seed117) disjwen, 56 konbinezon i/back chak, tout assertion orijinal, 1344 lekti, 672 hidden/672 visible, san chanje tès pin. Verifye diferans wrapper, tout envantè, inyon disjwen, resi ak limit; prezève timeout orijinal. Pa ogmante limit oswa redui matris.

## Prèv ak NEXT

PC_LUA_BARRETT_REMAINING_QA_TRANCHE1_20261212.zip 54070 bytes SHA256 7c3d5d472b4c1b13ac16818fe0703e964368b1810b0794f0e68d8a458cbe5c7d; CRC154/154; manifest153/153, kopi Drive prive verifye. Achiv gen matrix.json, kourè, script klasifikasyon/odit, resi ak tout stdout/stderr. Pa gen chanjman src/test. NEXT: patisyon A Stage13, apre sa tranche Stage16–25; 103 lòt fichye fèy/audit/resource pou revizyon, ak scope istorik, Stage36–55, kontra espesyalize, katalog/lang. Pa gen replay benchmark oswa regresyon ki deja pase, pa gen CI, Soak, P03, FullDate, main, merge, release ni pwomosyon.