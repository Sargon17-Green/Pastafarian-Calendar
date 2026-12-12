# Validasyon Barrett — rezilta regresyon, benchmark annatant

Baz fiks: `cc31044a71c63703af5e65dfeebcb8898e351f04`. Kandida QA fiks: `20a18e0b327e88e81f2a392cde872dc7f599235f`. Fichye `source_lock.json` fikse tout 394/395 blob nan src/test. Pa itilize HEAD k ap deplase. Kourè a pa gen rezo, pa itilize CI, epi li pa chanje sous yo.

## Kanpay regresyon

37 tès endividyèl Stage02/03/26–29 ak bigint; 74 pwosesis maksimòm. Tès odit wouj yo rele temwen orijinal yo; pa rele temwen yo yon dezyèm fwa. Suite rekirsif yo pa lanse pou evite repete Stage01–29. Konpare sòti, stderr ak exit egzak.

Twa konfli scope ki te deja konnen nan Stage27/28/29 yo entèdi `postStir12` sou facade ki pi resan an. Yo pa konte kòm PASS menm lè toude bò bay menm echèk. Nenpòt lòt echèk oswa timeout bloke. Sa se regresyon konplè pou lis fiks 37 tès la, pa tout Stage01–55.

### Rezilta egzekisyon 2026-12-11

Otorizasyon pwopriyetè: Issue #29, kòmantè 7563818716. Se te yon sèl kanpay; otorizasyon an konsome lè `native.started` te ekri.

Premye tantativ 2026-12-09 te kanpe nan preflight: `FREE_KIB=1278016`, anba minimòm 1.5 GiB (`1572864 KiB`). Li sòti ak kòd 90 anvan Native; li pa t konsome otorizasyon an.

Dezyèm tantativ 2026-12-11 te pase preflight ak `FREE_KIB=2550604`, verifye sous ak AST, epi kòmanse Native. Jounal la make `REGRESSION_START; NO BENCHMARK`.

Rezilta:
- Estati resi a: `MATCH_WITH_KNOWN_CONFLICTS_NOT_FULL_PASS`.
- 37 tès; 34 `MATCH_PASS`; 3 `KNOWN_SCOPE_CONFLICT_NOT_PASS`.
- 74 pwosesis: 68 exit 0, 6 exit 1, 0 timeout.
- 37/37 pè A/B gen stdout idantik ak stderr idantik.
- Tout 6 stderr ki pa vid yo se egzakteman twa konfli scope yo, yon sèl pou chak bò A/B.
- `source_lock_before` ak `source_lock_after` rete A=394, B=395.
- Lua 5.3.6; limit pa pwosesis: CPU 110 s, wall 120 s, AS 768 MiB, FSIZE 16 MiB; limit kanpay 900 s.

Prèv lokal:
- `Downloads/P02_LUA_BARRETT_REGRESSION_20261209_V001.zip`
- 24,570 bytes; SHA256 `04ee6cb7904cb5b35fa2610316206939b6391eb1fb38f0682d627b3d675d74ee`.
- 151 antre ZIP te louvri/dekonprese; 150/150 liy manifest SHA256 matche.
- Lansè lokal: `RUN_P02_LUA_BARRETT_REGRESSION_V001.cmd`, 10,488 bytes, SHA256 `630132e1b43de7592936f3c9f3341d910f8f07270567d35e6f66e7190e414ae2`.

### Adjudication twa konfli scope yo

Tès ki pa pase yo:
- `test/stage27_scope_tests.lua`: `Stage 28+ antre twò bonè: postStir12`.
- `test/stage28_scope_tests.lua`: `Stage 29+ antre twò bonè: postStir12`.
- `test/stage29_scope_tests.lua`: `Fuit oracle/oswa Stage 30+: postStir12`.

Verifikasyon endepandan sou lock fiks la:
- `src/post_stir_12.lua` gen menm Git blob nan A ak B: `a2d6a01fa4cbec6763b0bdc69566e86da976fc83`.
- Twa tès scope yo gen menm Git blob nan A ak B: Stage27 `c06b31175e707eb9b8e7ab0570f3ffd1f1ba4472`; Stage28 `464dcb63f75b417b9fecef515a09875159c22278`; Stage29 `a991c376b708bbfc21370dd99a81a55d99e8dfbe`.
- Kòd tès yo entèdi prezans `postStir12`, men modil la deja egziste nan baz A epi li rete idantik nan B. Twa echèk yo se konfli ant ansyen tès scope yo ak facade ki pi resan an; yo pa yon diferans ant A ak B, men yo pa PASS.

Konklizyon: rezilta a montre 34 tès regresyon ki matche ak twa konfli scope ki te deja konnen. Li pa yon PASS konplè, li pa prèv vitès, epi li pa akseptasyon P02 pou pwodiksyon.

## Kanpay benchmark separe — OTORIZE YON SÈL FWA; EGZEKISYON ANNATANT

Pwopriyetè a apwouve yon sèl kanpay benchmark A/B nan konvèsasyon 2026-12-12 la; apwobasyon an anrejistre nan Issue #29. Dimansyon an rete egzakteman 8 pè AB/BA pou chak travay, 48 pwosesis maksimòm: 12 travay postStir12 sou sis vektè bowls, 512 rès modulo 720, ak 512 rès negatif modulo M. Chak pè altène lòd A/B pou diminye efè lòd.

Kritè pwopoze yo (pa yon akseptasyon pwodiksyon): medyàn rapò CPU A/B >=1.10 pou stir, omwen 7/8 pè pi rapid; medyàn A/B >=1/1.10 pou chak klas fallback; medyàn CPU chak bò chak klas >=0.1 s, sinon `TIMING_INCONCLUSIVE`. Tout 8 pè ak tout mezi dwe rete nan rapò a; pa retire outliers, pa repete, pa chanje vektè apre lansman. Rezilta `BENCHMARK_THRESHOLD_MET` se sèlman satisfaksyon papòt benchmark limite a, li pa akseptasyon pwodiksyon.

Limit chak pwosesis: CPU110s, wall120s, AS768MiB, FSIZE16MiB; limit kanpay 900s ak watchdog ekstèn 1500s+10s. Preflight la dwe verifye resous lame, hash pake Lua5.3.6, sous 394/395 blob, script, oracle, classifier ak chemen rezilta fre. Pa gen enstalasyon sistèm; pakè yo ekstrè nan espas tanporè. Yon sèl lansman; rezilta yo dwe konsève menm si papòt la pa satisfè.



### Preflight RAM — 2026-12-12, 04:58 +02:00

De mezi Windows anvan lansman: 1,555,732 KiB (1.48 GiB), epi 1,032,752 KiB (0.98 GiB). Minimòm obligatwa a se 1,572,864 KiB (1.50 GiB); dènye mezi a manke 540,112 KiB (~0.52 GiB). Disk lib: 24.72 GiB. Preflight la kanpe anvan WSL, anvan kreye kadna one-shot la, epi anvan premye pwosesis Lua a. Pa gen benchmark Native ki te kòmanse; otorizasyon pwopriyetè a rete disponib. Pa fèmen pwosesis oswa diminye limit pou kontoune kondisyon an.

Lansè lokal prepare: `RUN_P02_LUA_BARRETT_BENCHMARK_20261212_V001.cmd`, SHA256 `f9fc27f1483b1a0442196b221aca855897683261988af1bb974e590207019891`. Bootstrap SHA256 `a1269c8065c7bddddf1442df712609f7624a837820f5a736ed2a3614cf9467d6`. Chemen rezilta a fikse epi pa t kreye. Pwochen etap: tann pou RAM lib la depase 1.50 GiB, reverifye, epi lanse menm pakè a yon sèl fwa sèlman.
Pa repete regresyon 37 tès yo, pa egzekite CI, Soak, P03 oswa FullDate, pa chanje sous pwodiksyon, main, merge oswa release. P02 pwodiksyon rete NOT_ACCEPTED.


### Koreksyon lansè V002 — 2026-12-12

V001 pa dwe egzekite: liy `:PAYLOAD` te kole ak base64 a (0 separatè egzak, liy 10492 karaktè), epi sond `lua -e` ak non fichye kòm script te kapab egzekite kòd olye de sèlman analize li. Nouvo lansè lokal `RUN_P02_LUA_BARRETT_BENCHMARK_20261212_V002.cmd` (13577 bytes, SHA256 `79578021eccc5c0c8dc47d9f2fc121a56aa58fbb306259c0cc43b81f2a1bcfb5`) sèvi ak bootstrap `P02_LUA_BARRETT_BENCHMARK_BOOTSTRAP_V002.py` SHA256 `042f0654f87335b015f08ef4210e34261207b1348046be7e38c0a9fea5a213b9`. Twa koreksyon egzak bootstrap: gad kadna bonè, `luac5.3 -p` pou 5 fichye, epi konsèvasyon kòd sòti kourè a ak verifikasyon korespondans estati. Diferans ranvèse PASS; payload de seksyon, base64 egzak, liy maksimòm 2268, parser PowerShell ak AST/compile Python PASS. Sous A/B, commit preparasyon 6634d1260aa929bab6f3ca0485fc1d74157ccb56, vektè, limit ak chemen rezilta/kadna orijinal rete fiks. Pa gen egzekisyon WSL, luac oswa benchmark; kadna absan. RAM lib nan dènye mezi 547036 KiB, anba 1572864 KiB. Otorizasyon rete disponib. Sèl V002 ka lanse lè preflight resous pase.
