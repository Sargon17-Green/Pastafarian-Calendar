# Stage30 · DISCOVERY15 — mənfi darvaza sualı

PROJECT_ID=PC-BRANCH-RUST-AZERBAIJANI
STAGE29_CLOSURE=ACCEPTED
STAGE30_CLOSURE=NOT_ACCEPTED
LAST_COMPLETED_STAGE=29
BASE_HEAD=b50510b89b7bab64d4fef054ed2c99bb62c0deb7
STAGE30_SCOPE=RECONSTRUCTED_QA_ONLY
STAGE30_NATIVE=NOT_RUN_AT_COMMIT
PATCH15_IMPLEMENTED=NO
PRODUCTION_ENTRYPOINT=UNCHANGED

Normativ mənbə 06-implementation-prompt.md, versiya1, sətir791–803, 985–986, 1015–1023 və 4083–4105. DISCOVERY15 köhnə sual gününü saxlayır: F+|s|, F=−15055671, s≠0. Normativ mənfi sual F−|s|; müsbət sual F+|s|. Düzəliş yalnız Stage31/PATCH15-də mümkündür. Sıfır darvaza addımı sual vermir. Qəbul edilmiş Stage29 [sübutu](STAGE_29_PATCH14_ACCEPTANCE_2026-12-13.md) ayrıca QA ilə məhduddur.

Mövcud src/lib.rs (062c31d94e12d71a29fe993f3c66f9d09a0325b7) istehsal girişini bootstrap xətası ilə saxlayır; dəyişməz normativ oracle (8881f34deadecf43a2c897088b791f4892a160db) sətir652–669 hər iki düzgün istiqaməti artıq ayırır. Buna görə bu yeni şahid tarixi qüsurun ayrıca Rust QA çağırışında açıq rekonstruksiyasıdır; mövcud istehsalda aşkar edilmiş yeni xəta kimi təqdim edilmir. Legacy funksiyası həqiqətən müşahidəçi çağırışına F və səhv günü ötürür. Heç bir normativ istinad kodu köçürülmür. Hesablamada yalnız BigInt istifadə edilir. Həqiqi sous və seçim icrası bu sual günü sərhədinin sınağına daxil deyil.

Qapılar: ±1, ±2, ±3, ±922, ±2^64, ±2^127, ±2^256; 14 xam sətir, 7 uyğun müsbət, 7 fərqli mənfi, dəqiq fərq 2|s|, sıfırda çağırış yoxdur. Ayrı strict test s=−1 üçün −15055670 və −15055672 fərqini göstərməli, yalnız nəzərdə tutulan marker və exit101 qəbul edilməlidir. Python yoxlaması xam sətrləri müstəqil tamədədlərlə tutuşdurur. Rust1.100.1, bağlı asılılıqlar, bir iş axını, 3 GiB, vaxt limitləri, SHA və ZIP manifest tələb olunur. Stage30 yekun qəbul qapısı ayrıca olacaq. Stage31, istehsal, normativ istinad, seed, tarix, main, merge, release və Soak dəyişməyib.
