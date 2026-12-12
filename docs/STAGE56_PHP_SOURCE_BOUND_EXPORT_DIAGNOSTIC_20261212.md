# Diagnosis eksport PHP terikat sumber — 2026-12-12

PROJECT_ID: PC-BRANCH-PHP-MALAY

Pemilik secara jelas memilih A pada 2026-12-12: teruskan pengesahan provenance PHP serta penyediaan kontrak eksport. Tiada kebenaran integrasi produksi atau benchmark baharu. Kontrak eksport dan percubaan pertama sudah wujud pada HEAD QA b0323e218802deb004245613dc11fbc90b6a4642; jangan ulang secara automatik.

## Bukti langsung

- Pengeluaran `fcaf1674d2c4125b6794fd37312f68d11aa2a8dd` kekal; tree `6b9556fbe418b7c51cc31eca8b03e9b036106ad3`.
- Run [48912075053](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48912075053), job [150429733149](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48912075053/job/150429733149), attempt 1, completed/failure. Langkah 7 SUCCESS; log menunjukkan PHP_SOURCE_BUNDLE_PASS dan 11 lint berjaya. Langkah 8 gagal exit 2.
- Artifak [16587979831](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48912075053/artifacts/16587979831), ZIP 57851 bait; SHA-256 `3475bec09e2109069e2799dc257f190cea3ca491b9f2d4cc2ac9b812d0e9e146` disahkan daripada muat turun sebenar. CRC 53/53; manifest luar 51/51.
- `php/year4999.json` SHA-256 `6ac60df9397f4e756246698cc1afe45c4964d86d19fa5cd0daecb326fdc649ba`; exit 0, stderr kosong, 4126 hari/34 bulan, 124.006416169 saat; peak 224395264 bait. Oracle cutlet bebas, month differential dan rank roundtrip PASS. Tahun 5000/5001 NOT_RUN.
- Pembanding tuple gagal pada JDN -13340403: `PHP_TUPLE_EXPORT_TUPLE_MISMATCH_-13340403`. Blob pembanding lama `5c4bd05d712209a8c4f8c30c5283cec27e97d20d`. Kesamaan array PHP yang ketat membandingkan nama kanonik bahasa sumber dengan nama Melayu dan juga susunan kunci; kontrak sebenar memerlukan identiti nama yang tepat, bukan kesamaan literal antara bahasa yang berbeza.
- Sumber katalog kanonik `implementations/python/pastafari_calendar/core.py`, commit `cc2cf0b422757a5e7c33218ce30cffa8f99c6786`, blob `e99f6a6b2413bed2f972ef24360a466df59e34cd`; katalog Melayu `src/SourceLanguageCatalog.php` blob `e01ddb69525e866bad46b943189c3f5050750a03`. Sampel pertama: identiti cutlet 5, bulan 29; nama Melayu pemikiran dan katak. Kedua-dua nombor hari 1.
- Audit bebas setempat Python atas eksport sebenar: 75/75 sampel tahun 4999 sepadan pada kelima-lima medan selepas pemetaan nama tepat kepada indeks katalog terkunci, tanpa normalisasi. Kaedah: cari cutlet yang meliputi JDN; hari cutlet = JDN - firstDay + 1; offset = JDN - openGateDay - 1; bulan = weaving[offset]; hari bulan = bilangan kemunculan bulan dalam prefiks inklusif; banding tahun, indeks cutlet, hari cutlet, indeks nama bulan, hari bulan. Sampel SHA-256 `10cb2b082e035c7eb28915b7edddec5f4a7fbe2f332efefa875893ebc1aa9635`. Ini audit struktur luar talian, bukan pelaksanaan PHP pembanding baharu.

## Pembetulan QA sahaja

Pembanding membaca dua katalog yang dipinkan, menyemak commit, blob, bait dan worktree; membandingkan medan angka dan identiti nama, serta nama Melayu secara literal pada indeks yang dijangka. Nama tidak dinormalisasikan. Perbezaan literal rentas bahasa direkod secara berasingan. Fail sumber produksi, workflow dan penanda pencetus tidak diubah. Pembetulan belum dilint atau dijalankan pada PHP 8.3.37; tiada PASS baharu dituntut.

## Batas dan langkah seterusnya

Kekalkan kegagalan percubaan asal; tiada ulangan automatik. Sebelum sebarang eksekusi baharu, lint dan uji pembanding baharu secara terhad pada eksport 4999 yang telah disimpan, termasuk kawalan negatif identiti nama/nombor hari, kemudian dapatkan kelulusan eksplisit untuk kempen eksport yang masih diperlukan jika kontrak percubaan tunggal menghalang ulangan. Jangan ubah pengeluaran atau jalankan benchmark pasangan. Year5000 dan peta gate masih berasal daripada saksi luar, bukan dijana bebas oleh PHP. Stage56 NOT_ACCEPTED.
