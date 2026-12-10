# Stage21/PATCH10 — QA-only tətbiq namizədi

PROJECT_ID=PC-BRANCH-RUST-AZERBAIJANI
BASE_HEAD=810fda9845c8cc0211fde4d321444baf324cadaa
BASE_ACCEPTED_SHA=7f6322c4acae2417b91f742f3a2e8fb0fbeda94f
STAGE21=PATCH10
STAGE21_SCOPE=QA_ONLY_SNAPSHOT_CORRECTION
STAGE21_IMPLEMENTED=YES
STAGE21_CLOSURE=ACCEPTED
PRODUCTION_ENTRYPOINT=OUT_OF_SCOPE
POST_STIR12=OUT_OF_SCOPE
ORDER_AT46=OUT_OF_SCOPE
STAGE22_AND_LATER=OUT_OF_SCOPE
MAIN_MERGE_RELEASE=OUT_OF_SCOPE

## Tətbiq

- Yeni src/patch10_snapshot_stir.rs modulu Stage20-dən ayrı QA-only yol yaradır.
- Altı mövqenin hamısı dəyişməz başlanğıc kasalarının nüsxəsindən hesablanır.
- Altı pending nəticəsi hazır olduqdan sonra fiziki after massivinə yazılır.
- Sələf qapıları PATCH08 dərəcə, DISCOVERY09 sabit-kasa müşahidəsi və PATCH09 alias/tökmə müşahidəsini yenidən yoxlayır.
- Stage21 marşrutu beş daşın və altı başlanğıc kasanın tam snapshotını kontekstdə bağlayır; handler həmin snapshotla öz girişlərini dəqiq tutuşdurur.
- Uğursuz çağırışda MonsterContext, əvvəlki müşahidələr, metriklər və giriş kasaları dəyişməz qalır.
- PATCH10 legacy_in_place_stir çağırmır; Stage20 funksiyası yalnız test müqayisəsi üçün istifadə olunur.

## Sınaq müqaviləsi

- 720 leksikoqrafik permutasiya, 4,320 mövqe və 720 fiziki son massiv.
- Stage20 ilə mövqe fərqləri [0,720,720,720,720,720]; cəmi 3,600 fərq və 720 bərabərlik.
- Xam mövqe nəticələrində 4,181 unikal tam ədəd.
- W=2^300 üçün altı sərhəd girişi; hər birində tökmələr, altı pending və fiziki son massiv.
- Natamam/təkrar sələflər, dəyişdirilmiş tökmələr, etibarsız alias, yanlış ordinal, uyğun olmayan D/i və təkrar tətbiq rədd edilir.
- Müstəqil Python oracle yalnız xam STAGE21_RAW və STAGE21_BOUNDARY sətirlərini oxuyur; Rust köməkçilərindən asılı deyil.

## Dəyişməz sərhədlər

src/discovery10_in_place_stir.rs, tests/stage20_discovery10_in_place_stir.rs, tools/stage20_discovery10_oracle.py, Stage19 faylları, Cargo.toml və Cargo.lock dəyişdirilmir. src/lib.rs-də yalnız PATCH10 modul qeydiyyatı, müşahidə sahəsi, tam giriş snapshot sahəsi və onların başlanğıc dəyərləri əlavə olunur. Stage20 workflow-u yeni Stage21 fayllarını Stage20 mənbə kilidindən ayrıca istisna edir; Stage20 sınaqları yenə bütün target-lərlə işləyir.

Bu sənəd Stage21/PATCH10 QA-only əhatəsinin qəbulunu qeydə alır. İstehsal dispatcher inteqrasiyası, main/merge/release və Stage22+ əhatəsi daxil deyil.

## CI icra qeydləri — 2026-12-10

- 4188d11: ilk Stage21/Stage20/Stage18/Stage04 yoxlamalarında Rust format fərqləri tapıldı; Native sınaqlara keçilmədi.
- e0f63df: sələf workflow mənbə kilidləri Stage21 fayllarını ayrıca istisna edəcək şəkildə uzadıldı. Stage21 format yoxlaması hələ iki format fərqi tapdı.
- 0238294: sələf və format qapıları keçdi. Rust 1.100.1 ilə ilk Cargo sınağı --locked səbəbindən exit 101 verdi: repoda əvvəlcədən Cargo.lock yoxdur. Artefakt run=48501493014, job=148996621204, artifact=16379854531, SHA-256=a2cd1ccbc249bf5ad58585054816f22c26bcd34220080aa2ebb6aa2d695b40d3. stdout.txt 0 bayt; heç bir Rust testi icra edilmədi.
- 1e2a92e: Stage21 workflow-un ilk Cargo çağırışından --locked çıxarıldı; Cargo mövcud CI qaydasına uyğun olaraq müvəqqəti lock yarada bilər. Bu düzəlişdən sonra Native nəticə hələ yoxdur.

Bu qeydlər əvvəlki uğursuz cəhdləri saxlayır. Onlar PASS kimi sayılmır; Stage21 qəbul edilməyib.

## Əlavə giriş bağlaması və əvvəlki CI sübutu — 2026-12-10

Stage21 run 48501952044, job 148998155642, commit 5e191fadbb569ba371ae2bdc2375439e21e2243a üzrə Native, format və Python oracle uğurlu oldu. Artefakt 16381920398, SHA-256=7e27b752a25304958ea572c05a41a5f3532cb8810775b592e101fa7a12791a8a. Eyni SHA üzrə Stage19 run 48501952101, Stage20 run 48501952109 və Stage18 run 48501952204 da uğurlu oldu.

Sonrakı müqavilə təftişi Stage09 müşahidəsinin tam altı B dəyərini saxlamadığını göstərdi. Buna görə yeni reviziyada Stage21 marşrutu tam S/B snapshotını kontekstdə bağlayır, handler həmin snapshotla öz girişlərini müqayisə edir və müşahidə S-ni də saxlayır. Bu gücləndirmə əvvəlki uğurlu run-dan sonra əlavə edildiyinə görə, 5e191 reviziyasının nəticələri yeni reviziyanın qəbul sübutu sayılmır; yeni SHA üzrə CI yenidən tamamlanmalıdır.

STAGE21_CLOSURE=ACCEPTED.

## Stage21/PATCH10 qəbul sübutu — 2026-12-10

STAGE21_CLOSURE=ACCEPTED
STAGE21_CODE_SHA=4db245c75fca4dbb893f9031ae67d78e7ccc2cca
STAGE21_RUN=48503224247
STAGE21_JOB=149002493314
STAGE21_ARTIFACT=16381260842
STAGE21_ARTIFACT_SHA256=cf3534a4943f01a8806855657be0755d83c5e85dd974d49032649290982eac80
STAGE21_NATIVE=PASS
STAGE21_DIFFERENTIAL=PASS
STAGE21_ATOMICITY=PASS
STAGE21_RAW_ROWS=720
STAGE21_BOUNDARY_ROWS=6
STAGE21_VALUES=4320
STAGE21_STAGE20_DIFFERENCES=3600
STAGE21_STAGE20_EQUAL=720
STAGE21_UNIQUE_RAW=4181

STAGE20_RUN=48503224262
STAGE20_JOB=149002493051
STAGE20_ARTIFACT=16382645016
STAGE20_ARTIFACT_SHA256=36567494d98aafdf10b45bf47dcfa462063a389fd497c6d25fdbe060621e4fea
STAGE20_STRICT_RED_EXIT=101
STAGE20_STRICT_RED_MARKER=DISCOVERY10_IN_PLACE_STIR_DIVERGENCE

STAGE19_RUN=48503224044
STAGE19_JOB=149002492432
STAGE19_ARTIFACT=16382385892
STAGE19_ARTIFACT_SHA256=8b4aaa26139c95a9e18d76ad5fd57c1bc4fed1a2599b49e9fe73bde35501b5a0
STAGE19_PYTHON=PASS
STAGE18_LEGACY_RED=RETAINED

STAGE18_RUN=48503224296
STAGE18_JOB=149002493242
STAGE18_CI=PASS
STAGE04_RUN=48503224158
STAGE04_JOB=149002492509
STAGE04_CI=PASS

Stage21 qəbulundan sonra layihə əhatəsi bağlanır. Stage22 və sonrakı mərhələlər yalnız ayrıca sahib qərarı və yeni əhatə ilə mümkündür. İstehsal dispatcher inteqrasiyası, main, merge və release edilməyib.

## Stage04 çarpaz-mərhələ yoxlayıcısı — 2026-12-10

Stage04-ün fail-closed bütöv-mərhələ sübut yoxlayıcısı Stage21/PATCH10 qəbul edilmiş vəziyyətini dəstəkləyəcək şəkildə genişləndirildi. Stage21 auditində ACCEPTED markerini ayrıca tələb edir; yanlış Stage21 vəziyyətləri üçün əlavə self-testlər mövcuddur. Bu, Stage04 istehsal kodunu və Stage21 mənbə davranışını dəyişmir.

Stage21 workflow-un mənbə kilidi Stage04-ün bu governance yoxlayıcısını ayrıca istisna edir; onun öz Stage04 workflow-u isə dəyişdirilmiş checker-in 43 self-testini və bütöv-mərhələ sübutunu ayrıca icra edir.

Stage21 workflow mənbə kilidində Stage04 governance aləti üçün əlavə edilmiş pathspec sətrinin YAML run blokundakı girintisi düzəldildi. Əvvəlki cəhd workflow parser mərhələsində job yaratmadı; bu nəticə Native PASS sayılmır.
