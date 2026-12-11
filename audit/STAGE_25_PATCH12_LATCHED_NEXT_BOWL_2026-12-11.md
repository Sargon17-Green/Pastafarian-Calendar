# Stage25 / PATCH12 namizədi — 2026-12-11

BASE_HEAD=f3f152de1397a727124415150eb639ade89623f8
STAGE25_SCOPE=QA_ONLY_LATCHED_NEXT_BOWL
STAGE25_CLOSURE=NOT_CLAIMED
PRODUCTION_ENTRYPOINT=UNCHANGED

Stage24-ün tarixi sabit-ID yolu dəyişdirilmir. Ayrı QA kitabxanasının faktiki
sorğu handler-i PATCH11-in dəyişməz latch successor-unu qaytarır. Köhnə xəritə
yalnız diaqnostikada qalır. Sələf yoxlamaları və təkrar/mixed sorğu qapısı
kontekst dəyişikliklərindən əvvəl icra olunur.

Qəbul müqaviləsi: bütün 720 leksikoqrafik rank üzrə 6 sorğu (4320), müstəqil
Python permutasiyaları və dairəvi successor xəritəsi, 3456 düzəldilmiş və 864
əvvəldən bərabər nəticə. Rank 2, ID 6 üçün nəticə 5 olmalıdır. Altı həyat
dövrü rəddi atomik olmalıdır; uğurlu sorğuda yalnız diaqnostika, jurnal və
PATCH12 sayğacı dəyişə bilər. Stage22–24 tarixi qapıları, o cümlədən RED101,
ayrıca təkrar yoxlanır.

Rust alətləri 1.100.1; format, Native, oracle və artefakt yoxlanılmadan qəbul
elan edilmir. DEVELOPMENT_STAGE.md hələ qəbul edilmiş Stage24-də saxlanılır.
Main, merge, release və istehsal giriş nöqtəsi əhatədən kənardır.
