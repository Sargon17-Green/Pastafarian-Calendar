# Stage27/PATCH13 — sahibin A qərarı və normativ halqanın birbaşa hesablanması

PROJECT_ID=PC-BRANCH-RUST-AZERBAIJANI
OWNER_DECISION_DATE=2026-12-12
OWNER_DECISION=KEEP_CANONICAL_RING_DOCUMENT_BIAS
STAGE27_EXECUTION_BASE=5538120d4a0cb80d8c709f24896f02043673f92a
STAGE26_CLOSURE=ACCEPTED
STAGE27_SCOPE=QA_ONLY_CANONICAL_SHORT_RING
STAGE27_CLOSURE=NOT_ACCEPTED
PATCH13_IMPLEMENTED=NO
WIDE_SELECTION_MODIFIED=NO
PRODUCTION_ENTRYPOINT=UNCHANGED

Sahib A variantını açıq seçdi: normativ deterministik halqanı və təqvim nəticələrini saxla; qərəzi sənədləşdir. Bu, dəqiq uniformluq iddiasından imtina etməkdir, yeni təsadüfi namizəd, seed, seçim müqaviləsi, geniş seçim və ya tarix dəyişikliyi deyil. Qərar 11 ilə əsaslandırılmış texniki QA icazəlidir.

## Dəqiq müqavilə

M=2^127−1, 1<=first,N<=M, step∈{−1,+1}. L=floor(M/N)N. İlk qəbul edilən qiymət:
- first<=L: x=first, k=0;
- first>L, step=+1: x=1, k=M−first+1;
- first>L, step=−1: x=L, k=first−L.

Rank=1+((x−1) mod N). Aralıq addımların təsiri olmayan saf qısa seçim üçün bu, ilk qəbul edilmiş x və rəddetmə sayını dəqiq saxlayır. k u128 ilə qaytarılır; usize məhdudiyyəti yoxdur. Giriş sahəsindən kənar qiymət rədd edilir. Hələ yalnız ayrıca QA namizədidir; prodüksion inteqrasiya yoxdur.

## Qərəz

M=qN+r. Bərabər first və sabit müsbət istiqamətdə saylar [q+r,q,...,q]; mənfi istiqamətdə [q,...,q,q+r]. N=5, r=2; N=922, r=221. Faktiki sauce tarixlərinə ehtimal ölçüsü verilmədiyindən faktiki təqvim üzrə uniformluq iddia edilmir. Stage26-nın tarixi RED sübutu olduğu kimi saxlanır. Bu qərəz aradan qaldırılmış kimi göstərilmir. Heç bir yeni seçim və ya tarix dəyişikliyi yoxdur.

## QA qapısı

Ayrı asılılıqsız Rust paketi; Rust 1.100.1; format, vahid testlər, bütün m=1..64, hər N/first/step, həqiqi M üçün sərhədlər və sabit seed-lə sınaqlar, doqquz rəddetmə, u64-dən böyük k, müstəqil Python literal dövrü və yönlü məsafə oracle-sı, hər kiçik m/N/step üzrə dəqiq saylar və TV. Mühüm: böyük k üçün literal dövr icra olunmur; riyazi sərhəd və əvvəlki qiymət yoxlanılır. Mənbə, Stage26 paketi, köhnə qəbul və istehsal giriş nöqtəsi dəyişmir. Başqa dillərə tətbiq və geniş seçim bu QA-dan avtomatik çıxmır.

Bir push, attempt1; dəqiq valideyn və fayl siyahısı. Hər əməliyyat vaxt və yaddaşla məhdud; nəticə arxivi SHA256/CRC/manifest ilə ayrıca yoxlanmalıdır. İndiki sənəd yalnız müqavilə və namizəddir, PASS və ya mərhələ qəbulu deyil.
