# Mərhələ 26 / DISCOVERY13 — qərəzli modulo seçiminin aşkarlanması

PROJECT_ID=PC-BRANCH-RUST-AZERBAIJANI
STAGE26_NUMBER=26
STAGE26_KIND=DISCOVERY13
STAGE26_CONTRACT_STATUS=ACCEPTED
STAGE26_CLOSURE=ACCEPTED
STAGE26_CANDIDATE_CI_HEAD=54a7a467201e9acfab4a94b32c7f911c8ff0a10d
STAGE26_CI_RUN=48896243951
STAGE26_CI_JOB=150375384200
STAGE26_ARTIFACT_ID=16581105360
STAGE26_ARTIFACT_BYTES=377751
STAGE26_ARTIFACT_SHA256=19ee8ac07ae7cdb6fa76f8ea07ce6c567e3780ca959105432c52d8b81693f049
STAGE26_ARTIFACT_ZIP_CRC=26/26
STAGE26_ARTIFACT_MANIFEST=25/25
STAGE26_TOOLCHAIN=rustc_1.100.1_cargo_1.100.1_python_3.12.3
STAGE26_WORKSPACE_FORMAT=PASS
STAGE26_QA_FORMAT=PASS
STAGE26_WORKSPACE_EXIT=0
STAGE26_QA_EXIT=0
STAGE26_WORKSPACE_CARGO_LOCK_SHA256=590cb39705c2f713a3ecb16015a07b9791d9c1471c4be35624c3031e587989ad
STAGE26_ROOT_CARGO_LOCK=ABSENT_IN_GIT_TREE
STAGE26_STRICT_RED_EXIT=101
STAGE26_NAMES_LOCK_RUN=48896243936
STAGE26_NAMES_LOCK_JOB=150375384222
STAGE26_NAMES_LOCK_RESULT=COMPLETED_SUCCESS
STAGE26_BASE_HEAD=e4c939bc1a7e6ae3b676f6e995eeac93f50f0018
STAGE25_TRANSITION_CI=PASS
CURRENT_STAGE=26
LAST_COMPLETED_STAGE=26
PATCH13_IMPLEMENTED=NO
WIDE_SELECTION_MODIFIED=NO
PRODUCTION_ENTRYPOINT=UNCHANGED
MAIN_MERGE_RELEASE=NOT_PERFORMED

## 1. Məqsəd və sərhəd

Bu mərhələnin məqsədi qısa seçim yolunda köhnə modulo xəritələməsinin yaratdığı dəqiq paylanma qərəzini aşkar etmək və müstəqil riyazi oracle ilə sübut etməkdir. Bu, yalnız DISCOVERY13 mərhələsidir. PATCH13 düzəlişi burada tətbiq edilmir.

Namizəd yalnız ayrıca QA sahəsində yaradılmalıdır: qa/stage26_biased_modulo/. İstehsal mənbələri, mövcud biasedLegacyPick davranışı, əsas giriş nöqtəsi və mövcud Cargo asılılıqları dəyişdirilməməlidir. Başqa budaqdan kod və ya fixture köçürülməməlidir.

Bu müqavilə ilkin 06-implementation-prompt.md spesifikasiyasının M_OLD, cavab halqası, köhnə modulo seçicisi və qısa seçim bölmələrinə əsaslanır. Mərhələ xəritəsində 26 DISCOVERY13, 27 isə PATCH13-dür.

## 2. Dəyişməz riyazi model

M = M_OLD = 2^127 - 1.

Giriş sahəsi:
- 1 <= N <= M;
- 1 <= first <= M;
- step ∈ {-1, +1}.

Eyni cavab halqasının k-cı elementi:

x_k = 1 + regularMod(first - 1 + step * k, M).

regularMod nəticəsi həmişə 0..M-1 intervalında olmalıdır; mənfi operandların dilə məxsus qalıq davranışına etibar edilməməlidir. İmtina zamanı yeni axın, yeni seed və ya yeni first yaradılmır: yalnız eyni halqada k bir vahid artırılır, step dəyişməz qalır.

Köhnə seçici:

biasedLegacyPick(x, N) = regularMod(x - 1, N) + 1.

q = floor(M / N), r = M mod N, limit = q * N.

Bütün x ∈ {1, ..., M} qiymətləri köhnə seçicidən keçirildikdə, nəticə j üçün dəqiq preimage sayı:

count(j) = q + 1, əgər 1 <= j <= r;
count(j) = q, əgər r < j <= N.

Deməli, r > 0 olduqda paylanma qərəzlidir. Bu, statistik nümunə deyil, tam tamədədli sayma sübutudur.

Xüsusi şahid:
- N=5 üçün r=2, limit=M-2;
- köhnə seçicinin dəqiq sayları [q+1, q+1, q, q, q] olur;
- ilk iki nəticə qalan üç nəticədən bir əlavə ilkin qiymət alır.

Nəzarət halları:
- N=1: r=0, qərəz yoxdur;
- N=M: r=0, qərəz yoxdur;
- N=2: r=1;
- N=3: r=1;
- N=M-1: r=1.

## 3. İmtina sərhədinin və halqanın yoxlanması

PATCH13 üçün normativ qısa-seçim istinadı belədir: limit=floor(M/N)*N; eyni halqadan x_k alınır; yalnız x_k <= limit olduqda biasedLegacyPick(x_k,N) çağırılır. x_k > limit olduqda eyni halqada növbəti k qiymətinə keçilir. Bu alqoritm bu mərhələdə istehsala və ya namizəd seçiciyə tətbiq edilmir; yalnız gələcək PATCH13 üçün müqayisə istinadı kimi sənədləşdirilir.

Mütləq sərhəd halları:
- x=limit qəbul edilir;
- x=limit+1 rədd edilir;
- N=5, first=M, step=+1: əvvəl M rədd edilir, sonra halqanın sarılması ilə 1 qəbul edilir;
- N=5, first=M, step=-1: M və M-1 rədd edilir, M-2 qəbul edilir;
- N=2, first=M, step=-1: M rədd edilir, M-1 qəbul edilir;
- N=1 və N=M üçün limit=M, buna görə imtina baş verməməlidir.

Testlər həm step=+1, həm də step=-1 istiqamətini, halqanın sarılmasını və imtina zamanı istiqamətin dəyişməməsini yoxlamalıdır.

## 4. Test və oracle müqaviləsi

1. Rust namizədi yalnız qa/stage26_biased_modulo/ daxilində olmalıdır.
2. Normal testlər N=1, 2, 3, 5, M-1, M üçün q, r, limit və dəqiq paylanma saylarını yoxlamalıdır.
3. N=5 üçün [q+1, q+1, q, q, q] nəticəsi ayrıca şahid kimi çap edilməlidir.
4. Müstəqil oracle.py Python-un dəqiq tamədədlərindən və ayrıca divmod(M,N) hesabından istifadə etməlidir. Oracle Rust namizəd kodunu idxal etməməli, işə salmamalı və onun köməkçi funksiyalarını təkrar istifadə etməməlidir. Nəhəng halqanı enumerasiya etmək, təsadüfi nümunə götürmək və üzən nöqtəli ehtimallardan istifadə etmək qadağandır.
5. Gözlənilən RED ayrıca, ignored test kimi işə salınmalıdır. Test köhnə seçicinin bərabər paylanma verdiyini tələb etməli və N=5 şahidində məhz paylanma uyğunsuzluğuna görə uğursuz olmalıdır. Marker: DISCOVERY13_BIASED_MODULO_SELECTION; gözlənilən çıxış kodu: 101. Kompilyasiya xətası, panic, timeout və ya çatışmayan fixture RED sübutu sayılmır.
6. Normal all-targets icrası gözlənilən RED testini avtomatik işə salmamalıdır; RED ayrıca dəqiq test adı ilə başladılmalıdır.
7. Toolchain rustc/cargo 1.100.1 olmalıdır; format, workspace all-targets, ayrıca QA crate, oracle və strict-RED nəticələri ayrı qeydə alınmalıdır.

## 5. Qəbul meyarları

- Rust format yoxlaması uğurludur.
- Workspace cargo test --all-targets və ayrıca Stage26 QA crate testləri uğurludur.
- Müstəqil oracle bütün N və sərhəd şahidlərini dəqiq təsdiqləyir.
- Strict RED yalnız qərəzli paylanma səbəbindən markerlə exit 101 verir.
- Sübut ZIP-i identity, toolchain, əmrlər, stdout/stderr, oracle, strict-RED nəticəsi, yekun nəticə və SHA256 manifestini ehtiva edir; ZIP CRC, manifest və arxiv SHA256 müstəqil yoxlanılır.
- İstehsal mənbəyi, mövcud seçici, əsas giriş nöqtəsi və Cargo asılılıqları dəyişməz qalır.

Bütün meyarlar sübut olunana qədər STAGE26_CLOSURE=NOT_CLAIMED saxlanılır. Bu müqavilənin yaradılması Native PASS və ya Stage26 qəbul qərarı deyil.

## 6. Əhatədən kənar olanlar

- N > M geniş seçim yolu bu mərhələyə daxil deyil və dəyişdirilməməlidir.
- Geniş yolun “bərabər seçim” qeydi ehtimal baxımından bərabər paylanma iddiası kimi şərh edilməməli və “düzəldilməməlidir”.
- PATCH13 rejection düzəlişi, istehsal inteqrasiyası, əsas budağa birləşdirmə, merge və release bu mərhələyə daxil deyil.

## 7. Növbəti addım

Stage26/DISCOVERY13 qəbul edildi. Növbəti mərhələ Stage27/PATCH13 müqaviləsini açmaq, rejection dövrünün giriş/çıxış, eyni halqada davametmə, sərhəd, dayandırma və differential-test şərtlərini dəqiqləşdirməkdir. PATCH13 istehsal kodu hələ tətbiq edilməyib; bu mərhələnin qəbul qeydi Stage27 tətbiqinə özü-özlüyündə icazə sərhədini genişləndirmir.

## 8. Baza yoxlaması və QA namizədinin hazırlanması

STAGE25_TRANSITION_RECHECKS=4/4_COMPLETED_SUCCESS
STAGE26_EXECUTION_BASE_HEAD=4d720705cc7e41b078094f84207004ec476fe3d3
STAGE26_BASELINE_CI_RECHECKS=3/3_COMPLETED_SUCCESS
STAGE26_BASELINE_NAMES_LOCK_RUN=48857195614
STAGE26_BASELINE_NAMES_LOCK_JOB=150238045715
STAGE26_BASELINE_NAMES_LOCK_RESULT=COMPLETED_SUCCESS
STAGE26_BASELINE_STAGE23_RUN=48857195619
STAGE26_BASELINE_STAGE23_JOB=150238044950
STAGE26_BASELINE_STAGE23_ARTIFACT_ID=16562320659
STAGE26_BASELINE_STAGE23_ARTIFACT_BYTES=1243494
STAGE26_BASELINE_STAGE23_ARTIFACT_SHA256=7a2501d550ab0f432f3f5c3f01d6e39c4bb7a03bdee547eda24aa612f429f5b0
STAGE26_BASELINE_STAGE23_ZIP_CRC=16/16
STAGE26_BASELINE_STAGE23_MANIFEST=15/15
STAGE26_BASELINE_STAGE23_REGRESSION=PASS
STAGE26_BASELINE_STAGE23_CLOSURE_CLAIMED=NO
STAGE26_BASELINE_STAGE24_RUN=48857195628
STAGE26_BASELINE_STAGE24_JOB=150238045566
STAGE26_BASELINE_STAGE24_ARTIFACT_ID=16560319942
STAGE26_BASELINE_STAGE24_ARTIFACT_BYTES=1609724
STAGE26_BASELINE_STAGE24_ARTIFACT_SHA256=57db842bba0d8e20660c3b635fce61c3a8f93bad19d41fb2b80f1f9089df55f3
STAGE26_BASELINE_STAGE24_ZIP_CRC=24/24
STAGE26_BASELINE_STAGE24_MANIFEST=23/23
STAGE26_BASELINE_STAGE24_CLOSURE=ACCEPTED
STAGE26_CANDIDATE_STATUS=CI_PASS_VERIFIED
STAGE26_CANDIDATE_SCOPE=QA_ONLY
STAGE26_QA_PATH=qa/stage26_biased_modulo/
STAGE26_ORACLE_PATH=qa/stage26_biased_modulo/oracle.py
STAGE26_STRICT_RED_MARKER=DISCOVERY13_BIASED_MODULO_SELECTION
STAGE26_EXPECTED_RED_EXIT=101
STAGE26_NATIVE=PASS
STAGE26_ORACLE=PASS
STAGE26_STRICT_RED=CONFIRMED_EXIT101
STAGE26_CLOSURE=NOT_CLAIMED
PATCH13_IMPLEMENTED=NO
WIDE_SELECTION_MODIFIED=NO
PRODUCTION_ENTRYPOINT=UNCHANGED
MAIN_MERGE_RELEASE=NOT_PERFORMED

İlkin QA namizədinin baza HEAD-i 4d720705 idi; bu, Stage25 keçidinin e4c939 əsasından sonrakı iki sənəd/CI qapısı commit-indən sonra gəlirdi. Həmin aralıqda src/, tests/, kök Cargo.toml və Cargo.lock dəyişməyib. Stage25 auditində e4c939 üzərində dörd keçid təkrarının tamamlanması və uğurlu nəticələri qeydə alınıb. 4d720705 üzərində adlar kilidi, Stage23 regressiyası və Stage24 qəbul qapısı ayrıca tamamlandı; Stage23 təkrar artefaktı yeni bağlanma iddiası vermir, əvvəlki qəbul edilmiş Stage23 vəziyyəti saxlanılır.

Namizəd yalnız qa/stage26_biased_modulo/ daxilində köhnə modulo xəritələməsini, tam sayma düsturunu və eyni halqanın sərhəd şahidlərini yoxlayır. PATCH13 rejection seçicisi, istehsal kodu, geniş seçim yolu və Cargo asılılıqları dəyişdirilməyib. Bu paraqraf ilkin hazırlanma vəziyyətini təsvir edir; sonrakı CI nəticələri və qəbul qeydi bölmələr 9–13-dədir.


## 9. İlk namizəd icrası və sübut edilmiş format düzəlişi

STAGE26_FIRST_CI_RUN=48870037623
STAGE26_FIRST_CI_JOB=150283724801
STAGE26_FIRST_CI_ARTIFACT_ID=16567191946
STAGE26_FIRST_CI_ARTIFACT_BYTES=3421
STAGE26_FIRST_CI_ARTIFACT_SHA256=08a588619ea5a0c93039c4e74b88988ed7c5a759de4765b7990733b192fbcf25
STAGE26_FIRST_CI_ZIP_CRC=14/14
STAGE26_FIRST_CI_MANIFEST=13/13
STAGE26_FIRST_CI_WORKSPACE_FORMAT=PASS
STAGE26_FIRST_CI_QA_FORMAT=FAIL_ONE_ASSERT_EQ_LAYOUT
STAGE26_FIRST_CI_WORKSPACE_NATIVE=NOT_RUN
STAGE26_FIRST_CI_QA_NATIVE=NOT_RUN
STAGE26_FIRST_CI_ORACLE=NOT_RUN
STAGE26_FIRST_CI_STRICT_RED=NOT_RUN
STAGE26_ROOT_CARGO_LOCK=ABSENT
STAGE26_FIRST_CI_FAILURE=ONLY_QA_RUSTFMT_BEFORE_NATIVE

İlk namizəd run-u 89cec6d6e9130f60846784d312953dffe19bbe83 başlığında tamamlandı/uğursuz oldu. Arxiv CRC 14/14, daxili manifest 13/13 yoxlamasından keçdi. Format fərqi yalnız tests/discovery13.rs faylında assert_eq! arqumentlərinin bir sətirdə yerləşdirilməsi idi; mənbə tokenləri və test məntiqi dəyişdirilmir. Workspace format exit0, QA format exit1; buna görə workspace/QA Native, oracle və strict-RED işə düşmədi. Kök Cargo.lock Git ağacında mövcud deyil; əvvəlki source-pins addımı bu yoxluğu fatal git rev-parse mesajı ilə göstərirdi, lakin addımın çıxış kodunu pozmurdu. Növbəti workflow düzəlişi bu vəziyyəti açıq şəkildə Cargo.lock=ABSENT kimi qeydə alır.


## 10. İkinci namizəd icrası və workspace lock düzəlişi

STAGE26_SECOND_CI_RUN=48895275768
STAGE26_SECOND_CI_JOB=150372041530
STAGE26_SECOND_CI_ARTIFACT_ID=16579703986
STAGE26_SECOND_CI_ARTIFACT_BYTES=3793
STAGE26_SECOND_CI_ARTIFACT_SHA256=54e232cbe502a220c2a56ef817df3aaf51e52c94d9a2fcbe0a7d78a9f1c69e2f
STAGE26_SECOND_CI_ZIP_CRC=17/17
STAGE26_SECOND_CI_MANIFEST=16/16
STAGE26_SECOND_CI_FORMAT=PASS
STAGE26_SECOND_CI_WORKSPACE_EXIT=101
STAGE26_SECOND_CI_FAILURE=ROOT_CARGO_LOCK_MISSING_WITH_LOCKED_FLAG
STAGE26_SECOND_CI_QA_NATIVE=NOT_RUN
STAGE26_SECOND_CI_ORACLE=NOT_RUN
STAGE26_SECOND_CI_STRICT_RED=NOT_RUN
STAGE26_ROOT_CARGO_LOCK_POLICY=GENERATE_AND_CAPTURE_DURING_WORKSPACE_TEST

İkinci namizəd run-u eeb110ffc7dbea92bd389c3fa349f8573f191d04 başlığında tamamlandı/uğursuz oldu. Arxiv CRC 17/17, daxili manifest 16/16 yoxlamasından keçdi. Hər iki format yoxlaması exit0 verdi. Workspace test isə exit101 ilə dayandı: kök Cargo.lock repozitoriyada yoxdur və --locked parametrinə görə Cargo onu yarada bilmədi. Bu, test uğursuzluğu deyil, testdən əvvəlki lockfile müqaviləsinin uyğunsuzluğudur; QA crate, oracle və strict-RED icrası başlamadı. Workflow indi workspace cargo test-i --locked olmadan işlədir və uğurlu olduqda yaranmış Cargo.lock-u workspace-Cargo.lock adı ilə sübut arxivinə köçürür. QA crate-in öz izlənən Cargo.lock faylı üçün --locked saxlanılır. İstehsal mənbələri dəyişdirilmir.


## 11. Üçüncü namizəd icrası və oracle çıxış müqaviləsi düzəlişi

STAGE26_THIRD_CI_RUN=48895574901
STAGE26_THIRD_CI_JOB=150373073629
STAGE26_THIRD_CI_ARTIFACT_ID=16578454884
STAGE26_THIRD_CI_ARTIFACT_BYTES=375635
STAGE26_THIRD_CI_ARTIFACT_SHA256=916350c450c0320d5b7d27d7aebf37471f7757b84ffd0c58c7c810e8b69759f3
STAGE26_THIRD_CI_ZIP_CRC=22/22
STAGE26_THIRD_CI_MANIFEST=21/21
STAGE26_THIRD_CI_WORKSPACE_FORMAT=PASS
STAGE26_THIRD_CI_QA_FORMAT=PASS
STAGE26_THIRD_CI_WORKSPACE_EXIT=0
STAGE26_THIRD_CI_WORKSPACE_LOCK_SHA256=590cb39705c2f713a3ecb16015a07b9791d9c1471c4be35624c3031e587989ad
STAGE26_THIRD_CI_QA_EXIT=0
STAGE26_THIRD_CI_ORACLE=FAIL_CASE_N1_PREFIX_AND_DOMAIN_MARKER_MISSING
STAGE26_THIRD_CI_STRICT_RED=NOT_RUN

Üçüncü namizəd run-u 305fcfbb9bff12c74b7e4c78b969be0f76d0e02a başlığında tamamlandı/uğursuz oldu. Hər iki format yoxlaması və workspace/QA all-targets testləri exit0 verdi. Workspace lockfile yaradıldı, 1128 baytlıq evidence/workspace-Cargo.lock kimi saxlanıldı; SHA256 yuxarıda qeydə alınıb. Arxiv CRC 22/22, daxili manifest 21/21 yoxlamasından keçdi. Oracle ilk N=1 sətrini Cargo test prefiksinə görə tanımadı; əlavə olaraq müqavilənin tələb etdiyi STAGE26_DOMAIN_AND_MAPPING=PASS marker-i Rust testlərində yox idi. Bu parser/fixture müqaviləsi uyğunsuzluğudur, paylanma hesablaması üzrə uğursuz Rust testi deyil. Strict-RED oracle uğursuz olduğuna görə başlamadı. Növbəti namizəd düzəlişi marker sətirlərini normallaşdırır, giriş sahəsi və köhnə xəritələmə üçün ayrıca test əlavə edir və sərhəd müqayisəsini birbaşa boolean predicate ilə yoxlayır.


## 12. Dördüncü namizəd icrası və strict-RED çıxış yoxlayıcısının düzəlişi

STAGE26_FOURTH_CI_RUN=48895956474
STAGE26_FOURTH_CI_JOB=150374396246
STAGE26_FOURTH_CI_ARTIFACT_ID=16581095033
STAGE26_FOURTH_CI_ARTIFACT_BYTES=377760
STAGE26_FOURTH_CI_ARTIFACT_SHA256=ac3ac1053a3a04bb54e04dae17e3ab24508b566113028215a49bebf45c04a39b
STAGE26_FOURTH_CI_ZIP_CRC=26/26
STAGE26_FOURTH_CI_MANIFEST=25/25
STAGE26_FOURTH_CI_FORMAT=PASS
STAGE26_FOURTH_CI_WORKSPACE_NATIVE=PASS
STAGE26_FOURTH_CI_QA_NATIVE=PASS
STAGE26_FOURTH_CI_ORACLE=PASS
STAGE26_FOURTH_CI_STRICT_RED_EXIT=101
STAGE26_FOURTH_CI_STRICT_RED_MARKER=PASS
STAGE26_FOURTH_CI_ASSERTION=EXPECTED_DISTRIBUTION_MISMATCH
STAGE26_FOURTH_CI_WORKFLOW=FAIL_GREPLINE_LAYOUT_ONLY
STAGE26_CLOSURE=NOT_CLAIMED

Dördüncü namizəd run-u 5f94c98d76ec440c93338207468798309679deb1 başlığında tamamlandı/uğursuz oldu. Hər iki format, workspace all-targets, Stage26 QA all-targets və müstəqil oracle uğurludur. Strict-RED əmri exit101 verdi; çıxışda dəqiq marker, test adı və assertion mismatch mövcuddur. Arxiv CRC 26/26 və daxili manifest 25/25 yoxlamasından keçdi. İş axınının uğursuz addımı yalnız grep yoxlamasıdır: Cargo test çərçivəsi test adını/markerini bir sətirdə, FAILED sözünü növbəti ayrıca sətirdə verir. Workflow indi test adını və ayrıca FAILED sətrini müstəqil yoxlayır. Bu düzəliş yalnız CI sübut yoxlayıcısına aiddir; Rust istehsal mənbəyi və QA hesablaması dəyişmir. Stage26 qəbul edilməyib; yeni run-un tamamlanmış nəticəsi və artefaktı gözlənilir.


## 13. Stage26/DISCOVERY13 qəbul qeydi

STAGE26_ACCEPTANCE_DATE=2026-12-12
STAGE26_ACCEPTED_CANDIDATE_HEAD=54a7a467201e9acfab4a94b32c7f911c8ff0a10d
STAGE26_ACCEPTANCE_CI_RUN=48896243951
STAGE26_ACCEPTANCE_CI_JOB=150375384200
STAGE26_ACCEPTANCE_ARTIFACT_ID=16581105360
STAGE26_ACCEPTANCE_ARTIFACT_BYTES=377751
STAGE26_ACCEPTANCE_ARTIFACT_SHA256=19ee8ac07ae7cdb6fa76f8ea07ce6c567e3780ca959105432c52d8b81693f049
STAGE26_ACCEPTANCE_ZIP_CRC=26/26
STAGE26_ACCEPTANCE_MANIFEST=25/25
STAGE26_ACCEPTANCE_FORMAT=WORKSPACE_AND_QA_PASS
STAGE26_ACCEPTANCE_NATIVE=WORKSPACE_AND_QA_EXIT0
STAGE26_ACCEPTANCE_ORACLE=PASS_CASES6_N5_2_2_1_1_1
STAGE26_ACCEPTANCE_STRICT_RED=CONFIRMED_EXIT101_WITH_MARKER_AND_ASSERTION
STAGE26_ACCEPTANCE_NAMES_LOCK=48896243936_COMPLETED_SUCCESS
STAGE26_ACCEPTANCE_PRODUCTION_DIFF=NONE
STAGE26_ACCEPTANCE_PATCH13_IMPLEMENTED=NO
STAGE26_ACCEPTANCE_WIDE_SELECTION_MODIFIED=NO
STAGE26_ACCEPTANCE_MAIN_MERGE_RELEASE=NOT_PERFORMED

Namizəd run, job və artefakt API metadatası ilə tutuşduruldu; faktiki ZIP 377751 bayt, SHA256 19ee8ac07ae7cdb6fa76f8ea07ce6c567e3780ca959105432c52d8b81693f049, CRC 26/26 və manifest 25/25 müstəqil yoxlamadan keçdi. Artifact identity layihə/budaq/SHA ilə dəqiq uyğundur; rustc/cargo 1.100.1, Python 3.12.3. Workspace və ayrıca QA format exit0, workspace və QA all-targets exit0, Python oracle PASS, strict-RED exit101; RED çıxışı gözlənilən bərabər paylanma assertion uyğunsuzluğunu və marker-i ehtiva edir. Kök Cargo.lock git ağacında yoxdur; iş zamanı yaradılan lockfile evidence/workspace-Cargo.lock kimi saxlanıb. Source pins və workflow qapısı istehsal src/, tests/, Cargo.toml/Cargo.lock və əsas giriş nöqtəsinin dəyişmədiyini təsdiqləyir. Canonical Names Lock run 48896243936 də completed/success-dir.

Dörd uğursuz namizəd cəhdi format, kök lockfile, oracle marker/prefix və strict-RED grep yoxlayıcısında aşkar edilən konkret uyğunsuzluqları üzə çıxardı; hər biri yalnız müşahidə edilmiş səbəb üzrə düzəldildi. Son namizəd run bütün qəbul meyarlarını keçdi. Stage26/DISCOVERY13 qəbul edildi. Stage27/PATCH13 yalnız ayrıca müqavilə və mərhələ işi kimi növbəti addımdır; PATCH13 bu qəbulda tətbiq edilməyib.
