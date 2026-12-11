# Stage24 / DISCOVERY12 — sabit ID üzrə növbəti kasa seçimi

PROJECT_ID=PC-BRANCH-RUST-AZERBAIJANI
STAGE24_BASE=2c99185990b9cbe72c51c900a34e51f46b161e32
STAGE24_SCOPE=FIXED_ID_NEXT_BOWL
STAGE24_CLOSURE=NOT_CLAIMED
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

Məhdudiyyətlər:
Bu, yalnız DISCOVERY12 QA namizədidir. İstehsal giriş nöqtəsi dəyişdirilmir. PATCH12 düzəlişi, main, merge və release yoxdur.

Növbəti addım:
Stage24 Native/CI sübutunu yoxlamaq; gözlənilən RED təsdiqləndikdən və bütün əvvəlki regresiyalar PASS olduqdan sonra Stage24 qəbulunu rəsmiləşdirmək.
