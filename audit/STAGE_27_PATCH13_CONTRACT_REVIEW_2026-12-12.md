# Stage27/PATCH13 — rəddetmə halqasının riyazi yoxlaması

PROJECT_ID=PC-BRANCH-RUST-AZERBAIJANI
STAGE27_NUMBER=27
STAGE27_KIND=PATCH13
REVIEW_BASE_HEAD=f8d48491d92d8f0fe932eba6b336ce650cd3cf80
STAGE26_CLOSURE=ACCEPTED
STAGE27_CONTRACT_STATUS=DECISION_REQUIRED
PATCH13_IMPLEMENTED=NO
PRODUCTION_SOURCE_CHANGED=NO
MAIN_MERGE_RELEASE=NOT_PERFORMED

## 1. Məqsəd və sərhəd

Bu qeyd Stage27/PATCH13 müqaviləsini açmazdan əvvəl ilkin spesifikasiyadakı qısa seçim rəddetmə dövrünün həqiqətən modulo qərəzini aradan qaldırıb-qaldırmadığını yoxlayır. Bu, yalnız riyazi və müqavilə yoxlamasıdır: istehsal kodu, legacy seçici, cavab axını, dispatcher və ictimai giriş nöqtəsi dəyişdirilmir.

İlkin `06-implementation-prompt.md` sənədinin 8–9-cu bölmələri `askWithDirectionPatch` nəticəsində `first` və `step∈{-1,+1}` yaradır, `ringAnswer(stream, offset)` ilə eyni halqada irəliləyir və yalnız `x<=limit` olduqdan sonra `biasedLegacyPick` çağırır. Yeni müstəqil təsadüfi seçim və ya yeni seed nəzərdə tutulmur.

## 2. Yoxlanılan alqoritm

```text
M = 2^127 - 1
q = floor(M / N)
r = M mod N
L = q * N = M - r

ringAnswer(stream, offset)
    = 1 + regularMod(first - 1 + step * offset, M)

patchedSmallPick(stream, N):
    offset = 0
    x = ringAnswer(stream, offset)
    while x > L:
        offset = offset + 1
        x = ringAnswer(stream, offset)
    return biasedLegacyPick(x, N)
```

Giriş sahəsi: `1<=N<=M`, `1<=first<=M`, `step∈{-1,+1}`. İmtina zamanı eyni `first`, eyni `step` və eyni cavab halqası saxlanılır.

## 3. Dəqiq paylanma təhlili

Aşağıdakı təhlil Stage26-da istifadə edilən eyni modelə əsaslanır: `first` qiymətləri `1..M` sahəsində bərabər ilkin çəkiyə malikdir.

`1..L` intervalında hər `j∈1..N` nəticəsinin dəqiq `q` ilkin qiyməti var, çünki `L=qN` və köhnə seçici bu intervalda hər N qiymətdən bir dövr edir.

Rədd edilən quyruq `L+1..M` tam `r` qiymətdən ibarətdir.

- `step=+1` olduqda quyruqdakı hər başlanğıc qiyməti ardıcıl artaraq M-dən sonra 1-ə sarılır. İlk qəbul edilən qiymət hamısı üçün 1-dir. Nəticə sayları `[q+r,q,...,q]` olur.
- `step=-1` olduqda quyruqdakı hər başlanğıc qiyməti azalan istiqamətdə L-ə çatır. `biasedLegacyPick(L,N)=N`. Nəticə sayları `[q,...,q,q+r]` olur.
- `step` quyruqdakı `first` qiymətindən asılı olaraq dəyişirsə, `a` quyruq başlanğıcının müsbət, `r-a` başlanğıcın mənfi istiqamət seçdiyini götürək. Saylar `[q+a,q,...,q,q+(r-a)]` olur. `r>0` olduqda ən azı bir kənar nəticə artıq çəki alır.

Deməli, `r>0` olduqda bu ardıcıl halqa rəddetməsi bərabər paylanma yaratmır. Yalnız `r=0` olduqda ilkin modulo qərəzi onsuz da yoxdur.

### N=5 şahidi

`M mod 5 = 2`, yəni `r=2` və `L=M-2`.

- Sabit müsbət istiqamət: `[q+2,q,q,q,q]`.
- Sabit mənfi istiqamət: `[q,q,q,q,q+2]`.
- İstiqamət iki rədd edilmiş başlanğıc arasında bölünsə belə, əlavə çəki yalnız ilk və ya son nəticəyə düşür; bütün beş nəticə bərabər olmur.

Bu nəticə kompilyasiya və ya test mühiti fərziyyəsi deyil; halqanın dəqiq preimage sayından çıxır.

## 4. Nəticənin düzgün şərhi

Stage26-nın köhnə `biasedLegacyPick` funksiyası üçün dəqiq preimage hesabı doğrudur. Lakin Stage26 auditində Stage27 üçün göstərilən “eyni halqada növbəti qiymətə keç” addımı bu qərəzi aradan qaldırmır; rədd edilmiş başlanğıcları halqanın sərhədindəki bir və ya iki nəticəyə cəmləyir.

İlkin spesifikasiya `first` və `step`-in deterministik hesablanmasını göstərir, lakin onların bütün mümkün girişlər üzərindəki ehtimal paylanmasını ayrıca sübut etmir. Buna görə faktiki `askWithDirectionPatch` çıxışlarının paylanması barədə əlavə sübut olmadan “tam bərabər seçim” iddiası da əsaslandırılmır.

## 5. Uyğunsuz tələblər

Hazırkı məhdudiyyətlər iki iddianı eyni vaxtda tələb edir:

1. İmtina zamanı müstəqil yeni təsadüfi qiymət götürülməsin; eyni `first/step` cavab halqası irəli aparılsın.
2. `r>0` olduqda nəticə tam bərabər paylansın.

Yuxarıdakı sayma sübutu göstərir ki, eyni halqada ilk qəbul edilən qiyməti götürən konkret alqoritm bu iki tələbi birlikdə ödəmir.

Standart qərəzsiz rəddetmə seçimi hər rədddən sonra eyni PRNG vəziyyətindən növbəti müstəqil uniform namizədi götürməyi tələb edir; seed-i yeniləmək tələb olunmur, lakin bu, “yeni müstəqil seçim yoxdur” məhdudiyyətini dəyişdirir.

## 6. Sahib qərarı tələb olunan məsələ

İstehsal PATCH13 kodu yazılmazdan əvvəl aşağıdakı ziddiyyəti həll etmək lazımdır:

- **Halqa qaydasını saxla:** ilkin spesifikasiyadakı deterministik irəliləməni olduğu kimi tətbiq et, lakin `r>0` üçün qərəzin aradan qalxdığını iddia etmə və qəbul meyarını buna uyğun yenidən müəyyənləşdir.
- **Qərəzsizliyi saxla:** eyni PRNG vəziyyətindən yeni uniform namizəd götürməyə icazə ver; seed yenilənməsin, amma müstəqil yenidənçəkmə qadağası dəyişdirilsin.
- **Mövcud mənbə paylanmasını sübut et:** `askWithDirectionPatch` tərəfindən yaradılan `(first,step)` cütlərinin faktiki paylanmasını ayrıca sübut et və yalnız həmin modelə uyğun seçim qaydasını müəyyənləşdir.

Hazırkı sahib məhdudiyyəti müstəqil yeni təsadüfi seçimə icazə vermir. Buna görə bu qeyd heç bir variantı sahibin əvəzinə seçmir. Qərar alınana qədər PATCH13 istehsal kodu tətbiq edilmir.

## 7. Yoxlanılmış sübutlar

### Stage25 keçidinin dörd təkrar yoxlaması

- Stage18: run `48833140972`, job `150152652552`, artifact `16548477291`, ZIP SHA256 `69dd6a4ce881ac1158b48426e4622faa82b5969452f70752cc68cbdcd11016da`; CRC 10/10. Native, oracle və strict-RED nəticələri log/artefaktda yoxlanıldı.
- Stage23: run `48833141114`, job `150152653851`, artifact `16550480908`, ZIP SHA256 `69f6a27edcbe56f5b5002e5a35bfabef1044890a3b1d72ae0c5c50ba2c23c3a5`; CRC 16/16, manifest 15/15, müstəqil oracle PASS.
- Stage24: run `48833141166`, job `150152653268`, artifact `16550231149`, ZIP SHA256 `03e879319bc1b42780d34f1486f23f59ae96255bef802c192e0c602885b57da2`; CRC 24/24, manifest 23/23, Native/matrix PASS və strict-RED exit 101.
- Canonical Names Lock: run `48833141107`, job `150152652820`; log `e4c939bc1a7e6ae3b676f6e995eeac93f50f0018` HEAD-ində `CANONICAL_NAMES_LOCK.sha256` yoxlamasının uğurla tamamlandığını göstərir.

### Stage26

- Namizəd run/job: `48896243951 / 150375384200`, HEAD `54a7a467201e9acfab4a94b32c7f911c8ff0a10d`.
- Namizəd artefakt: `16581105360`, 377751 bayt, SHA256 `19ee8ac07ae7cdb6fa76f8ea07ce6c567e3780ca959105432c52d8b81693f049`; CRC 26/26, manifest 25/25.
- Namizəd nəticəsi: format=0, workspace=0, QA=0, oracle 6/6 PASS, strict-RED marker ilə exit 101; `PATCH13_IMPLEMENTED=NO`, `PRODUCTION_DIFF_FROM_STAGE26_BASE=NONE`.
- Qəbul yoxlaması run/job: `48896894680 / 150377640986`; artefakt `16581265937`, 387 bayt, SHA256 `9d2826aa94cf2fcfec4403ee1f67659173dd528ac754c9cf7d368ceeecc93452`. Yoxlama qəbul edilmiş HEAD-i `f8d48491d92d8f0fe932eba6b336ce650cd3cf80` kimi təsdiqləyir.

### Cari HEAD-də əvvəlki mərhələ iş axınları

Stage26 qəbulundan sonra cari HEAD-də köhnə mərhələ iş axınları da işə düşüb və öz dəyişiklik siyahısı qoruyucularında uğursuz olub:

- Stage23: run `48896894631`, job `150377640530`; Stage24–26 faylları “icazəsiz dəyişikliklər” kimi rədd edildi.
- Stage24: run `48896894659`, job `150377641211`; Stage25–26 faylları “artıq” dəyişikliklər kimi rədd edildi.
- Stage25: run `48896894618`, job `150377640692`; dəqiq dəyişiklik siyahısı yoxlaması Stage26 faylları ilə uyğun gəlmədi.

Bunlar Stage26 namizədinin uğursuzluğu deyil; cari mərhələdən sonrakı faylları görən köhnə workflow qoruyucularının uğursuzluqlarıdır. Bu qeyd həmin workflow-ları dəyişmir.

## 8. Cari vəziyyət

```text
STAGE26_CLOSURE=ACCEPTED
CURRENT_STAGE=26
EXPECTED_REPOSITORY_STATE=DISCOVERY13_STAGE26_ACCEPTED_READY_STAGE27
STAGE27_CONTRACT_STATUS=DECISION_REQUIRED
PATCH13_IMPLEMENTED=NO
PRODUCTION_SOURCE_CHANGED=NO
MAIN_MERGE_RELEASE=NOT_PERFORMED
NEXT=OWNER_DECISION_ON_RING_REJECTION_VS_UNIFORMITY
```

Bu sənəd yalnız audit və qərar qapısıdır. Stage27 qəbulunu, Native PASS-ı, istehsal dəyişikliklərini və ya əsas budağa birləşdirməni iddia etmir.
