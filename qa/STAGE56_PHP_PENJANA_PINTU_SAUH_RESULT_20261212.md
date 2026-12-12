# Stage56 — keputusan penjanaan sauh, pintu dan jiran PHP QA (2026-12-12)

PROJECT_ID: PC-BRANCH-PHP-MALAY. Keputusan pemilik 11 dan 13; skop QA terpencil.
SHA diuji: ae5796717021bf2eb169d2fe42bf181d0e903129. Run 48977592577, job 150642549576, attempt 1, completed/success. Canonical Names Lock 48977592496 success. HEAD sumber produksi fcaf1674d2c4125b6794fd37312f68d11aa2a8dd, tree src d5cfb0dbe02187404829f6b8e5d9a5e2b97dc974; sumber Scroll/oracle cc2cf0b422757a5e7c33218ce30cffa8f99c6786. Tiada perubahan produksi.

## Kaedah dan pemisahan bukti
Penjana PHP membaca hari pengiraan -13334246 dan kod kernel produksi sahaja. Jarak pintu 41+pilihan 922 menggunakan hari asas sebagai hari pengiraan, sasaran asas+indeks bertanda, mangkuk 1/meterai 1. Enumerasi lengkap calon tahun dengan sekurang-kurangnya 6 jurang, panjang 252..5778, syarat sauh buka < c <= tutup; susunan panjang kemudian hari buka, pilihan meterai 10. Tahun jiran menggunakan satu hujung tetap, meterai 11/12. Tiada rekod tahun atau peta pintu saksi dibaca oleh penjana. Selepas PHP selesai, pembanding memuat turun ZIP terdahulu yang dipin, menyemak manifes, hash saksi dan sumber oracle, membandingkan SEMUA pintu yang diterokai dengan ReferenceGateTable serta tiga tahun dengan saksi beku. Ini tidak menjalankan semula eksport struktur 271 tuple. PHP 8.3.37/64, Node 22.16.0; kedua-dua semakan sintaks berjaya. Had PHP 900s, 512MiB, RSS 524288KiB, 600 pintu, pembanding 180s dan job25min.

## Hasil
| Tahun | Indeks buka/tutup | Hari buka/tutup | Bilangan calon | Pangkat 1-asas |
|---|---|---|---:|---:|
|4999|-12 / -4|-13340404 / -13336278|5|3|
|5000|-4 / 4|-13336278 / -13332034|43|15|
|5001|4 / 14|-13332034 / -13326467|5|5|

Pintu indeks -15..15: 31/31 sepadan dengan oracle Scroll, 27/27 dengan saksi beku; 15/15 medan tahun, dua jahitan dan dua kawalan negatif pembanding lulus. Jurang terjana minimum51/maksimum890 hari. PHP exit0, pembanding exit0, kedua-dua stderr kosong. Masa dinding PHP14.09s, RSS maksimum53808KiB. Status pembanding PETA_SAUH_JIRAN_QA_PASS.

## Audit artifak selepas larian
Artifak 16617654184, 4376 bait; SHA256 fa40dffdd210f7829bde88f9d8341aa66e596cd05d46786657ed883bea040b67. Muat turun ZIP sebenar, hash dan saiz sama seperti API/log; CRC13/13, manifes12/12, tiada nama pendua atau entri tidak tersenarai. SHA ujian, dua exit0, dua stderr kosong, SHA256 saksi f2d5c4275dcc4294bd892b8699f8a41b07852940906c13c8f8e43229fefa46c1, 27 pintu dan 15 medan tahun disemak semula. Audit Python setempat mengenumerasi semua pasangan indeks pada peta 31 pintu menggunakan batas normatif, mengisih (panjang,hari buka,indeks buka,indeks tutup), menyemak 43 calon dan calon ke-15; bagi jiran mengenumerasi hujung yang sah, mengisih panjang dan menyemak 5 calon/pangkat 3 dan 5 calon/pangkat 5. Ketiga-tiga semakan calon/pangkat lulus. Audit Python tidak mengira semula sos atau rank kernel; perbandingan Scroll itu berlaku dalam larian CI.

## Had dan langkah berikutnya
Lulus QA hanya untuk hari pengiraan asas -13334246. Penjana terhad tidak membuktikan konteks jauh, semua tarikh, ketepatan keseluruhan Stage56, penyambungan automatik PATCH22/PATCH23 atau prestasi GMP. Stage56 NOT_ACCEPTED. Seterusnya reka dan uji konteks bukan asas, termasuk tepat pada pintu bukan asas serta satu hari sebelum/selepas, dengan penjanaan dahulu dan oracle bebas selepasnya; jangan ulang kempen hari asas yang telah diterima dalam skop QA. Kekalkan had dan pengasingan; tiada promosi, benchmark berpasangan, integrasi produksi, main, merge atau release.

- https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48977592577
- https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48977592577/job/150642549576
- https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48977592577/artifacts/16617654184
