# Stage24 / DISCOVERY12 — sabit ID üzrə növbəti kasa seçimi

PROJECT_ID=PC-BRANCH-RUST-AZERBAIJANI
STAGE24_BASE=2c99185990b9cbe72c51c900a34e51f46b161e32
STAGE24_SCOPE=FIXED_ID_NEXT_BOWL
STAGE24_CLOSURE=ACCEPTED
STAGE24_IMPLEMENTED=YES
STAGE24_EXPECTED_RED=EXPECTED
STAGE24_INITIAL_CI_RUN=48743163071
STAGE24_INITIAL_CI_RESULT=FAIL_RUSTFMT_ONLY
STAGE24_INITIAL_CI_NATIVE=NOT_RUN
STAGE24_FORMAT_RUN_2=48743775722
STAGE24_FORMAT_RUN_2_RESULT=FAIL_QA_TEST_RUSTFMT_ONLY
STAGE24_FORMAT_RUN_3=48744075735
STAGE24_FORMAT_RUN_3_RESULT=FAIL_QA_TEST_RUSTFMT_ONLY
STAGE24_QA_FORMAT_FIX_REVISION=4
STAGE22_ACCEPTANCE_RUN=48663590136
STAGE22_ACCEPTANCE_JOB=149570702046
STAGE22_ACCEPTANCE_ARTIFACT_ID=16464552679
STAGE22_ACCEPTANCE_ARTIFACT_BYTES=1208367
STAGE22_ACCEPTANCE_ARTIFACT_SHA256=05c848acab73ab5a476ad33c2bd2f48836df6d2460278543e69da2633783dff3
STAGE22_ACCEPTANCE_ZIP_CRC=11/11
STAGE23_FINAL_HEAD=60827c910907c4d388f650860ce3a0e195199901
STAGE23_FINAL_RUN=48750831525
STAGE23_FINAL_JOB=149865866555
STAGE23_FINAL_ARTIFACT_ID=16503656360
STAGE23_FINAL_ARTIFACT_BYTES=1243578
STAGE23_FINAL_ARTIFACT_SHA256=a6aac52de09708984378651e0dca3c2ff46525568649a5e98fc128f814f42fd1
STAGE23_FINAL_ZIP_CRC=16/16
STAGE23_FINAL_MANIFEST=15/15
STAGE24_FINAL_HEAD=b8bdd06f2474c1b8fa4f42359bbf0b51a2534a7f
STAGE24_FINAL_RUN=48752170929
STAGE24_FINAL_JOB=149870395834
STAGE24_FINAL_STATUS=completed
STAGE24_FINAL_CONCLUSION=success
STAGE24_FINAL_NAMES_LOCK_RUN=48752170932
STAGE24_FINAL_NAMES_LOCK_CONCLUSION=success
STAGE24_FINAL_ARTIFACT_ID=16503996218
STAGE24_FINAL_ARTIFACT_BYTES=1609740
STAGE24_FINAL_ARTIFACT_SHA256=e9132c129f53c8fafa012b641c4884bb430d2e719543fd252bac1e578b1dadf0
STAGE24_FINAL_ZIP_CRC=24/24
STAGE24_FINAL_MANIFEST=23/23
STAGE24_FINAL_TOOLCHAIN=rustc-1.100.1,cargo-1.100.1
STAGE24_FINAL_SOURCE_LOCK=PASS
STAGE24_FINAL_FORMAT=PASS
STAGE24_FINAL_PRIOR_RUST_TESTS=PASS
STAGE24_FINAL_STAGE22_BASELINE=PASS
STAGE24_FINAL_STAGE22_STRICT_RED=CONFIRMED_EXIT101
STAGE24_FINAL_STAGE23_REGRESSION=PASS
STAGE24_FINAL_STAGE23_ORACLE=PASS_ROWS720_POST_STIRS8640_NEXT_BOWL4320_DIVERGENCE718_EQUAL2
STAGE24_FINAL_LEGACY_MAPPING=PASS_IDS6
STAGE24_FINAL_MATRIX=PASS_ROWS720_QUERIES4320_DIVERGENCE3456_EQUAL864
STAGE24_FINAL_LIFECYCLE=PASS_CASES5
STAGE24_FINAL_STRICT_RED=CONFIRMED
STAGE24_FINAL_STRICT_RED_EXIT=101
STAGE24_FINAL_STRICT_RED_WITNESS=rank2_query6_expected5_actual1
STAGE24_FINAL_NATIVE=PASS
STAGE24_FINAL_CLOSURE=ACCEPTED
STAGE24_STRICT_RED_MARKER=DISCOVERY12_FIXED_NEXT_BOWL_DIVERGENCE
STAGE24_MATRIX_TARGET=720_RANKS_4320_QUERIES
STAGE24_EXPECTED_DIVERGENCE=3456
STAGE24_EXPECTED_EQUAL=864
STAGE23_CLOSURE=ACCEPTED
PATCH12_IMPLEMENTED=NO
PRODUCTION_ENTRYPOINT=UNCHANGED
MAIN_MERGE_RELEASE=NONE

Fərziyyə:
Köhnə next-bowl komponenti kasa ID-sinin sabit ardıcıl qaydasından istifadə edir: 1→2, 2→3, 3→4, 4→5, 5→6, 6→1. Bu funksiya order_at_46_latch sırasını nəzərə almır.

Aşkarlanma müqaviləsi:
Stage23 PATCH11 əvvəlcə 46-cı damcı sırasını latch edir. DISCOVERY12 sorğu yolu həmin predecessor-u yoxlayır və latch sırasını diaqnostik izə yazır, lakin növbəti ID-ni qəsdən köhnə sabit qayda ilə seçir. Beləliklə, yanlış legacy komponent faktiki sorğu yoluna qoşulur; PATCH12 düzəlişi bu mərhələyə daxil edilmir.

Müstəqil oracle:
Düzgün növbəti kasa sorğu ID-sinin order_at_46_latch daxilindəki mövqeyindən və dairəvi növbəti elementdən hesablanır. Oracle Rust testində ayrıca hesablanır; production funksiyası oracle-dan istifadə etmir. 720 permutasiya və 6 sorğu ID-si üzrə 4320 cüt yoxlanılır. Müqavilə 3456 fərq və 864 uyğunluq gözləyir.

Sabit gözlənilən RED:
Rank 2 üçün latch sırası [1,2,3,4,6,5]-dir. Sorğu ID-si 6 olduqda köhnə sabit funksiya 1 qaytarır, latch sırasının dairəvi successor-u isə 5-dir. Strict-red testi DISCOVERY12_FIXED_NEXT_BOWL_DIVERGENCE marker-i ilə exit 101 verməlidir.

Əlavə yoxlamalar:
- 1..=6 ID xəritələnməsi;
- predecessor latch və müşahidələrinin dəyişməzliyi;
- etibarsız ID-lər, latch-in olmaması, pozulmuş predecessor müşahidəsi və təkrar çağırış zamanı atomik rədd;
- Stage21/22/23 regresiyalarının yaşıl qalması;
- format, mənbə SHA, ZIP CRC və manifest yoxlamaları.

2026-12-11 | Faktiki uğursuzluqların səbəbi və dəqiq düzəlişlər:
- Run 48744682716/job 149845228257: Stage22 bazası PASS; Stage23 Native testləri və oracle hesablaması PASS idi, lakin workflow marker axtarışında LATCHES=720 sahəsini nəzərə almırdı. Yalnız dəqiq grep sətri düzəldildi; commit 8cde44b34260de2f90b1504c0c032fa3b037d3e8.
- Run 48750189806/job 149863710000: Stage23 regressiyası PASS; Stage24 testinin predecessor qurucusu observe_snapshot_stir üçün səhv tipli arqumentlər və Vec girişləri verirdi. Stage23-də işləyən kanonik [2,3,5,7,11] daşları, [11,23,37,53,71,97] kasaları və BigInt gün arqumentləri tətbiq edildi; commit cfda099f1f244b01f67f5534288b3f3cf5037686.
- Run 48750498513/job 149864754601: Stage24 formatı, əvvəlki Rust hədəfləri, Stage22 və Stage23 regresiyaları PASS; Stage24 matrisi 720/4320, fərq 3456, bərabərlik 864; gözlənilən strict RED marker və exit101 də mövcud idi. Workflow test adını və FAILED sözünü eyni sətirdə axtarırdı, halbuki libtest onları ayrı sətirlərdə verir. İki ayrıca dəqiq grep ilə düzəldildi; commit 60827c910907c4d388f650860ce3a0e195199901.

Qəbul qərarı:
Stage24/DISCOVERY12 QA-only əhatəsində qəbul edildi. Dəqiq HEAD 60827c910907c4d388f650860ce3a0e195199901 üzrə run 48750831519/job 149865866298 completed/success; Names Lock run 48750831509 success. Rust/Cargo 1.100.1, source lock, format, əvvəlki Rust all-targets, Stage22 baseline və strict RED, Stage23 latch regresiyası və müstəqil oracle, Stage24 sabit-ID xəritəsi, 720×6 ölçmə matrisi, lifecycle guard-ları və strict RED exit101 hamısı sübut edildi. Stage24 artefaktının SHA256 və ZIP CRC/manifest göstəriciləri yuxarıdakı sahələrdə ayrıca qeydə alınıb. Stage23 ayrıca run 48750831525/job 149865866555 də həmin HEAD-də success; artefaktı müstəqil SHA/CRC/manifest yoxlamasından keçib. Stage22-nin əvvəlki qəbul artefaktı da ayrıca yoxlanılıb.
Stage24 yalnız QA-only qəbuludur: PATCH12 düzəlişi hələ tətbiq edilməyib, istehsal giriş nöqtəsi dəyişməyib, main/merge/release yoxdur. Qəbul vəziyyəti yeni HEAD-də avtomatik CI ilə yenidən yoxlanmalıdır; heç bir workflow əl ilə dispatch edilməyib.

Məhdudiyyətlər:
Bu qəbul Stage24 DISCOVERY12-nin QA sübutlarına aiddir; istehsal inteqrasiyası və PATCH12 düzəlişi daxil deyil. Main, merge və release edilməyib.

Növbəti addım:
[2026-12-11 | QƏBUL HEAD-İNDƏ SON YENİDƏN YOXLAMA]
STAGE24_ACCEPTANCE_HEAD=b8bdd06f2474c1b8fa4f42359bbf0b51a2534a7f
STAGE24_ACCEPTANCE_RUN=48752170929
STAGE24_ACCEPTANCE_JOB=149870395834
STAGE24_ACCEPTANCE_ARTIFACT_ID=16503996218
STAGE24_ACCEPTANCE_ARTIFACT_BYTES=1609740
STAGE24_ACCEPTANCE_ARTIFACT_SHA256=e9132c129f53c8fafa012b641c4884bb430d2e719543fd252bac1e578b1dadf0
STAGE24_ACCEPTANCE_ZIP_CRC=24/24
STAGE24_ACCEPTANCE_MANIFEST=23/23
STAGE24_ACCEPTANCE_RESULT=STAGE24_NATIVE_PASS;MATRIX_PASS;STRICT_RED_CONFIRMED_EXIT101;CLOSURE_ACCEPTED;PATCH12_NOT_IMPLEMENTED;PRODUCTION_ENTRYPOINT_UNCHANGED
STAGE23_RECHECK_HEAD=b8bdd06f2474c1b8fa4f42359bbf0b51a2534a7f
STAGE23_RECHECK=PASS (Stage24 acceptance run 48752170929, artifact stage23-result.txt)
NAMES_LOCK_FINAL_RUN=48752170932
NAMES_LOCK_FINAL_JOB=149870396162
NAMES_LOCK_FINAL=PASS
STAGE16_FINAL_RUN=48752170917
STAGE16_FINAL_JOB=149870396068
STAGE16_FINAL=PASS
STAGE04_FINAL_HEAD=b8bdd06f2474c1b8fa4f42359bbf0b51a2534a7f
STAGE04_FINAL_RUN=48752171009
STAGE04_FINAL_JOB=149870396335
STAGE04_FINAL_ARTIFACT_ID=16504476521
STAGE04_FINAL_ARTIFACT_BYTES=387212
STAGE04_FINAL_ARTIFACT_SHA256=57c10860ce78c8ecf43478c3ee6f8ce41ca3d117e36ffdfff9aadcc0837a2ac6
STAGE04_FINAL_ZIP_CRC=PASS_21_ENTRIES
STAGE04_FINAL_CANDIDATE=closure_candidate_true;validated_original_rust_tsv_rows_15;validated_reconstructed_native_observed_rows_128;historical_pre_stage03_rust_red_not_proven
STAGE04_FINAL_RESULT=WHOLE_STAGE_EVIDENCE_CONSISTENCY_PASS;CLOSURE_ACCEPTED
STAGE04_WORKFLOW_FIX=46_TO_49_SELF_TEST_COUNT;commit_b8bdd06f2474c1b8fa4f42359bbf0b51a2534a7f
Növbəti addım:
Stage25/PATCH12-ni açın. Köhnə oldNextBowlFixedName(id) yalnız diaqnostik saxlanmalıdır; nəticəni orderAt46Latch daxilində queriedId mövqeyinin dairəvi successor-u müəyyən etməlidir. 720×6 tam matris, 4320/4320 düzgün nəticə, diaqnostik köhnə xəritə, lifecycle/atomicity və Stage22–24 regresiyaları tələb olunur. İstehsal giriş nöqtəsinə, main, merge və release-ə toxunmayın.
