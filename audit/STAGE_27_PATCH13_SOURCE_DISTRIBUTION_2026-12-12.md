# Stage27/PATCH13 — faktiki çağırış sahəsi, mənbə modeli və sabit xərcli ekvivalent

PROJECT_ID=PC-BRANCH-RUST-AZERBAIJANI

Qərar 11 (2026-12-12): C üzrə əsaslandırılmış texniki araşdırma aparılır; eyni halqa müqaviləsi dəyişdirilmir. Yoxlanılan HEAD `8874256343761fb4a11ad780d16f711820d73a4e`, tree `2b7a0467384e6c1cacc879ebbefc55c644a1e9c6`. Stage26 qəbul edilib; Stage27 və istehsal PATCH13 açılmayıb.

## Mənbənin sərhədi

`tests/support/normative_oracle.rs` blob `8881f34deadecf43a2c897088b791f4892a160db`, sətirlər 380–459: sauce və ask_bowl deterministikdir; seed və xarici təsadüfi mənbə yoxdur. Faktiki Rust istehsal ask funksiyası bu mərhələdə inteqrasiya olunmayıb. Normativ test oracle-nın düsturu (a — soruşulan kasa, b — 46-cı sıra üzrə növbəti kasa, c — altıncı kasa, s — möhür):

f = SAVE((a+s+181)^2+179b+s)
d = SAVE((f+s+194)^2+193f+197c)
step = +1 əgər d təkdirsə, əks halda −1.

Sətirlər 657–668, 798–799, 830–831, 861–862, 1147–1247: qapı boşluğu N=922; il namizədləri, kotlet sayı/bölgüsü/adları, ay sayı/uzunluğu/toxunuşu/adları. choose_rank qısa yolu yalnız 1<=N<=M olduqda seçir. İllərin maksimum uzunluğu 5778, ən az qapı fərqi 42, ən çox 137 fərq. Sabit başlanğıc və son üçün namizəd sayı ən çox 132; Year5000 üçün təhlükəsiz yuxarı hədd 138²=19044 (iki tərəfdə ayrı-ayrılıqda ən çox 138 qapı); kotlet sayı üçün <=12, ay sayı üçün <=45. Kotlet bölgüsü <=C(136,16)=261429178502421685800 (tələb olunan daxili sərhəd yalnız azalda bilər); adlar <=17!=355687428096000. Ay adlarında P(47,24)=10003987082453160284199857553408000000<=M; P(47,25)=230091702896422686536596723728384000000>M. Ay uzunluğu və toxunuşunun sayları üçün ayrıca faktiki həndəsə lazımdır; qısa yolun ümumi çağırış sərhədini 922 kimi qəbul etmək olmaz.

## Paylanma

M=2^127−1 sadə ədəddir; 179 və 197 modul M-də tərsə malikdir. Yalnız sintetik modeldə, sıra sabit və a,b,c müstəqil bərabər 1..M qiymətləridirsə, hər sabit a üçün b→f bijeksiyadır; f uniformdur. Növbəti kasa altıncı kasa deyilsə və c ayrıca müstəqildirsə, hər f üçün c→d bijeksiyadır; P(step=+1|f)=(M+1)/(2M), P(step=−1|f)=(M−1)/(2M), dəqiq 1/2 deyil. Növbəti kasa 6-dırsa b=c; bu arqument tətbiq edilmir. Həqiqi sauce çıxışları və sıra eyni tarixlərdən asılı olduğundan bu sintetik fərziyyələr sübut edilməyib. Tarixlər üzərində ehtimal ölçüsü də təyin olunmayıb; bütün tam tarixlər üzərində uniform ehtimal paylanması mövcud deyil. Ona görə faktiki (first,step) üçün uniformluq iddiası mümkün deyil.

Hətta sabit sıra və müstəqil uniform M-qiymətli altı kasa modelində girişlərin sayı M^6-dır; N=922=2×461 bu ədədi bölmür. Hər nəticəyə eyni sayda giriş verən deterministik tam xəritə mümkün deyil. Bütün 720 sıra da eyni çəki ilə seçilsə, 461 nə 720-ni, nə də M-i bölür; nəticə eyni qalır. Yeni deterministik PRNG qiyməti götürmək öz-özünə dəqiq uniformluğun sübutu deyil. Müstəqil həqiqətən uniform namizədlər fərziyyəsi standart rejection sampling üçün lazımdır.

N=922 üçün M=qN+r, q=184534906139337561531114212273193173, r=221. Uniform f fərziyyəsində quyruq ehtimalı ≈1.2989213e−36, sabit istiqamət TV≈1.2975124e−36, istənilən istiqamət bölgüsü üçün daxili N−2 nəticədən TV aşağı həddi≈1.2961036e−36. Bu kiçik xəta dəqiq sıfır deyil və faktiki tarix paylanması üçün ölçü deyil.

Ay adlarının qısa yolu k=24 üçün M mod N=73403058765506900289725307948105727; belə böyük quyruq, nəzəri cəhətdən r əlavə addım deməkdir. Faktiki tarixdə həmin quyruğun baş verməsi burada göstərilməyib.

## Eyni semantikanın sabit sayda böyük tamədəd əməliyyatı ilə hesablanması

L=M−(M mod N). f<=L: nəticə 1+(f−1) mod N. f>L və step=+1: M−f+1 addımdan sonra 1, nəticə 1. f>L və step=−1: f−L addımdan sonra L, nəticə N. Qısa yol üçün dövrü icra etmədən son qəbul edilən x və addım sayını dəqiq hesablamaq olar. Çıxış, seçilmiş nəticə və addım sayı saxlanır; aralıq addım jurnalları varsa ayrıca uyğunluq yoxlanmalıdır. Bu optimallaşdırma qərəzi aradan qaldırmır və müqavilə dəyişməsi deyil, yalnız namizəd QA ideyasıdır; tətbiq edilməyib. Oracle-dakı usize k üçün böyük r daşması riski də ayrıca qeyd olunmalıdır.

## Müstəqil icra

`qa/stage26_biased_modulo/stage27_source_model_qa.mjs` daxilində olan JavaScript funksiyası yerli JS mühitində icra edildi:
- 12 kiçik sadə modul və 11 faktiki möhür üzrə 3036 şərti mənbə sayımı; b=c olan modeldə 2670 fərqli şərti istiqamət paylanması. M=5,s=1,f=1: − istiqamət 3, + istiqamət 2; ayrıca c modelində əks nisbət.
- 16488 birbaşa keçid/halqa/step-count müqayisəsi, hamısı səmantik olaraq dəqiq.
- 1073 ixtiyari quyruq istiqamət bölgüsü; cəm və daxili nəticə invarianti dəqiq.

Bu Rust Native, tam tarixlər üzrə empirik tezlik və ya CI deyil. Heç bir mənbə, seçim müqaviləsi, tarix və ya qəbul meyarı dəyişdirilməyib. Faktiki mənbə ölçüsü müəyyən edilmədiyindən C araşdırması uniformluq tələbi ilə halqa qaydası arasındakı ziddiyyəti həll etmir. Eyni qaydanı qoruyaraq dəqiq uniformluq iddiasından imtina etmək, yaxud seçim spesifikasiyasına açıq dəyişiklik etmək yalnız sahibin məzmun qərarıdır.

STAGE27_NATIVE=NOT_RUN
STAGE27_CLOSURE=NOT_ACCEPTED
PATCH13_IMPLEMENTED=NO
MAIN_MERGE_RELEASE=NOT_PERFORMED
