# Kontrak calon API Stage56 (reka bentuk, bukan pelaksanaan)
PROJECT_ID: PC-BRANCH-PHP-MALAY
2026-12-10 | Pemilik memilih A; Stage56 NOT_ACCEPTED.
Asas pengeluaran: fcaf1674d2c4125b6794fd37312f68d11aa2a8dd.
Komit calon sumber: 39ec54f982ebddd589de90eb82cc6ab54f02e7a3; tree 0624c0b60d94214943407a396dab53e00c695355.
Inventori tepat: src/BigInt.php 049bdf73242b24a51357da1ab832df6c92c69d83 (+1); src/Patches/MonthWeavingInterleaving56.php a522a7b18a48a711da4b1803aa75da86802255c0 (+9); tests/bigint_karatsuba_sparse_regression.php 8952d2509933dad0e32f3adfece090b04a249638 (+45). Tiada penghapusan atau gabungan QA.
Audit rujukan: e0732310333f1ae6316dd74278dce7d38ef73c35/tools/stage56_gmp_qa/PRODUCTION_CANDIDATE_STATIC_AUDIT_20261210.md.

## Kontrak cadangan
- Instance opt-in baharu, bukan perubahan BootstrapKernel atau PATCH23 lama. Input c, t integer JDN sumber, sourceCommit tepat CanonicalJdnBoundary56::SOURCE_COMMIT, anchor candidate dan saksi anchor, saksi year, proposed/canonical next dan previous, gateDay, maxSteps positif dalam had PATCH22. Tiada fallback koordinat atau saksi tersirat.
- Ikat c, sourceCommit dan set saksi luar kepada satu instance; bekukan salinan rekod/gate sebagai nilai, bukan callable mutable yang disimpan merentas permintaan. Jangan anggap identiti callable sebagai bukti ketakubahan. Jika tidak dapat membekukan konteks dan data yang diperlukan, tiada cache merentas permintaan. Saksi berasingan ialah prasyarat pemanggil, bukan bukti asal-usul autonomi.
- Gunakan PATCH22 untuk memilih year, YearStructureProvider56::buildVerified untuk struktur; bungkus validasi tambahan sebelum DateTuplePatch23::assemble. Terjemahan -1721425 hanya pada pilihan bowl; gate, year, target dan lima medan keluaran kekal dalam koordinat sumber. Jangan ubah PATCH23 Stage55.
- Semak struktur penuh: 6..17 cutlet, 3..47 month; partition gap positif, jumlah gap q-p, nama unik dan sah, padanan setiap indeks gate dan firstDay/lastDay dengan gateDay; liputan tanpa jurang. Month lengths 4..123, jumlah close-open <=5778; weaving panjang tepat, ID 1..m, occurrence tepat; first dan last untuk ID 1..m kedua-duanya meningkat ketat. Semak cutletCount, partition dan nama dengan rekod cutlet. Tolak input/hasil yang tidak konsisten sebelum simpan cache.
- Jika cache diperkenal, key merangkumi c, sourceCommit, lima medan year dan snapshot saksi/gate penuh untuk year; instance terikat konteks. Gagal sebelum simpan, retry tidak tercemar, hasil tidak boleh diubah oleh pemanggil. Jangan salin observer, log, pin tiga tahun atau fixture QA ke src.
- Pulangan tuple [year, nama cutlet, hari cutlet, nama month, hari month]; gagal tertutup melalui pengecualian, bukan tuple separa. Had sumber asal dan bounded walk kekal; tiada tuntutan prestasi global, API autonomi atau kesetaraan di luar skop saksi.

## Matriks ujian reka bentuk (NOT_RUN)
| ID | Input / mutasi | Jangkaan |
|---|---|---|
| A01 | Sumber dipinkan, anchor/witness berasingan, Q4 3 year / 9 target | 9 tuple dan 45 komponen sama dengan rujukan bebas; jangan gunakan output calon sebagai oracle |
| A02 | Sumber salah, c salah, satu medan anchor atau year diubah | Tolak sebelum pembinaan atau cache |
| A03 | Gate hilang, jenis salah, jarak 41/964, endpoint bercanggah | Tolak |
| A04 | Weaving sah yang mengekalkan occurrence tetapi menukar first order; mutasi berasingan last order | Tolak kedua-duanya walaupun PATCH23 lama boleh menerima |
| A05 | Cutlet partition/nama/indeks gate bercanggah walaupun julat hari berterusan | Tolak |
| A06 | Provider gagal kali pertama, kemudian sah; permintaan ketiga sama | Tiada entri semasa gagal, retry berjaya, cache hit hanya bagi snapshot sama |
| A07 | Year sama, c/source/saksi/gate berubah; mutasi hasil oleh pemanggil | Tiada hit merentas konteks; input salah ditolak; cache tidak tercemar |
| A08 | Semakan sempadan open+1/close dan seam 4999/5000/5001 | Tuple bebas sama; open bukan dalam year |
| A09 | PHP_INT_MIN di sempadan translasi, maxSteps tidak sah | Tolak tanpa overflow atau walk tanpa batas |
| A10 | Ujian sparse 12 kes, predecessor dan semua gate Stage56 asal | Perlu keputusan exact-SHA berasingan; tiada tuntutan PASS baharu |

A04 vektor unit tertib (bukan tahun penuh): [1,1,1,1,2,2,2,2,3,3,3,3] sah; [2,1,1,1,1,2,2,2,3,3,3,3] first salah; [1,1,1,2,2,2,2,1,3,3,3,3] last salah. Semua tally 4/4/4; untuk integrasi guna struktur tahun sah >=252 hari dan mutasi setara yang tidak mengubah tally. A01/A08 menggunakan saksi yang disahkan secara bebas, bukan hardcode dalam API.
Tiada implementasi adapter atau ujian API executable dalam rekod ini. Ujian sparse sedia ada sahaja dipindahkan. Q3 ARTIFACT_PASS_JOB_LOG_PENDING kekal; Q4 bukti overlay sejarah. Sebelum kelayakan exact-SHA, semak pencetus semua enam workflow, dua GMP automatik, penapis path serta expected-RED; kelulusan pemilik berasingan diperlukan sebelum CI/Native/GMP. Tiada main, merge, release, promosi atau perubahan pengeluaran.
