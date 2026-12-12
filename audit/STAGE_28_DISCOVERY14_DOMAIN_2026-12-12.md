# Stage28 · Qısa seçimin giriş sahəsinin yoxlanması

PROJECT_ID=PC-BRANCH-RUST-AZERBAIJANI
STAGE28_KIND=DISCOVERY14
STAGE28_BASE=99bfcbd0eb673b7d585dba0596ee04f1639c203f
STAGE27_CLOSURE=ACCEPTED
STAGE28_CLOSURE=NOT_ACCEPTED
PATCH14_IMPLEMENTED=NO
PRODUCTION_ENTRYPOINT=UNCHANGED
WIDE_SELECTION_MODIFIED=NO

[Stage27 qəbulu](STAGE_27_PATCH13_ACCEPTANCE_2026-12-12.md) və həmin sənədin adlar kilidi 48988682934, iş 150677993042 yoxlanıb. Qərar 13 ilə normativ ardıcıllıq davam edir. İlkin 06-implementation-prompt.md sənədinin 345–367, 770–788, 982–984, 2202–2261 və 4031–4079-cu sətirləri əsasında yalnız mövcud qısa yolun bütün N üçün yetərli olması fərziyyəsi sınanır. Mərhələlərin xəritəsində 28 aşkarlama, 29 düzəlişdir. Köhnə mənbəyə, hazırkı normativ dispetçerə, geniş seçimə və istehsala toxunulmur.

## Yoxlanılan fərziyyə

M = 2^127 − 1. N = M+1, first = 1, step = +1. Qısa yolun sahəsi 1..M-dir. Normativ istinadda iki rəqəm 0 və 1, ilkin qiymət 1+M, məkan M², hədd M²−1 olur. İlk qiymət qəbul edilir və dərəcə N olur. Stage26 legacy_pick və Stage27 canonical_pick N>M girişini rədd etməlidir. Bu, qısa yolun öz müqaviləsinə uyğundur. Onu bütün seçimlər üçün işlətmək fərziyyəsi yoxlanılır. Mövcud normativ dispetçerin səhv olduğu iddia edilmir.

## Sınağın sərhədləri

Müstəqil QA paketi əvvəlki iki paketi yol üzrə çağırır, əvvəlki normativ istinadı birbaşa sınaq modulu kimi oxuyur. Faylın Git identifikatoru 8881f34deadecf43a2c897088b791f4892a160db. N ∈ {M−1,M,M+1,M+2,2M,2M+1}, first ∈ {1,2,M−1,M}, step ∈ {−1,+1}. Son N u128::MAX qiymətidir. Bütün 48 şahiddə ilk qəbuladək ən çox iki imtina var. Python tam ədədlərlə bu həddi və hər sahəni ayrıca yoxlayır. Qısa 16 şahiddə Stage27 və istinad eyni olmalıdır. Stage26-nın M−1, first=M, step=−1 şahidində imtinadan əvvəl alınan 1 dərəcəsi imtinadan sonrakı M−1 ilə qarışdırılmır. 32 geniş şahiddə hər iki qısa funksiya None qaytarmalı, normativ dərəcə 1..N daxilində olmalıdır. Daha böyük girişlər və ehtimal paylanması barədə iddia yoxdur.

Rust 1.100.1, bağlı asılılıqlar, bir iş və bir sınaq axını, 3 GiB virtual yaddaş, adi sınaq 180 saniyə, ayrıca strict_short_domain 45 saniyə. Adi çıxış 0, matris 48/48, bir ayrıca saxlanmış sınaq. Yalnız konkret bərabərlik yoxlamasında DISCOVERY14_SHORT_DOMAIN, None, Some(170141183460469231731687303715884105728) və 101 çıxışı tarixi fərqi sübut edir. Kompilyasiya və vaxt xətası bu meyarı ödəmir.

## Qəbul

Namizəd yalnız yeddi yeni fayldır. Əvvəlki bütün ağac və onun sınaq sübutları kilidlənir. Eyni Native sınağı təkrarlanmır. Namizədin faktiki run, job, jurnal, SHA, ZIP ölçüsü, SHA256, CRC, manifest, xam nəticə və adlar kilidi yoxlanmadan onun planı tətbiq edilmir. Plan yalnız 22 sələf iş axını, mərhələ faylı və planın özünü əhatə edir. Hər sələf işi bütün ağacı, tarixi qapıları və mənfi nəzarətləri yoxlayır. Mərkəzi iş ağacı namizədin git indeksində hesablanan ağacla və əvvəlki nəticələrlə tutuşdurur. Bütün 24 icra yoxlanmadan formal qəbul elan edilmir.
