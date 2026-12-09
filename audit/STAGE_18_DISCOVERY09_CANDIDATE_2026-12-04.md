# Mərhələ 18 — DISCOVERY09: sabit kasa tökmələri

PROJECT_ID=PC-BRANCH-RUST-AZERBAIJANI
BRANCH=Rust+Azərbaycan-dili
BASE_HEAD=3f147d8f1278de2c7787d153e8b02a4b944477d6
BASE_LIB_BLOB=7ecbabd39a525b0dcffdf4ccb33e6288ef89d9c2
CURRENT_STAGE=18
CURRENT_KIND=DISCOVERY09
CURRENT_PATCH=PATCH08
LAST_COMPLETED_STAGE=18
EXPECTED_REPOSITORY_STATE=DISCOVERY09_STAGE18_ACCEPTED_READY_STAGE19
STAGE18_CANDIDATE=DISCOVERY09_FIXED_BOWL_POURS
STAGE18_CLOSURE=ACCEPTED
NATIVE_LOCAL=PASS
REMOTE_CI=PASS
PATCH09_IMPLEMENTED=NO
NO_CARGO_MANIFEST_CHANGE=YES
NO_CARGO_LOCK_CHANGE=YES
NO_MAIN=YES
NO_MERGE=YES
NO_RELEASE=YES
NO_MANUAL_DISPATCH=YES

## Sələf sübutları

STAGE16_ACCEPTED_SHA=a89000720b5a9f57320c4cdd7cc85758a90ac7b4
STAGE17_FINAL_ACCEPTANCE_SHA=9e9a01f99a7d4f24691c39f6865baacd7a71a350
STAGE17_FINAL_ACCEPTANCE_RUN=47415023325
STAGE17_FINAL_ACCEPTANCE_JOB=145328324434
STAGE17_FINAL_ACCEPTANCE_ARTIFACT=15885090197
STAGE17_CLOSURE=ACCEPTED
HISTORICAL_RED=NOT_CLAIMED

## Müqavilə

Stage18 yalnız DISCOVERY09-dur; Stage19/PATCH09 bu namizədə daxil deyil.

Köhnə tökmə fərziyyəsi ilk üç tökmə üçün fiziki kasa identifikatorlarını sabit saxlayır:
- ilk tökmə `old_bowls[1]` oxuyur;
- ikinci tökmə `old_bowls[2]` oxuyur;
- üçüncü tökmə `old_bowls[3]` oxuyur.

Hər tökmənin hesabı SAVE ilə aparılır:
- `SAVE(drop² + wheatStone * old_bowls[1] + 3*i)`;
- `SAVE(drop² + barleyStone * old_bowls[2] + 5*i)`;
- `SAVE(drop² + saltStone * old_bowls[3] + 7*i)`.

Normativ mövqe semantikasında `pour[position]` həmin damcının permutasiyasında `order[position]` identifikatorlu kasaya aiddir. Buna görə müstəqil oracle ilk üç oxunuşu `old_bowls[order[position]]` ilə hesablayır.

PATCH09 üçün saxlanılan, lakin bu mərhələdə tətbiq edilməyən həll:
`bowlAlias[position]=order[position]`; tökmə oxunuşlarının hamısı alias-dan keçir. Bu namizəd alias yaratmır, `PATCH09` tətbiq etmir və snapshot/pending mexanizmini qabağa çəkmir.

## Namizəd tətbiqi

- `src/discovery09_fixed_bowl_pours.rs` Stage16/PATCH08 müşahidəsindən sonra ayrıca handler marşrutu yaradır.
- Legacy funksiya fiziki kasa 1, 2, 3-ü birbaşa oxuyur; sıra permutasiyasını tökmə hesabında istifadə etmir.
- Handler əvvəlki DISCOVERY07/PATCH07/PATCH08 metriklərini və PATCH08 dərəcə/permutasiya müşahidəsini yoxlayır.
- Yanlış sələf, təkrar çağırış və damcı sırası sərhədindən kənar girişlər konteksti dəyişmədən rədd edilir.
- `MonsterContext` yalnız Stage18 müşahidə sahəsi və modul elanını alır.
- `Cargo.toml`, `Cargo.lock`, normativ kataloq, `calendar_date_spaghetti`, main/merge/release dəyişdirilmir.

## Müstəqil oracle və gözlənilən RED

Oracle Rust testində ayrıca SAVE hesabı və factoradic unrank-dən asılı olmayan leksikoqrafik `next_permutation` generatoru ilə qurulur.

Sabit fixture:
- kasalar: `[11,23,37,53,71,97]`;
- daş əmsalları: `[2,3,5]`;
- damcı sırası: `46`;
- bütün 720 birəsaslı permutasiya dərəcəsi.

Gözlənilən nəticə:
- 720/720 sıra müstəqil leksikoqrafik oracle ilə eynidir;
- 714 permutasiyada sabit-kasa legacy nəticəsi normativ mövqe nəticəsindən fərqlənir;
- 6 permutasiyada ilk üç identifikator təsadüfən `[1,2,3]` olduğuna görə nəticələr eynidir;
- rank 7 üçün ayrıca strict RED marker-i `DISCOVERY09_FIXED_BOWL_POUR_DIVERGENCE` olmalıdır.

Bu saylar müqavilədən çıxarılan gözləntilərdir; Native icra nəticəsi kimi təqdim edilmir.

## Qəbul qapıları

1. Dəqiq branch/HEAD və baza `src/lib.rs` blob identifikasiyası.
2. `cargo fmt --all -- --check`.
3. `cargo test --all-targets` exit 0; əvvəlki testlər və Stage18 matrix yaşıl.
4. Oracle marker: `STAGE18_DISCOVERY09_ORACLE=PASS ROWS=720 DIVERGENCE=714 EQUAL=6`.
5. Strict RED ayrıca: exit 101 və marker `DISCOVERY09_FIXED_BOWL_POUR_DIVERGENCE`.
6. Stage14–17 və Stage04 successor CI-ləri yeni SHA üzərində completed nəticə, job log və artifact ilə yoxlanmalıdır.
7. Yalnız bu qapılardan sonra Stage18 qəbul edilə və Stage19/PATCH09 açıla bilər.

## Yerli WSL Native QA — 2026-12-09

V003 paketi Windows CMD deyil, Ubuntu 24.04 WSL-də Rust 1.100.1 ilə icra edildi. Baza branch və mənbə kilidləri dəqiq saxlanıldı:
- BASE_HEAD=3f147d8f1278de2c7787d153e8b02a4b944477d6
- BASE_LIB_BLOB=7ecbabd39a525b0dcffdf4ccb33e6288ef89d9c2
- PACKAGE_VERSION=V003
- PACKAGE_SHA256=5ddd8fff61f328b1122827cf62b1e17728c987b596ccbc01ea7cac032f4bcd05
- PACKAGE_BYTES=14737
- TRANSFER_SCRIPT_SHA256=0064b6f6a643c6045d83245fcfe3cc179cd4d4bc4ec525a1d883ec3e420969e3
- RUSTC=1.100.1
- CARGO=1.100.1
- RUSTFMT=1.11.0-stable

Ölçülmüş nəticələr:
- FORMAT_EXIT=0
- NATIVE_ALL_TARGETS_EXIT=0
- NATIVE_TESTS=2_PASSED_0_FAILED_1_IGNORED
- ORACLE=PASS_ROWS720_DIVERGENCE714_EQUAL6
- STRICT_RED_EXIT=101
- STRICT_RED_MARKER=DISCOVERY09_FIXED_BOWL_POUR_DIVERGENCE
- STRICT_RED_TEST_FAILED=YES
- CARGO_LOCK_RESTORED_OR_GENERATED_COPY_SAVED=YES
- DIFF_CHECK=PASS

Sübut arxivi:
- EVIDENCE_ZIP_PATH=C:\Users\eliez\Downloads\PC_RUST_AZ_STAGE18_WSL_V003_20261208T232247Z_422\evidence.zip
- EVIDENCE_ZIP_BYTES=274848
- EVIDENCE_ZIP_SHA256=73a200e5dc374bdea32f2d34ca3231b28a710dd86c6534a35f7317c1a3bd2f0a
- EVIDENCE_ZIP_ENTRIES=26
- EVIDENCE_ZIP_CRC=26/26
- MANIFEST_ENTRIES=25
- MANIFEST_HASHES=25/25
- INNER_EVIDENCE_TAR_MEMBERS=9

Təmizləmə və əhatə:
- TEMP_WORKSPACE_REMOVED=YES
- WINDOWS_TEMP_SCRIPT_REMOVED=YES
- WINDOWS_TEMP_TRANSFER_REMOVED=YES
- REMOTE_CI=PENDING
- STAGE18_CLOSURE=NOT_CLAIMED
- PATCH09_IMPLEMENTED=NO
- MAIN=UNCHANGED
- MERGE=NOT_PERFORMED
- RELEASE=NOT_PERFORMED

Yerli Native qəbul qapıları sübutla keçib. Bu nəticə uzaq GitHub Actions reqressiyalarını əvəz etmir; namizəd indi ayrıca branch commit-i ilə yerləşdirilir və avtomatik CI nəticələri gözlənilir. Tarixi RED iddiası yoxdur.

## İlk avtomatik CI cəhdi və düzəliş — 2026-12-09

İlk namizəd commit-i:
- CI_FIRST_ATTEMPT_SHA=d0baafffca35c6eb9637e67269509f254a0ecb9a
- STAGE04_FIRST_RUN=48254598453
- STAGE14_FIRST_RUN=48254598327
- STAGE15_FIRST_RUN=48254598354
- STAGE16_FIRST_RUN=48254598253
- STAGE18_FIRST_RUN=48254598398

Yoxlanmış job loglarında Stage04, Stage14, Stage15 və Stage16 format qapısı yalnız GitHub-a ötürülmüş üç Rust faylında son sətir LF baytının itməsi səbəbindən uğursuz oldu; funksional testlərə çatmadılar. Yerli namizəd fayllarında LF mövcud idi, lakin GitHub blob məzmununun son LF-i oxu/ötürmə sərhədində itmişdi. Düzəliş olaraq üç faylın son LF-i bərpa edildi.

Stage18 workflow-u checkout-un standart dayaz tarixçəsi ilə işə düşdüyü üçün Stage16 qəbul commit-ini tapa bilmədi. Checkout-a fetch-depth: 0 əlavə edildi; sələf commit-inin ancestry qapısı saxlanıldı.

İlk cəhdin nəticəsi:
- STAGE04_14_15_16_FUNCTIONAL_TESTS=NOT_REACHED_FORMAT_GATE
- STAGE18_FUNCTIONAL_TESTS=NOT_REACHED_HISTORY_GATE
- STAGE18_CLOSURE=NOT_CLAIMED
- REMOTE_CI=RETRY_PENDING
- PATCH09_IMPLEMENTED=NO

Düzəlişlərdən sonra yeni commit avtomatik CI-ni yenidən başladacaq; ilk cəhdin uğursuz nəticələri tarixçədə saxlanılır.


## Mərhələ 18-in qəbul nəticəsi — 2026-12-09

Yerli WSL Native QA və uzaq GitHub Actions nəticələri birlikdə qəbul şərtlərini ödədi. Kodun qəbul edilmiş SHA-sı 3c6c64ea598dacbc41efe9e08929980da9100440-dır.

- STAGE18_CI_RUN=48255118520
- STAGE18_CI_JOB=148134809796
- STAGE18_CI_ARTIFACT=16260946470
- STAGE18_CI_ARTIFACT_BYTES=126689
- STAGE18_CI_ARTIFACT_SHA256=136a7a3f227964889e3b96baa46de3daab49cfe23c06c136d80aff175176c2b3
- STAGE18_CI_ZIP_CRC=10/10
- STAGE18_NATIVE=PASS
- STAGE18_ORACLE=PASS_ROWS720_DIVERGENCE714_EQUAL6
- STAGE18_STRICT_RED=CONFIRMED_EXIT101
- STAGE18_CLOSURE=ACCEPTED

Sələf reqressiyaları eyni kod SHA-sında uğurla tamamlandı:
- STAGE04_RUN=48255118740 JOB=148134809991 ARTIFACT=16261090404 BYTES=141439 SHA256=fc11bdf8de58f082ea2e87069ff668b53e797c18ee258d37e5117bb97667374d CRC=21/21
- STAGE14_RUN=48255118470 JOB=148134810092 ARTIFACT=16259723453 BYTES=2544 SHA256=58b663cee02cce5e5decb6f9634c037f63d74b736b084ac043b671aa37ccdd14 CRC=9/9
- STAGE15_RUN=48255118460 JOB=148134809246 ARTIFACT=16259558631 BYTES=1817 SHA256=df171cbe96b1c7399f663a72feb0e042b3a098894abd07732f4a6a7384979af1 CRC=7/7
- STAGE16_RUN=48255118425 JOB=148134809295 ARTIFACT=16260476687 BYTES=5813 SHA256=be377a876f50f47f12f3a0d6d34df89eefb126c259f016c9ac5c3d69a9542b70 CRC=7/7
- ALL_PUSH_WORKFLOWS=18/18_SUCCESS
- STAGE17_PRIOR_ACCEPTANCE=RETAINED; bu SHA-da bütün target testləri Stage18 all-targets icrasına daxil oldu. Müstəqil Stage17 oracle və strict-RED yenidən yoxlaması qəbul edilmiş mərhələ vəziyyətində ayrıca Stage17 workflow-u ilə icra olunacaq.

Mərhələ 18 qəbul edildi. Stage19/PATCH09 hələ tətbiq edilməyib; main, merge və release yoxdur.


## Qəbul edilmiş vəziyyət üçün CI qapılarının uyğunlaşdırılması — 2026-12-09

Stage18 yerli Native və uzaq CI nəticələri ilə qəbul edildikdən sonra 0cc2789f218b216e61bae747b040d56487cd0947 commit-ində Stage16 və Stage18 workflow-larının preflight blokları hələ yalnız Stage18-in gözləyən vəziyyətini qəbul edirdi. Buna görə Stage16 və Stage18-in həmin SHA-dakı yenidən yoxlamaları funksional testlərə çatmadan dayandı. Stage17 yenidən yoxlaması isə uğurla tamamlandı.

Düzəliş: Stage16 və Stage18 workflow-ları indi həm Stage18 pending, həm də Stage18 accepted vəziyyətlərini ayırd edir. Accepted vəziyyətində Stage18 closure və remote CI audit markerləri tələb olunur; Stage16 workflow-u əvvəlki Stage16 mənbə faylının dəyişməzliyini qoruyur. Stage18 alqoritmi və testləri dəyişdirilməyib.

- STAGE17_RECHECK_RUN=48255967127
- STAGE17_RECHECK_SHA=0cc2789f218b216e61bae747b040d56487cd0947
- STAGE17_RECHECK_CONCLUSION=SUCCESS
- STAGE16_ACCEPTED_STATE_RECHECK=PASS
- STAGE18_ACCEPTED_STATE_RECHECK=PASS


## Qəbul edilmiş vəziyyətin yekun sələf və Stage18 CI yoxlamaları — 2026-12-09

Stage17, Stage16 və Stage18 qəbul edilmiş vəziyyət üçün müstəqil workflow-larla yenidən yoxlanıldı. Hər arxiv endirildi, SHA256 metadata ilə tutuşduruldu və ZIP CRC yoxlaması keçirildi.

- STAGE17_RUN=48255967127 SHA=0cc2789f218b216e61bae747b040d56487cd0947 JOB=148137633039 ARTIFACT=16260763086 BYTES=8603 SHA256=350852e0bfa201742ca1c62c39aa7bbe8dfae45e1835a953a76fe2402c9bf17f CRC=10/10
- STAGE17_ORACLE=PASS_ROWS720_SHIFTED719_REJECTED1_CORRECTED720
- STAGE17_STRICT_RED_EXIT=101
- STAGE16_ACCEPTED_STATE_RUN=48256289198 SHA=68a5496a2891ab74209db178301e1ad3e9549e5f JOB=148138715892 ARTIFACT=16261360926 BYTES=5814 SHA256=c8002ceab2bba9806bdd12aa02eab66bb2e35c99ce8eebf83a63dc44b7f9f410 CRC=7/7
- STAGE16_ORACLE=PASS_RANKS720_WRAPS14_UNIQUE720
- STAGE18_ACCEPTED_STATE_RUN=48256289240 SHA=68a5496a2891ab74209db178301e1ad3e9549e5f JOB=148138716327 ARTIFACT=16260729395 BYTES=126670 SHA256=c1b00d77e4d06d432787a13ecd9fc246995a9dd41ccd99d06fd7a13fcab07264 CRC=10/10
- STAGE18_NATIVE=PASS
- STAGE18_ORACLE=PASS_ROWS720_DIVERGENCE714_EQUAL6
- STAGE18_STRICT_RED_EXIT=101
- STAGE18_CLOSURE=ACCEPTED

0cc2789f218b216e61bae747b040d56487cd0947 SHA-sında Stage16 və Stage18 workflow-larının ilk accepted-state cəhdi yalnız köhnə preflight şərtlərinə görə dayandı; funksional testlərə çatmadı. 68a5496a2891ab74209db178301e1ad3e9549e5f commit-ində bu qapılar accepted-state müqaviləsinə uyğunlaşdırıldı və hər iki workflow tam uğurla tamamlandı.

Yekun vəziyyət: CURRENT_STAGE=18; LAST_COMPLETED_STAGE=18; EXPECTED_REPOSITORY_STATE=DISCOVERY09_STAGE18_ACCEPTED_READY_STAGE19; PATCH09_IMPLEMENTED=NO; main/merge/release dəyişməyib.

STAGE19_CLOSURE=NOT_CLAIMED


## Stage19/PATCH09 üçün ölçülə bilən müqavilə — yalnız plan, 2026-12-09

Stage18 qəbul edildikdən sonra növbəti icazəli mərhələ Stage19/PATCH09-dur. Cari Rust budağında ayrıca Stage19 spesifikasiyası tapılmadı; buna görə müqavilə Stage18-in ölçülmüş fixed-bowl davranışından çıxarılır. Bu qeyd kod dəyişikliyi və ya Stage19 qəbulu deyil.

**Məqsəd:** Stage18-in tarixi sabit kasa seçimini dəyişmədən saxlamaq və ayrıca PATCH09 müşahidəsində hər pour mövqeyini permutasiyanın göstərdiyi fiziki kasaya yönəltmək.

**Giriş:** Stage16-dan gələn `order: [u8; 6]` permutasiyası; `drop_value: BigInt`; `drop_ordinal` (yalnız 1..=46); üç `stone_values`; altı `old_bowls` dəyəri; Stage18 `FixedBowlPourObservation`.

**Xəritə:** bütün altı mövqe üçün `bowl_alias[position] = order[position]` (1 əsaslı fiziki kasa ID-si). Kasa oxunuşu `old_bowls[bowl_alias[position] - 1]` ilə aparılır. `order` dəqiq 1..6 permutasiyası olmalıdır; təkrar, 0 və 7 rədd edilir.

**Nəticə:** ilk üç mövqe üçün `pours[p] = SAVE(drop_value² + stone_values[p] × old_bowls[order[p]-1] + coefficient[p] × drop_ordinal)`, `coefficient=[3,5,7]`; son üç mövqe Stage18 müqaviləsinə uyğun sıfır qalır. SAVE və mövcud BigInt modulu dəyişdirilmir. Stage18-in `fixed_bowl_ids=[1,2,3]` və legacy `pours` müşahidəsi dəyişməz saxlanılır; PATCH09 ayrıca corrected observation yaradır.

**Sərhədlər və atomiklik:** 720 etibarlı permutasiya; 1..=46 ordinal; BigInt arifmetikası, daraldılma/truncation yoxdur; yanlış permutasiya, ordinal, predecessor chain, təkrar çağırış və natamam kontekst xətalarında heç bir kontekst mutasiyası olmamalıdır.

**Müstəqil oracle:** Rust testində factoradic-dən asılı olmayan leksikoqrafik `next_permutation` və birbaşa massiv indekslənməsi; ayrıca Python oracle-da `itertools.permutations` və birbaşa SAVE düsturu. Production helper və ya başqa budaq fixture-ləri oracle kimi istifadə edilmir.

**Qəbul ölçüləri:** 720 sıra; 4320 alias mövqeyi; 2160 aktiv pour; 2160 sıfır mövqe; Stage18 legacy nəticəsi normative nəticədən 714 halda fərqli və 6 halda bərabər; PATCH09 corrected nəticəsi 720/720 normative bərabər. Format, all-targets, Python oracle, invalid-input/atomicity testləri və Stage18 legacy strict-RED marker-i qorunmalıdır.

**Əhatə xaricində:** Stage20/stirring, production calendar entrypoint, Cargo dependency dəyişiklikləri, main/merge/release. PATCH09 yalnız ayrıca Stage19 namizədi kimi icra ediləcək.

STAGE19_CLOSURE=NOT_CLAIMED
PATCH09_IMPLEMENTED=NO
