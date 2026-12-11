# Mərhələ 26 / DISCOVERY13 — qərəzli modulo seçiminin aşkarlanması

PROJECT_ID=PC-BRANCH-RUST-AZERBAIJANI
STAGE26_NUMBER=26
STAGE26_KIND=DISCOVERY13
STAGE26_CONTRACT_STATUS=OPENED_NOT_STARTED
STAGE26_CLOSURE=NOT_CLAIMED
STAGE26_BASE_HEAD=e4c939bc1a7e6ae3b676f6e995eeac93f50f0018
STAGE25_TRANSITION_CI=PASS
CURRENT_STAGE_REMAINS=25
LAST_COMPLETED_STAGE=25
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

Stage26 QA namizədini, müstəqil oracle-ı və ayrıca strict-RED icrasını yaratmaq; bu mərhələ qəbul edilmədən Stage27/PATCH13 koduna keçməmək.
