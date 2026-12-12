# Stage29 · PATCH14 ayrıca geniş seçim namizədi (2026-12-12)

PROJECT_ID=PC-BRANCH-RUST-AZERBAIJANI
BASE=276a114e85caee8a16092642bd1da89acb629492
STAGE29_SCOPE=ISOLATED_QA_ONLY
STAGE29_CLOSURE=NOT_ACCEPTED
STAGE29_NATIVE=NOT_RUN_AT_COMMIT
PRODUCTION_ENTRYPOINT=UNCHANGED
MAIN_MERGE_RELEASE=NOT_PERFORMED

Sahib A seçimini təsdiqlədi: yalnız ayrıca QA dispetçeri, Mətnin qaydasına tabe. Qərar 14-ün dəqiqləşdirilməsi: yazılı əməliyyat praktik olaraq icra edilə bilmirsə, dəqiq və müstəqil sübut edilmiş qısaltma mümkündür. Bu, ixtiyari riyazi əvəzləməyə və ya yeni toxuma/seed/istehsal dəyişikliklərinə icazə deyil. Mənbə: https://the-scroll-of-the-appointed-times.blogspot.com/2026/08/The-Scroll-of-the-Appointed-Times.html — On altıncı lövhədə geniş halqa və yeni əlaqəsiz qrupun qadağası; 14-cü qeyd açıq siyahının icraedilməzliyində dəqiq qısaltma nümunəsidir. Ümumi istisnanın tətbiqi sahibin bu günkü açıqlamasına əsaslanır; orijinal ivrit mətni ayrıca yoxlanılmayıb.

## Dəqiq müqavilə

Qısa N≤M yolu əvvəlki canonical_pick funksiyasını çağırır. N>M üçün k minimal, S=M^k, W=1+Σ(answer_j−1)M^j. L=floor(S/N)N. Rədd sahəsi bir intervaldır: L+1..S. W≤L olduqda sıfır imtina; W>L olduqda +1 istiqamətində ilk qəbul 1 və məsafə S−W+1, −1 istiqamətində ilk qəbul L və məsafə W−L. Hər aralıq qiymət rədd sahəsindədir. Qəbul edilən qiymət və imtina sayı eynidir; ranq 1+((accepted−1) mod N). Yeni təsadüfi rəqəm yoxdur. Qərəzsizlik iddiası yoxdur.

Kiçik məsafədə vahid addımlar icra edilir; bir milyon addım ayrıca QA resurs büdcəsidir, universal riyazi mümkünsüzlük həddi deyil. Böyük məsafə ayrıca sübutlu qısa qatdan keçir. 47P26 üçün 3330466264504608952828161368609574092803 addım, hətta saniyədə 10^12 addımda təxminən 10^20 il. 253 rəqəm resurs müqaviləsindəki 47^5778 yuxarı sərhədini örtür; daha böyük, müqavilədən kənar giriş rədd edilir. Bu məhdudiyyət istehsala tətbiq edilməyib.

Sınaq: 7836 kiçik halqa, Stage28-in 48 şahidi dəyişməz oracle ilə (literal ən çox iki imtina), 104 böyük giriş, 9 yanlış giriş, tarixi None və yeni düzgün dərəcə, 132 bit imtina. Müstəqil Python oracle yalnız yoxlamadır; məhsul hesabını icra etmir. Rust 1.100.1, sabit Cargo.lock, bir iş axını, 3 GiB, zaman limitləri. Keçmiş RED101, istinad, istehsal, adlar və əvvəlki qapılar dəyişmir. Bu namizəd Stage29 qəbulu deyil; faktiki CI, xam nəticələr, CRC/manifest, adlar və sonrakı qəbul qapısı tələb olunur.


## V001 format qapısının nəticəsi

Namizəd 4562b703a497b870a80c90fbba8392b2af52f89b, run48996053181/job150701393574 FAILURE; adlar48996053082 SUCCESS. Dəqiq ağac və alət qapıları PASS, cargo fmt exit1; kompilyasiya və Native NOT_RUN. Faktiki ZIP16625549833, 1794 bayt SHA256 54bb16fe08f4ced1482cacc666c7ed7099b1067220f75a2935da7c367a49c8bd, CRC5/5 manifest4/4 müstəqil yoxlanıldı. Rustfmt yalnız huge_rejection_is_exact daxilində count sətirinin birləşdirilməsini tələb etdi. V002-də həmin bir format fərqi, iş axınının yeni ayrıca budaq adı və bu qeyd; başqa fayllar əvvəlki bloblarla eynidir. V001 qorunur. Yeni Native hələ yoxlanılmayıb.
