# Stage27 · Normativ qısa halqanın məhdud qəbulu

PROJECT_ID=PC-BRANCH-RUST-AZERBAIJANI
STAGE27_CLOSURE=ACCEPTED
STAGE27_PATCH13_SCOPE=QA_ONLY_CANONICAL_SHORT_RING
STAGE27_ACCEPTED_HEAD=774e24656de2c96b6b2ceead346f8b0fae9c2998
STAGE27_ACCEPTED_TREE=761be74e83af77b3df4ba5bcbd118419319a5e21
STAGE27_CANDIDATE=87eb97157f157a447a55d94426d520bea68b8b2f
STAGE27_PLAN_SHA256=564b071e46cd13d61f6ef326d149c0eec5930ae81b06b860fed477aeefeb71ea
STAGE27_SUCCESSOR_RUNS=22/22
STAGE27_TOTAL_RUNS_AT_ACCEPTED_HEAD=24/24
STAGE27_EXACT_UNIFORMITY_CLAIMED=NO
PATCH13_IMPLEMENTED=NO
WIDE_SELECTION_MODIFIED=NO
PRODUCTION_ENTRYPOINT=UNCHANGED
MAIN_MERGE_RELEASE=NOT_PERFORMED

## Qərar və sərhəd

Qərar 12 üzrə eyni first, istiqamət, ilk qəbul edilmiş qiymət, rəddetmə sayı və dərəcə qorunur. Sabit istiqamət və bərabər çəkili ilkin qiymətlər fərziyyəsində qalıq sıfırdan fərqlidirsə qərəz qalır. N=5 üçün iki əlavə çəki istiqamətdən asılı olaraq birinci və ya son dərəcəyə düşür. Stage26-nın bərabərlik iddiasını rədd edən tarixi sınağının 101 çıxışı saxlanır. Qəbul meyarı qərar 12 ilə müəyyən edilmiş ekvivalentlikdir. İstehsal təqvimi və geniş seçim bu qəbula daxil deyil.

[Əvvəlki xam nəticə](STAGE_27_PATCH13_CANONICAL_RING_RESULT_2026-12-12.md), [keçid müqaviləsi](STAGE_27_PATCH13_TRANSITION_CONTRACT_2026-12-12.md), [arxivlərin yoxlanması](STAGE_27_PATCH13_TRANSITION_RESULT_2026-12-12.md), [varis müqaviləsi](STAGE_27_PATCH13_SUCCESSOR_2026-12-12.md) və [dəqiq plan](STAGE_27_PATCH13_PLAN.json) bu qeydlə birlikdə oxunur. Əvvəlki üç arxiv, sələf, src, tests, Cargo, adlar, tarixi RED və halqa QA mənbələri dəyişməzdir. Əvvəlki uğursuz icraların vəziyyəti dəyişdirilməyib.

## Çağırış sınağı

Namizədin [48988266617](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988266617) icrası, iş 150676666020, cəhd 1 və [adlar kilidi](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988266477), iş 150676665549 uğurludur. [Arxiv 16621689843](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988266617/artifacts/16621689843) 217041 bayt, SHA256 120bf9bb82ac546e60dbbdcefb15cfab992cdfdd6792dd5117abcf5dd6e6dd6e, CRC 9/9, manifest 8/8. Rust 1.100.1 format və kompilyasiya uğurlu, yeni sınağın çıxışı 0, stderr boşdur. Xam 5983 sətir müstəqil tam ədədlərlə yoxlandı. 5974 düzgün girişdə köhnə seçici qəbuldan sonra bir dəfə, 9 səhv girişdə sıfır dəfə çağırıldı. Rəddetmə olan 2028 halın 1756-sında vaxtından əvvəl modulo fərqli dərəcə verərdi. 1197 sayğac u64 həddini aşdı. Əvvəlki Native sınağı təkrarlanmadı.

## Qəbul ağacı

Git indeksi ilə namizəd üzərində hesablanan ağac faktiki 24 fayllıq dəyişikliyin ağacı ilə eynidir. 21 birbaşa və Stage19 vasitəsilə bir dolayı iş axınının yol filtrləri, tarixi işlərinin bütün addımları qorunub. Hər birinin yalnız yeni varis işi icra olunub. Tarixi işlərin ayrıca Native nəticəsi kimi sayılmır. Hər varis işi və mərkəzi yoxlama 40 mənfi nəzarətin hamısını rədd etdi. Hər icranın dəqiq HEAD-i jurnal ilə, arxiv olan 23 icranın SHA256 və ölçüsü ayrıca yüklənən baytlarla, CRC 47/47 və manifest 24/24 ilə yoxlandı. Mərkəzi iş namizədin arxivini və planını təsdiqlədi. Adlar kilidi ayrıca arxiv yaratmır. Bütün 24 icra uğurla bitdi.

| Qapı | İcra | İş | Arxiv | Bayt | SHA256 |
|---|---|---|---|---|---|
| Adlar | [48988425157](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988425157) | 150677171494 | — | — | — |
| 04 | [48988425154](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988425154) | 150677171371 | 16622652872 | 1055 | 4cd1057e3506ecfe0d917036279d513785f3c59bd01d52611bd519af7aceff77 |
| 05 | [48988425302](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988425302) | 150677172055 | 16622467803 | 1057 | 4ce5cbc7c626e326eeac3de621b2d3d107733f4aa34ee7b93b6e94210f60615a |
| 06 | [48988425307](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988425307) | 150677172311 | 16621744828 | 1057 | 260b8f83d56ddae581f96b59f83e328746f691fe4306b8ae51181e1f128fac71 |
| 07 | [48988425160](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988425160) | 150677172150 | 16622502706 | 1056 | 74fae276204dd49edbc83063a5cd2b4345da32451a5fe69aa4028e2a1d8a2f13 |
| 08 | [48988425102](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988425102) | 150677171141 | 16623010090 | 1055 | 683d729a64cfbb3337ce25697ab207016f9dfa6c54eb21fa1da49c057bdf5e03 |
| 09 | [48988425124](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988425124) | 150677170613 | 16621939293 | 1056 | 36d524446b10fc0fbaf592c6dea35595613a500b3558086c20c5d4e7a87fb375 |
| 10 | [48988425186](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988425186) | 150677171345 | 16622523013 | 1057 | d5e55dc3d42cec94cd319058936201b31c78036e3f92b1ede08da5729f3e1fb5 |
| 11 | [48988425191](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988425191) | 150677171527 | 16622543020 | 1055 | 2adbf025cd3618e44ad4cc768919cb529087703272393365838b1a9de5b79e60 |
| 12 | [48988425280](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988425280) | 150677171622 | 16622940330 | 1056 | d0e2b76a9048bcbf990c1b0ddc3b230b6056c9feea5cb6744f98b05eb0dfabef |
| 13 | [48988425295](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988425295) | 150677172203 | 16622294423 | 1056 | d988530b78c84543e97cb8b367315ff423e26f20c83ac67345e4aa02024b1bc9 |
| 14 | [48988425285](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988425285) | 150677171941 | 16622652919 | 1055 | cb5d434dd1df2cc56c0ef1245a52f3176c3c1ac4ff0c841bde1b263865668553 |
| 15 | [48988425248](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988425248) | 150677171683 | 16622612383 | 1055 | 8b0935d71fcc6c7dcf4bac2afba0b0b1772343122a7276ac9e842dbfe314fe7f |
| 16 | [48988425301](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988425301) | 150677171878 | 16622930289 | 1057 | b7ec9828d8f88a29ceff2fa031c2f154f11fb5ae44ee52f9235f586237e6d8ef |
| 17 | [48988425141](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988425141) | 150677170877 | 16622048843 | 1055 | 923fdc26fdf40ad4ae6ee768ecb2b5fb709f07324a7762192f649204e00e1030 |
| 18 | [48988425106](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988425106) | 150677170741 | 16622930149 | 1057 | 8998432cb29aeafd6ca6e55feb34793d6c7964fd28ee4b4fdc9a5f04eadde5ac |
| 19 | [48988425327](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988425327) | 150677171986 | 16622083864 | 1056 | a74b7de11e650fc13390ee5df895401100873918be34d4321d9f841cbf09b975 |
| 20 | [48988425340](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988425340) | 150677172172 | 16622672452 | 1055 | 67588c6b63211b7bfd9cc27e78d250793e0e7de2711575de840bdb6351a5a7d9 |
| 21 | [48988425365](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988425365) | 150677172046 | 16622482675 | 1055 | d270404c3a4c4af7255f9a5b12f135549bfb589db94a28d16532d4e7d4fdfce4 |
| 23 | [48988425269](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988425269) | 150677171896 | 16622872001 | 1056 | 43ad39001b3608c7aa96abff3be567cd8c32ee1e2d9119f54b62ebaf96ca779a |
| 24 | [48988425152](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988425152) | 150677171052 | 16622567436 | 1055 | d0c67f962dde181ee24d79ceb966ed6a95a4cb62b9bc8be6a27e636431fd7f4a |
| 25 | [48988425218](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988425218) | 150677171486 | 16622567497 | 1055 | 144329a0d8f2a60fc531fd0ccf3bbcc4d950e9f1040ce7533d924a1994864cca |
| 26 | [48988425226](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988425226) | 150677171519 | 16622652847 | 1055 | 7c3f9d578ca49201c027c6f3c6d85b72aa04e438ed664d83097fc072d11cccd4 |
| Mərkəzi | [48988425266](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988425266) | 150677171759 | 16622284389 | 1441 | a4059c1514749551910a0f299dc2e2d9bb558ffd505d8faa05b531c1e97cd7b8 |

Qərar 13 üzrə növbəti mərhələ Stage28 / DISCOVERY14-dür. Geniş seçimdə dəyişiklik və PATCH14 bu qəbulun tərkibinə daxil deyil.
