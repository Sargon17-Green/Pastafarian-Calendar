# Kelayakan PHP · Julat tiga tahun bagi enam konteks

PC-BRANCH-PHP-MALAY · 2026-12-12 · Keputusan 8, 11 dan 13

**Pembina API QA sedia ada menerima dua konteks.** Empat konteks lain ditolak kerana sekurang-kurangnya satu indeks wajib berada di luar −12 hingga 14. Pengesah julat QA berasingan menerima keenam-enam konteks. Pada hari −13333900, bilangan 27 pintu tepat tetapi dua indeks yang diperlukan ialah −14 dan −13. Bilangan sahaja tidak menentukan liputan.

| Hari pengiraan | Indeks wajib | Pintu | Indeks di luar julat tetap | Pembina asal | Pengesah berasingan |
|---:|---:|---:|---:|---|---|
| -13334750 | -17 hingga 8 | 26 | 5 | Ditolak | Diterima |
| -13334749 | -20 hingga 10 | 31 | 8 | Ditolak | Diterima |
| -13334748 | -12 hingga 19 | 32 | 5 | Ditolak | Diterima |
| -13333902 | -10 hingga 13 | 24 | 0 | Diterima | Diterima |
| -13333901 | -11 hingga 10 | 22 | 0 | Diterima | Diterima |
| -13333900 | -14 hingga 12 | 27 | 2 | Ditolak | Diterima |

Kesemua empat penolakan menghasilkan `STAGE56_API_GATE_MISSING_OR_TYPE` pada peta 27 indeks asal. Ini had liputan yang disahkan. Pembina asal, bilangan maksimum sembilan sasaran setiap kelompok dan kod pengeluaran tidak diubah. Ujian ini tidak memanggil kaedah tarikh API.

## Semakan sumber dan larian

- [Kontrak](STAGE56_PHP_SAMPUL_KONTRAK_20261212.md) dan [komit ujian](https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/ee6de2a4b7e9fbf1cd00188faf5f5fd143c9c4b4) pada cabang `qa/php-malay-stage56-production-candidate-20261210`. [Larian 48989114623, kerja 150679303144](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48989114623/job/150679303144) percubaan pertama berjaya. Kunci nama 48989114630 berjaya.
- PHP pengeluaran `fcaf1674d2c4125b6794fd37312f68d11aa2a8dd`, Scroll `cc2cf0b422757a5e7c33218ce30cffa8f99c6786`. Blob API QA `a5a5ff7c5224b736d11e4046a516c017f9dd7805`, pengesah asal `38e1e804c8ee54ac01487490193ee56b9a088ae3`.
- Saksi bebas Scroll dibina tanpa membaca calon. Pengesah baharu memeriksa 162 kedudukan pintu mengikut konteks, 18 rekod tahun, dua jahitan bagi setiap konteks, 48 penolakan khusus serta enam pemulihan. PHP 8.3.37 64 bit 0.05 s dan 53772 KiB RSS. Node 22.16.0 0.12 s dan 59952 KiB RSS. Kedua-dua kod keluar sifar, stderr kosong.
- [ZIP asal](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48989114623/artifacts/16623030937) dan [salinan disimpan](bukti/sampul_20261212/sampul.zip) berukuran 5616 bait, SHA256 `e049f7b8789bd23b977a5f045db169768c038dea32551e0b9348fc7aa1f7b289`. CRC 18/18 dan manifes 17/17. Audit Python memeriksa silang kelima-lima blob, sumber, input beku, saksi, julat yang diperlukan dan setiap indeks di luar julat tetap. Jalankan `python3 -B tools/stage56_gmp_qa/audit_sampul_20261212.py` dari akar QA.

## Had bukti terkumpul

| Gerbang | Bukti | Had |
|---|---|---|
| [Penjanaan sempadan](STAGE56_PHP_SEMPADAN_HASIL_20261212.md) | 6 konteks, 43 pintu unik, 317 pasangan calon, 18 pangkat, 12 jahitan, 8 kawalan negatif | Dua pintu bukan asas dan hari bersebelahan |
| [Struktur dan tuple](STAGE56_PHP_PINTU_SATU_HASIL_20261212.md) | 3 tahun, 11317 hari, 56585 komponen, 9 kawalan negatif | Satu hari pengiraan G₁ dengan panggilan balik dipercayai daripada Scroll |
| Julat | 6 pengesahan, 48 penolakan, 6 pemulihan | Kontrak QA berasingan, tanpa laluan tarikh automatik |

Ketiga-tiga ZIP disimpan bersama skrip audit. Tiada pengiraan semula konteks asas, eksport 271 tuple atau penanda aras pasangan. Tiada penggabungan atau penerbitan. Stage56 ialah label sejarah bagi persediaan penggunaan selepas 55 tahap dan kekal `NOT_ACCEPTED`.

## Langkah seterusnya

Gunakan konteks −13333900 untuk menguji laluan tarikh QA terasing dengan julat −14 hingga 12. Ia mengasingkan perubahan indeks pada bilangan pintu yang sama dan sepatutnya tidak mempunyai potongan wajib. Ambil struktur daripada penyedia PHP dengan julat yang disahkan dan saksi bebas. Bandingkan kedua-dua jahitan, semua kedudukan tenunan, pilihan dan ID nama dengan Scroll. Kekalkan kontrak asal API 27 indeks, had proses, sumber dipin dan pengasingan. Jangan ulang larian G₁ terdahulu. Penyambungan automatik untuk hari pengiraan umum masih belum dibuktikan.
