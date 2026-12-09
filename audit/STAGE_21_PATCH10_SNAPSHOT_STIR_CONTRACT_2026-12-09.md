# Stage21/PATCH10 — sabit snapshot və gecikdirilmiş altı-kasa yazısı müqaviləsi

PROJECT_ID=PC-BRANCH-RUST-AZERBAIJANI
BASE_ACCEPTED_SHA=7f6322c4acae2417b91f742f3a2e8fb0fbeda94f
BASE_STAGE=20
BASE_STAGE_KIND=DISCOVERY10
BASE_STAGE_CLOSURE=ACCEPTED
STAGE21=PATCH10
STAGE21_SCOPE=QA_ONLY_SNAPSHOT_CORRECTION
STAGE21_IMPLEMENTED=NO
STAGE21_CLOSURE=NOT_CLAIMED
HISTORICAL_STAGE20_IMPLEMENTATION=UNCHANGED
POST_STIR12=OUT_OF_SCOPE
ORDER_AT46=OUT_OF_SCOPE
PRODUCTION_ENTRYPOINT=OUT_OF_SCOPE
MAIN_MERGE_RELEASE=OUT_OF_SCOPE

## Məqsəd və əsaslandırma

Stage20/DISCOVERY10 qəsdən səhv olan ardıcıl yerində yazma yolunu sübut edir: hər mövqe hesablandıqdan dərhal sonra nəticə iş massivinə yazılır və növbəti mövqenin oxunuşunu dəyişir. Stage21/PATCH10 həmin qüsuru QA səviyyəsində düzəldir: bütün altı nəticə dəyişməz başlanğıc kasalardan hesablanır, əvvəlcə `pending` massivində saxlanılır, yalnız altı hesablamanın hamısı uğurla bitdikdən sonra fiziki kasalara tətbiq edilir.

Bu mərhələ Stage20-nin tarixi/diagnostik yolunu silmir və ya yenidən etiketləmir. `legacy_in_place_stir` və Stage20-nin mövcud mənbə/test/oracle faylları dəyişməz qalır. PATCH10 ayrıca, yeni QA-only düzəldilmiş yol olmalıdır. İstehsal dispatcher-inə qoşulma bu müqaviləyə daxil deyil.

## Giriş və sələf müqaviləsi

Eyni Stage20/Stage19 sınaq domeni:
- `D`: işarəli, daraldılmayan `BigInt` damcı dəyəri.
- `i`: 1..46 damcı ordinalı.
- `S[1..5]`: beş daş.
- `B[1..6]`: altı fiziki kasanın başlanğıc dəyərləri.
- `A[1..6]`: 1..6-nın dəqiq permutasiyası; mövqedən fiziki kasa identifikatoruna xəritə.
- `P[1..6]`: Stage19/PATCH09 tərəfindən yoxlanmış tökmələr; `P[1..3]` əvvəlki müqavilə ilə hesablanır, `P[4..6]=0`.

Stage08/Stage09/Stage19 sələf müşahidələri və sayğacları mövcud olmalı, eyni D, i, A və girişlərə uyğun gəlməlidir. Təkrar PATCH10 tətbiqi, natamam sələf, uyğunsuz tökmə, səhv ordinal və etibarsız alias rədd edilməlidir.

## Dəqiq snapshot alqoritmi

`M=2^{127}-1`, `SAVE(x)=1+((x-1) mod M)`; qalıq qeyri-mənfidir.

İcra başlamazdan əvvəl `vaultOld = B.clone()` yaradılır. Hesablamanın bütün oxunuşları yalnız `vaultOld`-dan edilir; dövr ərzində `vaultOld` və ilkin `B` dəyişdirilmir. `pending[1..6]` əvvəlcə boş/başlanğıc dəyərlidir.

Hər mövqe `p=1..6` üçün:
- `b=A[p]`, `l=A[((p-2) mod 6)+1]`, `r=A[(p mod 6)+1]`.
- `q=(1,2,3,4,5,1)[p]`.
- `U_p = vaultOld[b] + 2*vaultOld[l] + 3*vaultOld[r] + P[p] + D + S[q]`.
- `pending[p] = SAVE(U_p^2 + 5*vaultOld[l]*vaultOld[r] + i*p)`.

Yalnız bütün altı `pending[p]` hesablandıqdan sonra `after = vaultOld.clone()` yaradılır və hər `p` üçün `after[A[p]]=pending[p]` yazılır. Nəticədə `positions=pending`, `before=vaultOld`, `after` isə altı yeni fiziki kasa dəyəridir. `working[b]`-yə hesablamanın ortasında yazmaq qadağandır.

## Müstəqil oracle və əsas qəbul matrisi

Python oracle yalnız tam ədədlərlə işləyir; Rust namizədindən, Rust test köməkçilərindən və Stage20-nin icra nəticələrindən asılı olmur. O, CI artefaktındakı xam `STAGE21_RAW` sətirlərini ayrıca yenidən hesablamalıdır.

Dəqiq əsas matris:
- 720 leksikoqrafik `A` permutasiyası.
- `D=1..720`, `i=46`, `B=(11,23,37,53,71,97)`, `S=(2,3,5,7,11)`.
- Hər permutasiya üçün altı `pending` dəyəri, altı fiziki `after` dəyəri və Stage19 tökmələri yoxlanır.
- 4,320/4,320 mövqe müstəqil snapshot oracle ilə dəqiq eyni olmalıdır; 720/720 fiziki son massiv oracle ilə eyni olmalıdır.
- Stage20 ardıcıl yerində yazma nəticəsi ilə müqayisədə mövqe fərqləri dəqiq `[0,720,720,720,720,720]`, cəmi 3,600 olmalıdır; birinci mövqe eyni qalır, sonrakı beş mövqe hər permutasiyada fərqlənir.
- 720 fiziki son massiv unikal olmalıdır; xam mövqe nəticələrində 4,181 fərqli tam ədəd gözlənilir.

Müstəqil sərhəd matrisi: `W=2^{300}`; `D∈{-W,0,+W}`; `i∈{1,46}`; `A=(6,1,5,2,4,3)`; `S=(-W,W,0,7,-W)`; `B=(W,-W,0,1,2,3)`. Altı girişin hər biri üçün tökmələr, altı pending nəticəsi və fiziki after massivi oracle ilə dəqiq uyğun olmalıdır.

## Atomiklik və rəddetmə sınaqları

Ən azı aşağıdakı hallar ayrıca sınaqdan keçirilməlidir:
1. Stage08 rank müşahidəsi yoxdur.
2. Stage09 fixed-bowl müşahidəsi yoxdur.
3. Stage19/PATCH09 alias müşahidəsi yoxdur.
4. Sələf sayğaclarından biri çatışmır və ya təkrar artırılıb.
5. Tökmələrin bir elementi dəyişdirilib.
6. Alias-da 0, 7 və ya təkrar fiziki identifikator var.
7. Ordinal 0, 47 və `usize::MAX`-dır.
8. Eyni PATCH10 handler-i ikinci dəfə tətbiq edilir.
9. D, i və ya sələf müşahidələrinin biri bir-biri ilə uyğun gəlmir.

Hər rəddetmədə `MonsterContext`, əvvəlki müşahidələr, metriklər və giriş kasaları bayt/qiymət səviyyəsində dəyişməz qalmalıdır. Uğurlu çağırışda müşahidə və sayğac yalnız altı nəticə tam hazır olduqdan sonra yazılır.

## Kod sərhədləri

İcazəli yeni artefaktlar: ayrıca `src/patch10_snapshot_stir.rs`, `tests/stage21_patch10_snapshot_stir.rs`, `tools/stage21_patch10_oracle.py`, Stage21 audit və zəruri minimal modul qeydiyyatı. Asılılıq artırılması nəzərdə tutulmur.

Aşağıdakılar Stage20 qəbul edilmiş bazası ilə müqayisədə dəyişməz qalmalıdır: `src/discovery10_in_place_stir.rs`, `tests/stage20_discovery10_in_place_stir.rs`, `tools/stage20_discovery10_oracle.py`, Stage19 mənbə/test/oracle faylları, `Cargo.toml` və `Cargo.lock`. PATCH10 `legacy_in_place_stir`-i çağıraraq öz nəticəsini qurmaqla müstəqil hesablamanı saxtalaşdıra bilməz.

## CI və qəbul şərtləri

- `cargo fmt --all -- --check` uğurlu.
- `cargo test --all-targets -- --nocapture` exit 0; Stage01–20 reqressiyası dəyişməz.
- Stage21 Native xam nəticələri 720 sıra və altı sərhəd üçün tamdır.
- Python oracle: `STAGE21_PYTHON=PASS ROWS=720 VALUES=4320 DIFFERENT_FROM_STAGE20=3600 EQUAL=720 PHYSICAL=720 BOUNDARIES=6`.
- PATCH10 snapshot nəticələri 4,320/4,320 və 720/720 dəqiq uyğun gəlir; atomiklik və bütün rəddetmələr PASS.
- Stage20-nin əvvəlki strict RED sübutu (`exit=101`, `DISCOVERY10_IN_PLACE_STIR_DIVERGENCE`) tarixi expected-red kimi saxlanır; PATCH10 üçün bu qüsur düzəldilmiş olmalı və yeni snapshot oracle testləri GREEN olmalıdır.
- Eyni yeni SHA üzrə GitHub Actions run/job/log/artifact tamamlanmış və uğurlu olmalı; `sha.txt`, çıxış kodları, artifact SHA-256, ZIP CRC və xam nəticələr ayrıca yoxlanmalıdır.
- Yalnız bütün şərtlər ödənəndən sonra Stage21 qəbul edilə bilər. Qismən Native və ya Python PASS bütöv Stage21 qəbulunu yaratmır.

## Açıq istisnalar və növbəti addım

Bu müqavilə yalnız Stage20-də aşkar edilmiş altı-kasa ardıcıl yazma qüsurunun QA-only düzəlişidir. `post-stir12`, `orderAt46`/order latch, 12 post-stir dövrü, sonrakı blok hesablaması, istehsal giriş nöqtəsi, Stage22 və sonrakı mərhələlər bu müqavilədə yoxdur. `main`, merge, release və nəşr yoxdur.

Növbəti icazəli iş: bu müqavilə əsasında Stage21/PATCH10 QA-only modulunu, testlərini və müstəqil Python oracle-ını həyata keçirmək; əvvəlcə Stage20 qəbul edilmiş faylların dəyişməzliyini qorumaq.
