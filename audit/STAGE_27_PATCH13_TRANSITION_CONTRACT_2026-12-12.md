# Stage27/PATCH13 — keçid müqaviləsi və qəbul qapısı

PROJECT_ID=PC-BRANCH-RUST-AZERBAIJANI
STAGE27_NUMBER=27
STAGE27_KIND=PATCH13
STAGE27_SCOPE=QA_ONLY_CANONICAL_SHORT_RING
STAGE27_TRANSITION_BASE=bd780caaed8c11d97619d166e9655901cf5082c2
STAGE26_ACCEPTED_HEAD=f8d48491d92d8f0fe932eba6b336ce650cd3cf80
STAGE27_TESTED_HEAD=ecb8071ac4603a5a0fe1c216f8a61909f0faaca2
OWNER_DECISION_ID=12
STAGE27_TRANSITION_STATUS=PREPARED_NOT_RUN
STAGE27_CLOSURE=NOT_ACCEPTED
PATCH13_IMPLEMENTED=NO
WIDE_SELECTION_MODIFIED=NO
PRODUCTION_ENTRYPOINT=UNCHANGED

## Müqavilə

Sahib qərarı 12 normativ deterministik first/step halqasını və təqvim nəticələrini saxlayır; tam uniformluq şərti ləğv edilib, qərəz gizlədilmir. Qərar 11 zəruri QA-ya, qərar 13 yoxlanmış qəbuldan sonra ardıcıl keçidə icazə verir. Yeni seed, yeni namizəd, geniş yol, əsas giriş nöqtəsi, main, merge və nəşr dəyişdirilmir.

M=2^127−1, 1≤N≤M, 1≤first≤M, step∈{−1,+1}. L=M−M mod N. first≤L olduqda (x,k)=(first,0); əks halda step=+1 üçün (1,M−first+1), step=−1 üçün (L,first−L). rank=1+(x−1) mod N. Nəticə üçlüyünün hər komponenti dəqiqdir; k u128 saxlanır. İlk qəbuldan əvvəl bütün qiymətlər rədd olunan L+1..M intervalındadır; k≤M−L, aralıq daşması yoxdur. N=1 və N=M üçün k=0. Qanunsuz girişdə None; panik və səssiz daraltma yoxdur. İcra yeni halqa yaratmır. Tam uniformluq iddiası yoxdur: uniform first fərziyyəsində sabit istiqamətdə kənar rank q+r çəki, digər rank-lar q çəki alır. Faktiki tarixlərin ehtimal ölçüsü müəyyən edilməyib.

## Çağırış sahəsi və yan təsirlər

Dəqiq normativ istinad tests/support/normative_oracle.rs blob 8881f34deadecf43a2c897088b791f4892a160db: 396–435 AnswerStream və ask_bowl, 438–459 answer_at və choose_rank_short, 471–504 geniş yol və dispetçer. Qısa yol yalnız N≤M üçün; geniş yol N>M üçün eyni qalır. 12 çağırış (11 ayrı möhür): müsbət/mənfi darvaza boşluğu N=922, 5000-ci il, növbəti/əvvəlki il, kotlet sayı, bölgüsü və adları, ay sayı, uzunluqları, toxunması və adları. Sonrakı unrank və indeksləmə eyni rank almalıdır; dinamik ailə sayı N>M ola bilər, belə hallara qısa seçim tətbiq edilməməlidir. Normativ test istinadında offset usize və literal dövr var; çox böyük sintetik offset-lər üçün bu dövrü işlətmək təhlükəsiz deyil. u128 QA namizədi həmin dövrün riyazi semantikasını saxlayır; istinad faylı dəyişdirilmir.

src/lib.rs blob 062c31d94e12d71a29fe993f3c66f9d09a0325b7, 296–301: calendar_date_spaghetti hələ bootstrap_only xətası qaytarır. Buna görə bu mərhələni işlək istehsal təqviminin inteqrasiyası kimi təqdim etmək olmaz. Namizəd yalnız qa/stage27_canonical_ring daxilində saf funksiyadır; çağırış sahəsi yalnız istinadda müşahidə edilib, istehsal çağırışı, tam təqvim icrası və yeni geniş yol sınağı iddia edilmir. Bu məhdudiyyətlər növbəti mərhələlər üçün saxlanır.

## Qəbul qapıları

1. Dəqiq keçid valideyni, budaq, üç yeni fayl və mənbə ağaclarının dəyişməzliyi; Stage26 qəbul edilmiş HEAD-dən src, tests, Cargo.toml, Cargo.lock, DEVELOPMENT_STAGE.md, əvvəlki workflow-lar və adlar kilidi dəyişməz. Stage26 QA-da yalnız əvvəlki ayrıca Stage27 tədqiqat skriptinin əlavə edilməsi istisnadır, köhnə fayllar kilidlənir.
2. Stage26 namizəd və qəbul run/job/HEAD/attempt, orijinal ZIP SHA256/ölçü/CRC/manifest və strict RED101; Stage27 run48971854399/job150624236876/attempt1 və Names48971854329, dəqiq SHA. Stage27 ZIP 16615667578: 1579360 bayt, SHA256 05915d338b37ab55b5ee3fd333338d96384ff33e4031d26822e9eb7566962fe5, CRC12/12, manifest11/11, xam giriş/çıxış SHA, 178880/5974/9, 179142 literal, 4160 paylanma, 1197 böyük offset. Keçid yoxlayıcısı əvvəlki hesabatın markerini formal mərhələ qəbulu ilə qarışdırmır.
3. Yeni keçid CI yalnız sübutların təkrar bütövlük yoxlaması və regressiya kilidləridir. Eyni Native sınağı yenidən icra etmir; əvvəlki Native sübutu dəyişməz namizədə aiddir. Əvvəlki Stage23/24/25 köhnə qoruyucu xətaları tarixçədə qalır; bu qapı həmin run-ları PASS kimi işarələmir. Dəyişməz mənbəyə görə qəbul edilmiş regressiya sübutu qorunur, yeni workspace və ya tam təqvim PASS iddia edilmir.
4. Yeni keçid run/job və arxiv, dəqiq HEAD, manifest/CRC, Names Lock uğurlu olmalı, audit nəticəsi ayrıca oxunmalı və yalnız bundan sonra Stage27 qəbul metadata-sı (son tamamlanmış mərhələ=27) yazılmalıdır. Metadata dəyişəndə əvvəlki qoruyucuların successor rejimi ayrıca hazırlanmalı və yoxlanmalıdır; uğursuzluğu gizlətmək, skip-ci ilə qəbul elan etmək olmaz. Stage28 yalnız Stage27 tam təsdiqləndikdən sonra açılır.

Sübut: [Stage27 Native nəticəsi](STAGE_27_PATCH13_CANONICAL_RING_RESULT_2026-12-12.md); [Stage26 qəbul müqaviləsi](STAGE_26_DISCOVERY13_BIASED_MODULO_2026-12-11.md). Bu sənəd hazırlıqdır, yeni CI və ya qəbul nəticəsi deyil.
