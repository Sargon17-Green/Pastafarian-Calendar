# Stage22 / DISCOVERY11 — 46-cı damcının sırasının itirilməsi

PROJECT_ID=PC-BRANCH-RUST-AZERBAIJANI
BASE=dc91684c0cbc4747a7fb1bc35537454f3f327dd9
STAGE22_SCOPE=ISOLATED_QA_RECONSTRUCTION
STAGE22_CLOSURE=NOT_CLAIMED
PATCH11_IMPLEMENTED=NO
HISTORICAL_RED=NOT_CLAIMED

2026-12-10: sahib inkişafın davamını təsdiqlədi. Orijinal 06-implementation-prompt.md, 743–750 və 974–975 sətirlərində Stage22/DISCOVERY11 və Stage23/PATCH11 ardıcıllığı, 3895–3969 sətirlərində 12 sonrakı qarışdırma alqoritmi müəyyənləşdirilir. Filialın tests/support/normative_oracle.rs faylındakı post_stir12 də bunu təsdiqləyir.

Stage21-in qəbul edilmiş faktiki PATCH10 çağırışı ilə i=46, D=1..720, S=(2,3,5,7,11), B=(11,23,37,53,71,97) üçün başlanğıc nəticələri alınır. Bu, 46 damcının bütöv istehsal zənciri deyil, 46-cı damcının məhdud sınaq nümunəsidir. 12 post-stir mərhələsi normativ altı-kasa snapshot hesablamasını həyata keçirir, ancaq legacy dəyişənində sorğu sırası hər dəfə əvəz olunur. İlkin sıra yalnız diaqnostik müqayisə üçün saxlanılır; query_order həqiqətən sonuncu sıradan alınır. PATCH11 tətbiq edilmir.

Müstəqil tam-ədəd önhesablaması: 720 sətir, 8640 post-stir addımı, son sırada 718 fərq və 2 bərabərlik; mərhələlər üzrə fərq [720,720,720,720,717,720,719,720,719,719,719,718]. D=1 üçün ilkin sıra (1,2,3,4,5,6), son sıra (6,4,5,3,1,2). Bunlar gözləntilərdir, Native nəticə deyil.

Qəbul: əvvəlki Rust all-targets GREEN, yeni matris GREEN, Python bütün D46/POST/FINAL xam sətirlərini yenidən hesablayır, ayrıca strict test exit101 və DISCOVERY11_ORDER46_OVERWRITE marker-i. Arxiv və dəqiq SHA ayrıca yoxlanılmalıdır. Əvvəlki src/tests/tools və mərhələ metadata-sı toxunulmazdır; ayrıca qa crate seçildi ki, Stage21-in mənbə kilidi zəifləməsin. Stage22 qəbulundan sonra metadata/sələf qapılarının uyğunlaşdırılması ayrıca yoxlanacaq. Main, merge, release və istehsal inteqrasiyası yoxdur.

2026-12-10: ilkin run 48651095005, job 149526417263, Rust/Cargo 1.100.1. Mənbə kilidi keçdi; rustfmt iki format bloku ilə exit1. Native, Python və strict RED icra edilmədi. Artifact 16458531515: 391 bayt, SHA256 61f8eb912009330bc61f558c8a60e8e9e669e932d75db7deb0e9cdb96f52d57b, CRC 2/2, PROJECT_ID və SHA dəqiq. Adlar kilidi run 48651094736/job149526415638 uğurlu. Yalnız həmin iki Rust format bloku düzəldildi; boşluqlar və son vergül xaric məzmun eynidir. Parser dəyişdirilmədi, çünki hələ faktiki parser xətası müşahidə edilməyib. Qəbul iddia edilmir.

2026-12-10: düzəldilmiş mənbə üzrə run 48653035913/job149533277990 completed/failure; HEAD=99afd6e8024ca4ef28d4fff148f8e4e449623e50. Rust/Cargo 1.100.1, mənbə kilidi, format yoxlaması və əvvəlki Rust sınaqları uğurlu oldu. Stage22 test matrisinin xam çıxışında 720 D46, 8640 POST, 720 FINAL qeydi və STAGE22_MATRIX=PASS marker-i mövcud idi. Lakin libtest ilk D46 sətrini "test observed_matrix ... " prefiksi ilə eyni sətirdə yazdı; oracle.py yalnız parts[0] sahəsinə baxdığı üçün bu sətri ötürdü və ("D46","1") açarı üzrə KeyError verdi. Bu, parser/çıxış formatı uyğunsuzluğudur; alqoritmik uyğunsuzluq kimi qiymətləndirilmir. Python yoxlaması dayandığı üçün strict RED mərhələsinə çatılmadı və Native/differential/Stage22 qəbulu elan edilmir.

Run 48653035913 artefaktı 16459855392: 1,207,428 bayt; SHA256=7e44694d56e7cb0f7bf5e630af771149fb623992badd8575e85efadc10304eba; ZIP CRC=8/8. sha.txt PROJECT_ID və HEAD-i dəqiq göstərir; Rust/Cargo versiyaları 1.100.1-dir. Artefaktın stdout.txt faylına tətbiq edilmiş lokal parser düzəlişi ilə müstəqil təkrar yoxlama 720/720 D46, 8640/8640 POST, 720/720 FINAL qeydlərini uyğunlaşdırdı; artıq və ya çatışmayan qeyd qalmadı; mərhələlər üzrə fərq vektoru gözlənilən [720,720,720,720,717,720,719,720,719,719,719,718], yekun 718 fərq və 2 bərabərlik oldu. Bu, artefaktın lokal təkrar yoxlamasıdır; yeni GitHub CI və strict RED sübutu deyil.

Düzəliş: oracle.py indi yalnız dəqiq "test observed_matrix ... D46 " libtest prefiksini bir dəfə tanıyıb ayırır; başqa sətirdə belə prefiks və ya təkrar prefiks xəta sayılır. Növbəti qəbul qapısı yeni HEAD üzrə avtomatik CI run/job/log/artefaktını yoxlamaqdır: format və əvvəlki sınaqlar, 720/8640/720 xam sətirlərin Python uyğunluğu, strict RED exit101 və DISCOVERY11_ORDER46_OVERWRITE marker-i. Stage22 NOT_ACCEPTED qalır; PATCH11, main, merge və release yoxdur.
