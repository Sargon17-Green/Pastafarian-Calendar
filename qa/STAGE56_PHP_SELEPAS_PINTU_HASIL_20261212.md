# PHP · Kelayakan pada hari selepas pintu +1

PC-BRANCH-PHP-MALAY · 2026-12-12 · Keputusan 8, 11 dan 13

**14140 daripada 14140 tuple sepadan dengan Scroll pada hari pengiraan −13333900.** Kelima-lima komponen sepadan bagi setiap hari. Julat QA −14 hingga 12 meliputi dua pintu yang tidak tersedia dalam julat tetap −12 hingga 14. Pengesah berasingan telah digunakan pada laluan harian. Kontrak pembina API lama tidak berubah.

[Kontrak](STAGE56_PHP_SELEPAS_PINTU_KONTRAK_20261212.md) · [Diagnosis dan ZIP kegagalan](STAGE56_PHP_SELEPAS_PINTU_DIAGNOSIS_20261212.md) · [Komit pembetulan](https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/9b4634f3d26e21f057754f856b84d7b0362b3482) · [Kerja 150681211277](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48989712823/job/150681211277) · [Artifak 16623017600](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48989712823/artifacts/16623017600) · [Salinan ZIP](bukti/selepas_pintu_20261212/selepas.zip)

## Keputusan dan sumber

| Tahun | Hari sepadan | Potongan | Bulan | Digit pangkat | PHP (s) | RSS PHP (KiB) | Scroll (s) | RSS Scroll (KiB) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 4999 | 4163 | 8 | 40 | 6481 | 83.79 | 283632 | 1.52 | 134572 |
| 5000 | 5349 | 6 | 44 | 8621 | 187.76 | 360032 | 2.96 | 150388 |
| 5001 | 4628 | 6 | 38 | 7169 | 101.30 | 286372 | 1.70 | 149224 |

- Larian 48989479790 gagal pada import kelas dalam pemacu QA. Log, ZIP dan status gagal dikekalkan. Pembetulan menambah import dan semakan kebolehpanggilan. Larian 48989712823 pada SHA `9b4634f3d26e21f057754f856b84d7b0362b3482` berjaya pada percubaan pertama komit baharu. Kunci nama 48989712811 berjaya. Saksi sama bait demi bait dengan larian gagal. Tiada hasil 4999 yang boleh diguna semula daripada kegagalan itu.
- PHP 8.3.37 64 bit, sumber `fcaf1674d2c4125b6794fd37312f68d11aa2a8dd`, pepohon src `d5cfb0dbe02187404829f6b8e5d9a5e2b97dc974`. Node 22.16.0, sumber Scroll `cc2cf0b422757a5e7c33218ce30cffa8f99c6786`. Tujuh proses keluar sifar dan stderr kosong. Had masa dan RSS dipatuhi. Puncak heap PHP 344457216 bait.
- Kesemua 27 pintu, tiga rekod tahun, lapan medan struktur setiap tahun, bilangan tenunan, pangkat dan songsangannya diperiksa. Kedua-dua jahitan disahkan. Tiada potongan wajib dalam tiga tahun. Sembilan kawalan negatif ditolak mengikut sebab. Perbandingan nama berdasarkan ID katalog 1-asas, dengan pemetaan literal Melayu di sisi PHP.
- ZIP 113918 bait, SHA256 `4cbf820c47470dd4b5fa9e475c175adc1742d13e791f049ff2383c90bd96bc9a`. CRC 41/41 dan manifes 40/40. Audit Python menyemak silang empat blob, sumber, julat, tertib bulan, liputan potongan dan semua 14140 tuple daripada struktur PHP. Rujukan bebas untuk struktur dan pangkat datang daripada Scroll.

```sh
python3 -B tools/stage56_gmp_qa/audit_pintu_satu_20261212.py qa/bukti/selepas_pintu_20261212/selepas.zip 4cbf820c47470dd4b5fa9e475c175adc1742d13e791f049ff2383c90bd96bc9a 113918 selepas
```

## Liputan terkumpul

| Bukti | Keputusan | Skop |
|---|---|---|
| [Penjanaan](STAGE56_PHP_SEMPADAN_HASIL_20261212.md) | 43 pintu, 317 pasangan calon, 18 pangkat, 90 medan, 12 jahitan | Enam konteks, dua pintu dan hari bersebelahan |
| [Julat](STAGE56_PHP_SAMPUL_HASIL_20261212.md) | Pembina tetap menerima 2/6. Pengesah QA menerima 6/6, menolak 48/48 kerosakan dan pulih 6/6 | Ujian pembina dan pengesah sahaja |
| [Hari tepat G₁](STAGE56_PHP_PINTU_SATU_HASIL_20261212.md) | 11317 tuple, 56585 komponen | −13333901, potongan wajib pada jurang keenam |
| Hari selepas G₁ | 14140 tuple, 70700 komponen | −13333900, julat disahkan oleh SampulPintuQa56 |

Jumlah 25457 pasangan hari pengiraan dan tarikh sasaran, 127285 komponen dan empat jahitan tahun. Tarikh sasaran bertindih antara konteks. Sebagai contoh, pada tarikh sasaran −13333900 dengan hari pengiraan G₁, tuple ID ialah (5000, 13, 1, 15, 69). Apabila hari pengiraan beralih kepada G₁+1, tuple ID bagi tarikh sasaran yang sama ialah (5000, 1, 1, 10, 84). Rujukan dan PHP sepadan dalam kedua-dua kes. Cache bagi tarikh sasaran sahaja akan mengelirukan dua hasil ini.

## Had dan sambungan

Keputusan 8 meliputi kelayakan untuk penggunaan dan keluaran selepas 55 tahap. Label sejarah Stage56 kekal NOT_ACCEPTED. Tiada integrasi pengeluaran, promosi GMP, penanda aras pasangan, gabungan atau penerbitan. Laluan harian menggunakan pemacu QA dan saksi dipercayai bebas. Ujian belum membuktikan API umum tanpa sumber luar atau pemisahan cache apabila konteks ditukar dalam satu proses.

Langkah QA seterusnya ialah menguji pengasingan dua konteks secara berselang dalam satu proses menggunakan keluaran beku ini. Kekalkan had sembilan sasaran setiap kelompok. Gunakan tarikh bertindih dengan tuple berlainan, semak kedua-dua susunan, cegah penggunaan silang struktur tahun dan saksi serta sahkan pemulihan selepas penolakan. Jangan ulang pembinaan tiga tahun atau ubah kontrak pembina sedia ada. Ujian ulang tayang keluaran beku tidak boleh dianggap penerimaan API pengeluaran.
