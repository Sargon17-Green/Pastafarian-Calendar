# Stage27 · Qısa seçim və varis qapılarının namizədi

PROJECT_ID=PC-BRANCH-RUST-AZERBAIJANI
STAGE27_SCOPE=QA_ONLY_CANONICAL_SHORT_RING
STAGE27_CLOSURE=NOT_ACCEPTED
PATCH13_IMPLEMENTED=NO
PRODUCTION_ENTRYPOINT=UNCHANGED
WIDE_SELECTION_MODIFIED=NO

## Çağırışın sübutu

[Keçid nəticəsi](STAGE_27_PATCH13_TRANSITION_RESULT_2026-12-12.md) və qərar 12 qüvvədədir. İlkin tapşırığın 345–367 və 758–769-cu sətirləri köhnə seçicinin saxlanmasını, onun yalnız rəddetmədən sonra çağırılmasını tələb edir. Əvvəlki saf namizəd eyni dərəcəni özü hesablayırdı. Yeni təcrid edilmiş Rust yoxlaması dəyişməz iki kitabxananı bağlayır. Qəbul olunmuş x və u128 addım sayı əvvəlki namizəddən alınır. Stage26 ring_answer ilə x, əvvəlki qiymət və hədd yoxlanır. Yalnız sonra Stage26 legacy_pick çağırılır və onun dərəcəsi qaytarılır. FnOnce və sayğac hər düzgün girişdə bir, rədd edilən girişdə sıfır çağırış tələb edir. Əsas təqvimə qoşulma yoxdur.

Əvvəlki ZIP-dəki həqiqi M üzrə 5974 düzgün və 7 səhv giriş, əlavə N=M+1 və N=u128::MAX sərhədləri. Müstəqil Python yoxlaması arxivdəki nəticələri, modulyar məsafəni, ilk qəbulu, çağırış sayını və dərəcəni yoxlayır. 2028 rəddetməli halda 1756 dərəcə vaxtından əvvəlki modulo nəticəsindən fərqlənməlidir. Digər hallarda dərəcə bərabərliyi təkbaşına çağırış vaxtını sübut etmir. Qərar 12 üzrə qərəz qalır və tarixi RED101 saxlanır. Bərabər paylanma, yeni seed və ya geniş seçim iddiası yoxdur.

## Dəqiq iki keçid

1. d0f444c504ed415093d34fee986605da48bb8f7c üzərinə yalnız bu sənəd, iki yeni iş axını, Python yoxlayıcısı və Rust çağırış sınağı əlavə edilir. Keçid arxivinin sabit həzmi bütün üç daxili arxivi bağlayır. Əvvəlki sınaqlar təkrarlanmır. Namizədin hesabladığı plan 22 iş axınının və mərhələ faylının gözlənilən məzmununu kilidləyir. Planın yaradılması qəbul deyil.
2. Namizədin run, job, log, SHA, ZIP və adlar kilidi yoxlandıqdan sonra yalnız həmin plan, 22 iş axını və DEVELOPMENT_STAGE.md tətbiq edilə bilər. 21 birbaşa metadata yoluna Stage19 faylının işə saldığı Stage21 də daxildir. Adi rejimin bütün addımları və yol filtrləri saxlanır. Yalnız dəqiq namizəd valideynindən gələn push ayrıca yoxlamaya gedir. Hər varis işi bütün ağacı sələflə müqayisə edir, qadağan olunmuş dəyişiklikdə uğursuz olur. Mərkəzi iş namizədin faktiki arxivindəki planı yenidən oxuyur. Tarixi işlər üzrə yeni Native nəticəsi iddia edilmir.
3. Yalnız bütün 22 varis nəticəsi, mərkəzi yoxlama və adlar kilidi uğurlu olduqda qəbul təsdiqlənə bilər. Səhv SHA, mərhələ, bağlanma, mənbə, istinad, RED, iş axını, fayl rejimi, əlavə və itkin fayllar mənfi nəzarətlərdə rədd edilməlidir. Stage28 yalnız bundan sonra başlayır. Qərar 13 inzibati fasiləni ləğv edir.
