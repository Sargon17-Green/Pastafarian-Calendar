# Stage27/PATCH13 — qərəzin miqdarı və rəddetmə xərci

PROJECT_ID=PC-BRANCH-RUST-AZERBAIJANI
REVIEW_BASE_HEAD=1c5480c235c7e186ee8bfcc922688c0e048a1510
STAGE26_CLOSURE=ACCEPTED
STAGE27_CONTRACT_STATUS=DECISION_REQUIRED
PATCH13_IMPLEMENTED=NO

Bu əlavə əvvəlki riyazi auditi kəmiyyət baxımından genişləndirir. İstehsal koduna, QA mənbəyinə, mərhələ sayğaclarına və iş axınlarına toxunulmur.

## 1. Dəqiq ümumi variasiya məsafəsi

M=2^127−1, M=qN+r, 0≤r<N. İlk qiymət 1..M üzərində bərabər paylanır. U N nəticə üzərində bərabər paylanmadır. D(P,U)=1/2 Σ|P(j)−1/N|.

- Köhnə modulo seçicisi: D=r(N−r)/(MN).
- Sabit +1 və ya −1 istiqaməti ilə halqa rəddetməsi: D=r(N−1)/(MN).
- İstiqamət ilk qiymətdən müstəqil və bərabər ehtimallıdırsa, N≥2 üçün D=r(N−2)/(MN).

Sabit istiqamətli halqa köhnə seçicidən heç vaxt daha yaxşı deyil: fərq r(r−1)/(MN)≥0. N=5, r=2 üçün köhnə D=6/(5M), sabit istiqamətli halqa D=8/(5M), müstəqil bərabər istiqamət D=6/(5M). Beləliklə sabit istiqamət qərəzi 4/3 dəfə artırır. Müstəqil bərabər istiqamət N=2 üçün istisna olaraq tam bərabərlik verir; bu, faktiki istiqamətin belə paylandığının sübutu deyil.

N≥3 və r>0 olduqda daxili nəticələrin hər birinin ehtimalı q/M<1/N qalır, istiqamətin rədd edilmiş quyruqla asılılığı bunu dəyişmir.

Auditorun əvvəlki 1≤N≤M riyazi sahəsində N=2^126, q=1, r=N−1 götürüldükdə köhnə seçicinin D≈5,87747×10^−39, sabit istiqamətli halqanın D≈0,5 olur. Bu N-in faktiki qısa seçici çağırışında mümkün olması təsdiqlənməyib; bu, geniş riyazi sahənin sərhəd şahididir.

## 2. Dövr xərci

Sabit istiqamət üçün ən çox r əlavə halqa addımı tələb olunur. Bərabər ilkin qiymətlər modelində əlavə addımların gözlənilən sayı r(r+1)/(2M)-dir: r quyruq qiyməti müvafiq olaraq 1..r addım tələb edir. N=2^126 şahidində bu xərc çox böyükdür. Faktiki N sərhədi ayrıca müəyyən edilməlidir.

İdeal müstəqil uniform namizədlərlə rəddetmədə P(qəbul)=qN/M və E(namizəd)=M/(qN)<2; qəbul edilən hər nəticə 1/N ehtimallıdır. Bu nəticə yalnız ideal namizədlər fərziyyəsi ilə doğrudur. Deterministik sonlu PRNG-nin sabit vəziyyətindən alınan çıxışlar öz-özünə müstəqil uniform deyil; faktiki mənbə üçün müqavilə və paylanma sübutu tələb olunur. Tək bərabər M-elementli girişdən deterministik, tam və bərabər N-nəticəli xəritə N M-i bölmədikdə mümkün deyil.

## 3. Müstəqil yoxlama

Aşağıdakı tamədədi Python yoxlaması yerli mühitdə icra olundu: M-in kiçildilmiş 1..64 modellərində bütün N və iki sabit istiqamət üzrə 4160/4160 hal keçdi. Bu, Rust Native və CI deyil.

```python
from collections import Counter
from fractions import Fraction as F

checks = 0
for m in range(1, 65):
    for n in range(1, m + 1):
        q, r = divmod(m, n)
        limit = q * n
        for step in (-1, 1):
            counts = Counter()
            for first in range(1, m + 1):
                x = first
                k = 0
                while x > limit:
                    x = 1 + (x - 1 + step) % m
                    k += 1
                    assert k <= r
                counts[1 + (x - 1) % n] += 1
            expected = [q] * n
            expected[0 if step == 1 else -1] += r
            assert [counts[j] for j in range(1, n + 1)] == expected
            assert F(sum(abs(n * counts[j] - m)
                         for j in range(1, n + 1)), 2 * m * n) == F(r * (n - 1), m * n)
            checks += 1
print("EXHAUSTIVE_FIXED_DIRECTION_CASES", checks)
```

Çıxış: EXHAUSTIVE_FIXED_DIRECTION_CASES 4160.

## 4. Nəticə

Əvvəlki sahib qərarı qüvvədə qalır. Tam bərabərlik məqsədi üstün tutulursa, yeni namizəd almağa icazə verilməsi və faktiki təsadüfi mənbənin müqaviləsinin müəyyənləşdirilməsi tövsiyə edilir. Halqa qaydasını qorumaq alternativi qərəzi qəbul etməyi və iş yükünün sərhədini açıq göstərməyi tələb edir.

Stage23/24/25 köhnə CI jurnalları 150377640530, 150377641211, 150377640692 yenidən oxundu: sonrakı mərhələ fayllarına görə dəyişiklik siyahısı qoruyucuları exit1 verib. Bunlar yeni Native uğursuzluğu kimi təqdim edilmir və qoruyucular bu sənədlə dəyişdirilmir.

STAGE27_NATIVE=NOT_RUN
STAGE27_CLOSURE=NOT_ACCEPTED
MAIN_MERGE_RELEASE=NOT_PERFORMED
