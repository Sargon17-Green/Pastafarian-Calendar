# Stage30 · DISCOVERY15 üzrə qəbul müqaviləsi

PROJECT_ID=PC-BRANCH-RUST-AZERBAIJANI
LAST_COMPLETED_STAGE=29
STAGE30_CLOSURE=NOT_ACCEPTED
STAGE30_SCOPE=RECONSTRUCTED_QA_ONLY
PATCH15_IMPLEMENTED=NO
PRODUCTION_ENTRYPOINT=UNCHANGED

İlkin fərziyyə belə idi ki, addımın mütləq qiyməti sual gününü təyin edir. [Ayrıca Rust çağırışı](STAGE_30_DISCOVERY15_GATE_DIRECTION_RESULT_2026-12-13.md) mənfi istiqamətdə 2|s| günlük fərqi göstərdi. Sıfır üçün çağırış yoxdur. Sual günü sərhədi yoxlanır. Real sous, seçim və tam təqvim bu nəticənin əhatəsinə daxil deyil.

## Sübut zənciri

1. Stage29-un qəbul ağacını, [yekun auditini](STAGE_29_PATCH14_ACCEPTANCE_2026-12-13.md), 25 uğurlu icrasını və mərkəzi ZIP-dəki 53 nəzarəti yoxla. Ayrıca PATCH14 dispetçeri köçürülmür.
2. Stage30-un altı fayllıq Native əlavəsini və bir sənədlə məhdud nəticəsini dəqiq valideyn və ağaclarla bağla. Hər iki adlar kilidini, orijinal ZIP-i, manifesti, alətləri, Cargo kilidini, 14 xam sətri və yalnız nəzərdə tutulan RED101-i yoxla. Native təkrarlanmır.
3. Namizəd yalnız bu müqaviləni, yoxlayıcını və iki iş axınını əlavə edir. Ayrıca indeksdə 24 sələf iş axınının, mərhələ qeydinin və planın tam ağacını qur. Hər köhnə iş yalnız dəqiq keçiddə varis yoxlamasına keçir. Digər hadisələrdə köhnə şərtlər qüvvədədir. Dəyişən SHA, yol, rejim, məzmun, mərhələ və mənbə kilidləri rədd olunmalıdır.
4. Namizədin mərkəzi işi və adlar kilidi yoxlanmadan plan tətbiq edilmir. Metadata qəbul qeydini yalnız plan ağacında daşıyır. Yekun qəbul üçün eyni ağacda 24 varis, mərkəzi yoxlama və adlar kilidi, 25 faktiki arxiv, iş jurnalları və müstəqil tutuşdurma tələb olunur. Yalnız bundan sonra Stage31 açıla bilər.

İstehsal, normativ istinad, seed, tarixlər, geniş seçim, main, birləşdirmə, nəşr və Soak dəyişmir.
