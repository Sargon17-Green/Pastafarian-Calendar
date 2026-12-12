# Stage29 · PATCH14 üçün giriş sahəsi və resurs müqaviləsi

PROJECT_ID=PC-BRANCH-RUST-AZERBAIJANI
STAGE28_CLOSURE=ACCEPTED
STAGE29_BASE=6aaf03644715e20f5450d2618afe81977783b6bc
STAGE29_KIND=PATCH14
STAGE29_SCOPE=ANALYSIS_ONLY
STAGE29_CLOSURE=NOT_ACCEPTED
STAGE29_NATIVE=NOT_RUN
PATCH14_IMPLEMENTED=NO
WIDE_SELECTION_MODIFIED=NO
PRODUCTION_ENTRYPOINT=UNCHANGED
MAIN_MERGE_RELEASE=NOT_PERFORMED

## Əhatə

[Stage28 sübutu](STAGE_28_DISCOVERY14_ACCEPTANCE_2026-12-12.md) və həmin sənədin adlar kilidi 48989356677, iş 150680069582 yoxlanıb. Qərar 13 ilə mərhələ açıldı. Qərar 11 üzrə texniki təhlil aparılır. Qərar 12 və sahibin geniş seçimi dəyişməmək göstərişi avtomatik tətbiqi məhdudlaşdırır.

İlkin 06-implementation-prompt.md sənədinin 770–788, 983–984, 2219–2261, 4053–4079-cu sətirlərində dispetçer və geniş yol müəyyən edilir. Xüsusi məzmun məsələsi 32 geniş şahiddə ayrıca QA dispetçerinin əvvəlki None əvəzinə normativ dərəcəni qaytarmasına icazə verilib-verilməməsidir. Stage26 funksiyasının N>M məhdudiyyəti var. Stage28-də 10 dərəcə M-dən də böyükdür. N-i daraltmaq, həmin funksiyanı dəyişmək və ya mövcud istinadı yeni tətbiq kimi saymaq olmaz. Tövsiyə yalnız ayrıca Rust QA paketində dəqiq BigUint dispetçeridir. İstehsal, oracle, seed və mövcud təqvim nəticələri dəyişmir.

## Hesablanan sərhədlər

İstinad tests/support/normative_oracle.rs faylının 461–505, 551–584, 1028–1095 və 1226–1249-cu sətirləridir. [Yoxlayıcı](../tools/stage29_resource_audit.py) yalnız ölçüləri və kiçik sintetik halqalardakı məsafələri hesablayır. [Tam nəticənin](STAGE_29_PATCH14_RESOURCE_COUNTS.json) SHA256 dəyəri 1149a1d815f79846b45d131ceb27ad2ea227e77fd5dc098d9a510ecc1a98c2ed.

* M=2^127−1. 47 addan təkrarsız K adın seçilməsi üçün N=47!/(47−K)! olur. K=3..24 qısa sahədədir. K=25..47 geniş sahədədir, bunların 22-si u128 həddini aşır.
* K=26 üçün N=5062017463721299103805127922024448000000. first=1, step=−1 verdikdə iki rəqəm 0 və M−1-dir. W=1+(M−1)M, S=M², L=S−S mod N. W−L=3330466264504608952828161368609574092803, yəni 132 bit. Hər əvvəlki qiymət L-dən böyükdür. Literal dövrü işə salmaq resurs həddini pozardı. Bu sınaq girişinin konkret tarixdən yarandığı iddia edilmir.
* 252..5778 gün, 3..47 ay, ayda 4..123 gün üçün 127077 mümkün (gün, ay sayı) cütündə kompozisiyaların sayı sürüşən cəm və daxilolma-çıxılma ilə ayrı hesablandı. 29869 halda bir, 71738 halda iki, 25470 halda üç M əsaslı rəqəm lazımdır. Ən böyük say 316 bitdir. Tarixlərin ehtimal paylanması barədə nəticə çıxarılmır.
* Toxunma ailəsi üçün 47 ayın hərəsində 122 gün olduqda ilk 47 açılışı və son 47 bağlanışı sabit ardıcıllıqda saxlamaq mümkündür. Ortada hər aydan 120 gün qalır. Yalnız bu altailədə (47·120)!/(120!)^47 ardıcıllıq var. Bu say ən azı 245 M əsaslı rəqəm tələb edir. Bütün girişlər üçün 47^5778 yuxarı sərhədi 253 rəqəmə sığır. Tam ailə yaradılmadı.
* İki, üç və dörd rəqəmli kiçik modellərdə 221708 giriş üzrə 2793823 literal addım sayıldı. 44030 girişdə imtina, o cümlədən 22390 müsbət sarılma var. Ən böyük məsafə 457-dir. Bu nəticələr Rust Native və ya PATCH14 qəbulu deyil.

## Təklif edilən qəbul meyarları

1. N=0 rədd edilir. 1≤N≤M üçün əvvəlki qısa yolun ilk qiyməti, u128 imtina sayı və dərəcə eyni qalır. N>M üçün yalnız ayrıca icazəli QA yolunda k minimal müsbət tam ədəd seçilir ki, S=M^k≥N olsun. Cəmi k ardıcıl rəqəm eyni first və step ilə aşağı çəkidən başlayır. Rəddetmədə yeni rəqəm və ya seed alınmır.
2. W∈1..S, L=⌊S/N⌋N. W≤L üçün sıfır addım. W>L üçün müsbət istiqamətdə S−W+1 addımdan sonra 1, mənfi istiqamətdə W−L addımdan sonra L qəbul edilir. Hər iki halda bütün əvvəlki qiymətlər L+1..S intervalındadır. Bu, eyni halqanın riyazi məsafəsidir. Dərəcə 1+((qəbul edilən qiymət−1) mod N) olmalıdır. Yeni tətbiqdə bu qısaltma yalnız müstəqil ekvivalentlik sübutundan sonra istifadə edilə bilər. Bərabər ehtimal iddiası yoxdur.
3. Stage28-in bütün 48 şahidi, ayrıca RED101-in qorunması və eyni girişin yeni dispetçerdə düzgün dərəcə verməsi. N=M, M+1, u128::MAX, 2^128, M²−1, M², M²+1, M³, 47P26 və yuxarıdakı böyük ailələr yoxlanmalıdır. Sərhədlərdə dərəcə, tam k, hər iki istiqamət, ilk qəbul, dəqiq imtina sayı, rəqəmlərin sayı və daşmasız hesab ayrı ölçülür. Yalnız əvvəlcədən məhdudlaşdırılan hallarda literal istinad işlədilir.
4. İstinad, tarixi QA, giriş nöqtəsi və ad kilidləri saxlanır. Rust 1.100.1, bir iş axını, ən çox 3 GiB virtual yaddaş, komanda və iş vaxt limitləri, bağlı asılılıqlar, dəqiq HEAD, jurnallar, xam nəticələr, müstəqil oracle, ZIP və mənfi nəzarətlər tələb olunur. Qəbul ağacı ayrıca yoxlanılır. Stage30 hələ açılmayıb.
