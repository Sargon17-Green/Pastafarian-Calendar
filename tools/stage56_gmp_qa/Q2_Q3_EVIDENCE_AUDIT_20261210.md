# Audit bukti Q2/Q3 dan pembetulan liputan ranking — 2026-12-10

**PROJECT_ID:** PC-BRANCH-PHP-MALAY  
**Skop:** QA sahaja. Tiada pelaksanaan baharu, tiada Native tambahan, tiada perubahan pengeluaran, main, merge atau release.

## Q2 — laluan penyepaduan calon

Artifak Q2 bagi run **48255064673**, job **148134632910**, artifak **16260901686** disahkan semula: SHA-256 `55bff981dbe71a053fbe245745ca48fbc0eb06e50fc51de98ce8bdabf56cadbb`, CRC 49/49 dan manifes 47/47.

- Keluaran calon PHP sebenar mempunyai 9 rekod dan 19 jahitan dalaman.
- Pembanding sasaran menyemak 9/9 sasaran, 45/45 komponen dan dua jahitan tahun.
- Medan `internal_cutlet_seams` dalam `q2-comparison.json` memang `NOT_RUN`; namun ini bukan bukti bahawa jahitan dalaman langsung tidak diuji. Pembanding berasingan `q2_structure_20261209.py` membaca `actual.internal_seams` yang dijana oleh calon PHP, lalu membandingkannya dengan oracle Python bebas: 19/19 jahitan, 38/38 rekod sisi dan 190/190 komponen. Blob pembanding struktur ialah `b4a494ac6dfbdbaac46fa41c3983df3e75519173`.
- Empat blob laluan Q2 — calon PHP `db1b4d56a01c741ea27e03fca04e833d7d41800a`, pembalut calon `821f0f8e1f739462213a399305f2a4ff54681fc4`, pembanding sasaran `f4727a47bbecbf0d90d0fabb343d84e941383551`, dan pembanding struktur `b4a494ac6dfbdbaac46fa41c3983df3e75519173` — sama pada HEAD Q2, HEAD Q4 dan HEAD QA semasa sebelum pembetulan ini.
- Q4 Native run **48504295436**, job **149006308461**, artifak **16383520348**, SHA-256 `4cf3165d76016ef4b7ca6c4b16571838942cd174f37f7379a69e96dddf38d4ca`, mengulangi laluan positif dengan kod calon yang sama. Pembanding bebas job **149008070654**, artifak **16382611767**, mengesahkan semula 9/45 dan 19/38/190 serta pariti koordinat source-bound 9/9.
- JSON keluaran Q2 dan Q4 sama pada semua medan semantik; satu-satunya perbezaan ialah ukuran `peak_php_bytes`: 347078656 berbanding 349175808. Hash JSON berbeza kerana ukuran sumber ini.
- Adjudikasi Q4 run **48506204720**, artifak **16385020375**, SHA-256 `a1023be4c588d3dfcd7dd0dd55592349ad962baee40787bd0a17bd3982a9f630`, mempunyai `failures=[]` dan status `Q4_FULL_NATIVE_PASS_NOT_STAGE56_ACCEPTANCE`.

**Kesimpulan Q2:** laluan penyepaduan calon dan audit jahitan mempunyai bukti positif yang sepadan. Walau bagaimanapun, Q2 kekal `LIMITED_PASS_NOT_ACCEPTANCE`: artifak asal mengekalkan `q2_accepted=false`, dan adjudikasi Q4 tidak mengubah klasifikasi sejarah atau menerima Stage56. Tiada pengelasan semula dibuat.

## Q3 — jurang ranking dan pembetulan ujian

Artifak Q3 bagi run **48263885939**, job **148164343436**, artifak **16264860590**, SHA-256 `56c27c325f1437f2c9a86e872302bf3b7b855993e3a5a575a52af2164a4fe205`, mempunyai CRC 26/26 dan manifes 25/25. Ujian negatif/pemulihan yang dilaksanakan lulus: enam struktur tidak sah, dua bajet, satu pemulihan, lapan kes penyedia tidak sah, tiga kes get tidak sah, satu ketidakpadanan PATCH22, dua sempadan koordinat, pemulihan cache dan ketakmutasian.

Audit kod mendapati ujian ranking lama tidak menyeluruh:
- `[1,1]` mempunyai dua permutasi tetapi hanya satu disenaraikan.
- `[2,2]` mempunyai enam permutasi tetapi hanya dua disenaraikan.
- Ranking 0 dan N+1 ditolak, tetapi ranking N tidak diuji.

Pembetulan QA sahaja:
- Senarai bebas kini merangkumi kesemua dua permutasi bagi `[1,1]` dan kesemua enam permutasi bagi `[2,2]`.
- Setiap satu daripada lapan permutasi diuji melalui `rank` dan `unrank`.
- Titik hujung sah 1 dan N diuji secara nyata bagi kedua-dua kes; 0 dan N+1 kekal diuji sebagai penolakan.
- Kaunter baharu: `rank_permutations=8`, `rank_endpoint_checks=4`, `rank_bounds=4`.
- Semakan oracle Python bebas mengesahkan senarai itu tepat, lengkap dan mengikut tertib leksikografi.

Komit QA sahaja:
- PHP: `a404c7af167fc26b7ff75f410c3477ca606d5989`, blob baharu `aebf4791b9a3f9e6b71fca25724a9adac79a4deb`.
- Pembalut: `7c6a243dcb5b25dfadda9889fd134391fe0fb588`, blob baharu `af87ccd93b27e20b3187869ec9824ea25683f6f7`.
- Aliran kerja: `1b42f4e4cdccb8bdae9618beddf6ad14a1fd238f`, blob baharu `e67bec2a6776d038960e0c6061c5fd8f1db338ea`. Semakan pin disediakan untuk larian Q3 terhad akan datang.

**Status pembetulan:** kod dan pembalut telah disimpan pada cabang QA dengan mesej `[skip ci]`. Tiada lint PHP, CI, ujian fungsi atau Native dijalankan selepas perubahan ini. Artifak Q3 sejarah tidak diubah dan tidak dinaik taraf secara retrospektif. Q3 kekal belum diterima sehingga pembetulan dilaksanakan dalam satu larian QA yang dibenarkan.

## Had dan langkah seterusnya

Q4 Native PASS dan pariti source-bound PASS tidak bermaksud Stage56 diterima. Ketidakpadanan mentah sejarah `raw_parity=false` kekal sebagai rekod diagnostik. Tiada sumber pengeluaran, cabang pengeluaran, main, merge atau release diubah.

**Keputusan pemilik diperlukan:** benarkan tepat satu larian Q3 terhad pada cabang QA untuk mengesahkan sintaks dan ujian ranking menyeluruh yang telah dibetulkan. Larian itu tidak akan mengulangi Q1/Q2, tidak akan menjalankan Q4 Native, dan tidak akan mengubah pengeluaran. Stage56 kekal `NOT_ACCEPTED` sehingga semua pintu penerimaan penuh disahkan.

## Pembetulan audit dan kelulusan pemilik — 2026-12-10

Pemilik meluluskan tepat satu larian Q3 terhad, tanpa Q4 Native tambahan atau perubahan pengeluaran. Semakan sebelum pencetus mendapati kesilapan tafsiran audit di atas: tenunan yang sah mesti mempunyai kemunculan pertama DAN terakhir mengikut tertib 1..m (kontrak asal blob fee69610b5a82dfefdef0dfe49dcdc5e3c413281). Oleh itu, dua vektor lama sebenarnya lengkap bagi domain masing-masing; semua lapan permutasi bebas yang dicadangkan sebelum ini bukan tenunan sah. Pembetulan terdahulu tidak pernah dijalankan. Jangan gunakan kesimpulan ranking terdahulu sebagai bukti kecacatan algoritma.

Oracle bebas menjana semua 188 perkataan multiset bagi [1,1], [2,2], [3,3], [4,4], [2,2,2], kemudian menapis kedua-dua tertib. Bilangan sah masing-masing 1,2,6,20,5 (34 jumlah), disahkan dengan enumerator JavaScript berasingan. Semua rank/unrank sah, 10 semakan hujung 1/N, 10 penolakan 0/N+1; [4,4] menguji laluan pantas dan mesej julatnya yang tepat. PHP blob a8914c44d3e1e044f423921a1e581c3534591de8; pembalut 8f1e7a4d74c8ccd9495c47e16afb57917e082de7. Tiada keputusan pelaksanaan baharu setakat rekod ini. Stage56 NOT_ACCEPTED.
