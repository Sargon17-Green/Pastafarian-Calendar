# Stage20/DISCOVERY10 qəbul qeydi — 2026-12-09

PROJECT_ID=PC-BRANCH-RUST-AZERBAIJANI
REGRESSION_SHA=f3e041d03911a8861afcc24b02344bd89d55f074
TESTED_CANDIDATE_SHA=e7445b572c297684b868ff9a1db903bda3390efb
REGRESSION_CI=19/20_PASS_STAGE20_PRECOMPILE_FAILURE
STAGE20_CANDIDATE_CI=2/2_PASS
REGRESSION_ARTIFACTS=17/17_SHA256_CRC_PASS
REGRESSION_CRC=172/172
STAGE20_NATIVE=PASS
STAGE20_DIFFERENTIAL=PASS
STAGE20_STRICT_RED=CONFIRMED
HISTORICAL_ORIGINAL_RED=NOT_CLAIMED
STAGE20_CLOSURE=ACCEPTED
ACCEPTANCE_TRANSITION_CI=18/18_PASS
ACCEPTANCE_TRANSITION_SHA=7f6322c4acae2417b91f742f3a2e8fb0fbeda94f
ACCEPTANCE_TRANSITION_ARTIFACTS=17/17_SHA256_CRC_PASS
ACCEPTANCE_TRANSITION_CRC=181/181
ACCEPTANCE_TRANSITION_SHA256_MATCH=17/17
ACCEPTANCE_TRANSITION_NAMES_LOCK=PASS
STAGE21_PATCH10_CONTRACT=DEFINED_QA_ONLY_NO_CODE

## Namizəd və sələf sübutları

f3e041d03911a8861afcc24b02344bd89d55f074 üzrə 20 avtomatik icra tamamlandı; 19 uğurlu, yalnız Stage20 ilk Cargo çağırışında kilid olmadığına görə dayandı. Run48369377723/job148537080376/artifact16317630275 932 bayt, SHA256 082b05318420ac14c6add68d7e75c383500b6cee6fec4e218933c82ace963edc, CRC5/5; exit101, stdout boş, Native NOT_RUN. Bu RED sübutu deyil. Düzəliş yalnız ilk all-targets çağırışında --locked parametrini götürür; sonrakı strict RED --locked saxlanılır. Rust mənbələri, testlər, Cargo.toml və oracle dəyişmir.

Düzəliş e7445b572c297684b868ff9a1db903bda3390efb üzrə 2/2 avtomatik icra uğurlu: adlar 48389883380 və Stage20 48389883309/job148610451808/artifact16329446489. Faktiki 261480 bayt, SHA256 c4ded3f7a144a7e095c6f103a88190814115913ce59932dfb2c25541ba71a953, CRC11/11, PROJECT_ID və SHA dəqiq, Rust/Cargo1.100.1, all-targets exit0, Python PASS, strict RED101 və DISCOVERY10_IN_PLACE_STIR_DIVERGENCE marker-i. 720 permutasiya, 4320 mövqe, 3600 fərq/720 bərabər, 720 fərqli fiziki massiv, altı sərhəd, atomiklik PASS. Stage19 sələf artefaktındakı faktiki 720 sıra və altı sərhəd ayrıca Python hesablaması ilə müstəqil təkrarlanıb.

Aşağıdakı sələf arxivlərinin hamısı f3e041d03911a8861afcc24b02344bd89d55f074-ə aiddir; faktiki ölçü, SHA256 və bütün CRC-lər uyğun; exit0 və müvafiq nəticə marker-ləri yoxlanılıb.

| Mərhələ | İcra | İş | Artefakt | Bayt | SHA256 | CRC |
|---|---|---|---|---:|---|---:|
| 2 | 48369377149 | 148537075807 | 16317580444 | 259870 | d2db2a68debe020072b6c96a5be58f1c4164c9126732e145590e1e19963221ff | 6/6 |
| 3 | 48369377173 | 148537074863 | 16317115838 | 259856 | b0119c0115fd553bad1d12ac60e223e2a993df27eb9b76f9b032967de0d65f95 | 6/6 |
| 4 | 48369377028 | 148537074173 | 16315671929 | 275894 | 621d22d309b15c3ed76ff25c65eeae25b76a9602ae8ed2d50be9157110e6bbcb | 21/21 |
| 5 | 48369377021 | 148537075341 | 16316156351 | 259951 | 2beb97484abb050c1dd022d5773bc25594e869e94b7927e80dd90160d6f70c81 | 6/6 |
| 6 | 48369377077 | 148537075426 | 16315888542 | 260327 | e02825d5fc84e6596946b63cd18c2c6a9f7ce44fd87fcfbcbe793b97d978a2c1 | 8/8 |
| 7 | 48369376852 | 148537072647 | 16316676517 | 260289 | 2b19cf120b9be98d4256b91cc8069e42d9514e1dd5e096209a44991b58c509e0 | 8/8 |
| 8 | 48369376872 | 148537075071 | 16315559458 | 260789 | b64aa0a3aba1b14667ff078631f43475d76841ca850e56af797c75303e6ca85b | 10/10 |
| 9 | 48369377035 | 148537073634 | 16316741493 | 261005 | ca7c070878f79d4c4fc5d4781a9bee18f42cf7f4d9225129ddc3a6a043f4d760 | 11/11 |
| 10 | 48369377022 | 148537075126 | 16315529864 | 262008 | 42128cadb2ea6661e31b934e4a9196dac65046e3909a60f57cdd983b14152a4e | 14/14 |
| 11 | 48369376996 | 148537074558 | 16317565394 | 262304 | 0490b6421ceffb83fbe622343c447cf860698139c2dece63e9576c3645eaa808 | 16/16 |
| 12 | 48369377223 | 148537076469 | 16315836554 | 21947 | d1113b217fe6a7ce36ba30d1584df8b22470142092b65cc5c534129055209eed | 11/11 |
| 13 | 48369377117 | 148537075880 | 16317041052 | 21169 | c803675f8e7cb72b4a010425e86238276be2adc06475b46b5698fe9e30238def | 11/11 |
| 14 | 48369376931 | 148537074069 | 16315494890 | 2541 | 8f66c7710a21634249510a24e1dda568af0221097eb93f743762f90db8fdbeb4 | 9/9 |
| 15 | 48369376949 | 148537073643 | 16315693786 | 1817 | 6ebbda92214a9869343e5c937ea305c38de1dd1a6852bee174d0063d8c10522f | 7/7 |
| 16 | 48369376997 | 148537072738 | 16317050776 | 5813 | 4c07846e5db4dbc7262cccec9f636384841e74a194c774f5a0edb58e98cc3f93 | 7/7 |
| 18 | 48369376873 | 148537073025 | 16318115065 | 261194 | 3216a7c3715c08a9a05968c100a828a846f6f861deeab289fe60e89b73e43389 | 10/10 |
| 19 | 48369377034 | 148537076037 | 16316671465 | 261436 | 828a593774b159817433be37e3d2e59663688b8b7ca1fff43c3c114a5cfa5d57 | 11/11 |

Stage01 run48369376956/job148537073942 log-ları Native uğurlu; ayrıca ZIP yoxdur. Adlar run48369377144 uğurlu. Stage17 ayrıca rekonstruksiya workflow-u namizəd push-ında başlamayıb; all-targets daxilində testlər uğurlu, ayrıca keçid CI-si tələb olunur.

## Keçid

Namizəd sübutu əsasında Stage20 qəbul metadata-sı 20/20 yazılır; keçid 17 workflow, Stage04 vəziyyət yoxlayıcısı, mərhələ metadata-sı və auditdən ibarətdir. Stage04 test sayı 38-dən 41-ə eyni commit-də uyğunlaşdırılır. Stage20 qəbul qapısı dəqiq sınaqdan keçmiş SHA-ya qarşı src/tests/Cargo/oracle dəyişməzliyini tələb edir; Stage19 mənbə kilidi saxlanılır. Keçid CI-si tamamlanana qədər yekun canlı qəbul bağlanmış sayılmır. Stage21/PATCH10, post-stir12, orderAt46, istehsal giriş nöqtəsi, main/merge/release əhatə xaricindədir.


## Yekun canlı keçid yoxlaması — 2026-12-09

Canlı budaq HEAD-i `7f6322c4acae2417b91f742f3a2e8fb0fbeda94f`, sələf `e7445b572c297684b868ff9a1db903bda3390efb`. Eyni HEAD üçün `fetch_commit_workflow_runs` nəticəsində 17 mərhələ workflow-u və ayrıca Canonical Names Lock olmaqla 18/18 icra `completed/success` oldu. Hər 18 job və bütün addımlar `completed/success` idi. Bütün 17 mərhələ artefaktı endirildi; hər birinin faktiki ZIP SHA-256-sı Actions logundakı yükləmə digest-i ilə eynidir, `sha.txt`-də PROJECT_ID və SHA dəqiqdir, `exit.txt=0`, bütün ZIP üzvlərinin CRC-si düzgündür. Ümumi ölçü 2,948,485 bayt, CRC 181/181.

| Mərhələ | Run | Job | Artefakt | Bayt | SHA-256 | CRC |
|---:|---:|---:|---:|---:|---|---:|
| 04 | 48391161865 | 148615068546 | 16328409183 | 275933 | e9d40d1d022f47b4d1a81c2f8fe52e9afda7098342a561d94cb2507dd9359cb3 | 21/21 |
| 05 | 48391161720 | 148615066837 | 16327667186 | 259867 | 304bf14d36760781338e39fdb26aa9ae26b1458bc1486cfa9bc185c8ce2f7c9e | 6/6 |
| 06 | 48391162042 | 148615068247 | 16327487136 | 260379 | 5b361c82a4a8963a1926b70617dac6de8718e8078b75ed5b9f2ed407f32804f1 | 8/8 |
| 07 | 48391161849 | 148615067145 | 16329348104 | 260289 | 221f3cffaf8f64703f1565311ea5cce405f955eceb9b0a51928b92e841b83211 | 8/8 |
| 08 | 48391161762 | 148615067365 | 16328733829 | 260800 | 5d3367d995d92cf34a732406ebbf499bc904283a69d2469b13ff087ee148b946 | 10/10 |
| 09 | 48391161931 | 148615068486 | 16327782667 | 260984 | 5e88f0588b7b328d9cc2de6976771ed1287cdfee7c41d7b26666a084423e76cd | 11/11 |
| 10 | 48391161608 | 148615067860 | 16328394067 | 261934 | d00e5f293463f149e46777fd608700ac98332fc4d2f15b6bccc2e2d522f02365 | 14/14 |
| 11 | 48391161680 | 148615066120 | 16328976821 | 262314 | 176de5dd0359d12b1532752273f01ec4899dae46b941e439c88767bb95b37cf2 | 16/16 |
| 12 | 48391161679 | 148615067340 | 16329173271 | 21947 | 89b52a1bd4afcd9179e6d550d8df17c7e5b0376fa8d9940bd23e320858abfbd9 | 11/11 |
| 13 | 48391161511 | 148615066648 | 16328141906 | 21167 | f1bc2538bbd1a9d1e7a560fdd1aae8207525d722017f2477d41dee43b3b3fcb4 | 11/11 |
| 14 | 48391161623 | 148615066147 | 16329112946 | 2543 | 7545a73b6a9460a52dcda1553378add15077c423b15a606955ea7667cf814e5f | 9/9 |
| 15 | 48391162180 | 148615068801 | 16329193146 | 1817 | 0f132e931f909e5d393202cdeb07015cd919195d6d50eb112e1625a8d13f03ec | 7/7 |
| 16 | 48391161793 | 148615066874 | 16328012425 | 5813 | a4d9f0e55aaf33ed7ffbf19f52bdeb073c57fc840e0e6820fa387e7e3bb8c20e | 7/7 |
| 17 | 48391161690 | 148615066741 | 16328691650 | 8614 | 732d2cf8f196de578c41ce2203dd6a07a2d41ebcc278ebec8caf6f7458289eac | 10/10 |
| 18 | 48391161696 | 148615066758 | 16328741583 | 261238 | 869116a14e8189c50ac3634be1338ce64a99fafb9c1068f37339fbe263afee51 | 10/10 |
| 19 | 48391162099 | 148615068785 | 16329837558 | 261362 | 244b11c8f1aaee41bdb6308b2c7795de8a222d991ceef4583edde6d0cc7507c2 | 11/11 |
| 20 | 48391161563 | 148615066471 | 16328227281 | 261484 | bac3b5c26a0619c943ac3912ee3154d90e29e71d1c9905c5e79ddbb67cff4dca | 11/11 |

Canonical Names Lock: run `48391161746`, job `148615068384`, head SHA eyni `7f6322c4acae2417b91f742f3a2e8fb0fbeda94f`, canonical-name yoxlaması uğurlu; ayrıca artefakt nəzərdə tutulmur.

Əsas qəbul nəticələri:
- Stage04: Native `exit=0`; TSV/provenance/callability/substitution testləri müvafiq olaraq 6/6, 16/16, 19/19, 5/5; bütöv sübut ardıcıllığı 41/41. Əvvəlki açıq qəbul qərarı saxlanır; tarixi pre-Stage03 Rust RED yenə `NOT_PROVEN`-dur.
- Stage17: 720 sıra, 719 dəyişmiş sıra, 1 rədd edilmiş sıra, 720 düzəldilmiş nəticə; strict RED exit 101.
- Stage18: 720 sıra, 714 fərq, 6 bərabərlik; Native və oracle PASS, strict RED exit 101.
- Stage19: 720 alias, 4,320 mövqe, 2,160 aktiv/2,160 sıfır tökmə; 714 fərq/6 bərabərlik; Native və differential PASS.
- Stage20: 720 permutasiya, 4,320 mövqe, 3,600 fərq/720 bərabərlik, 720 unikal fiziki massiv, 6 sərhəd girişi; Python oracle PASS. Strict RED exit 101 və `DISCOVERY10_IN_PLACE_STIR_DIVERGENCE` marker-i təsdiqlənib. Tarixi original Rust RED iddia edilmir.

Nəticə: Stage20-nin `ACCEPTED` qərarı yeni SHA üzrə 18/18 CI, 17/17 artefakt və Names Lock ilə canlı təsdiqləndi. `DEVELOPMENT_STAGE.md` dəyişdirilməyib: `CURRENT_STAGE=20`, `LAST_COMPLETED_STAGE=20`, `EXPECTED_REPOSITORY_STATE=DISCOVERY10_STAGE20_ACCEPTED_READY_STAGE21`. Mənbə, testlər, Cargo kilidi, main, merge, release və istehsal giriş nöqtəsi dəyişməyib. Stage21 üçün yalnız aşağıdakı QA-məhdud müqavilə yaradılıb; Stage21 kodu hələ yoxdur.
