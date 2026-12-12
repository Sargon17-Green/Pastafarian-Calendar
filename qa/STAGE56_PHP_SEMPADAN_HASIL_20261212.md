# QA PHP · Enam konteks sempadan pintu

PC-BRANCH-PHP-MALAY · 2026-12-12 · Keputusan 8, 11 dan 13

**Lulus bagi enam konteks sahaja.** Pintu −1 dan +1 masing-masing masih berada dalam selang lama pada hari tepat. Indeks selang hanya bertambah pada hari berikutnya. Bilangan calon sauh kekal pada hari tepat, tetapi pangkat berubah pada kedua-dua pintu.

[Kontrak](STAGE56_PHP_SEMPADAN_KONTRAK_20261212.md) · [Komit diuji](https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/fd509e0482674dc0a0053d21e414de92655989ca) · [Kerja](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48987695931/job/150674875476) · [ZIP](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48987695931/artifacts/16622646073)

Setiap sel tahun menunjukkan bilangan calon / pangkat 1-asas.

| Hari pengiraan | Selang k | Tahun 4999 | Tahun 5000 | Tahun 5001 |
|---:|---:|---:|---:|---:|
| -13334750 | -2 | 7 / 6 | 44 / 23 | 5 / 1 |
| -13334749 | -2 | 5 / 5 | 44 / 34 | 4 / 4 |
| -13334748 | -1 | 6 / 6 | 43 / 41 | 6 / 5 |
| -13333902 | 0 | 5 / 1 | 41 / 13 | 5 / 5 |
| -13333901 | 0 | 6 / 1 | 41 / 24 | 5 / 1 |
| -13333900 | 1 | 7 / 3 | 38 / 31 | 5 / 4 |

## Bukti

- SHA QA `fd509e0482674dc0a0053d21e414de92655989ca`. Larian 48987695931, kerja 150674875476, percubaan 1 selesai dengan jayanya. Kunci nama 48987695856 berjaya. Kerja asas 48987695885 dilangkau oleh syarat induk. Tiada penjanaan semula hari asas atau eksport 271 tuple.
- PHP 8.3.37 64 bit dan Node 22.16.0. Semakan sintaks PHP 3/3 dan Node lulus. Masa dinding dan RSS maksimum masing-masing 33.96 s, 53908 KiB dan 0.14 s, 61760 KiB. Dua kod keluar sifar, kedua-dua stderr kosong.
- PHP `fcaf1674d2c4125b6794fd37312f68d11aa2a8dd` dengan pepohon src `d5cfb0dbe02187404829f6b8e5d9a5e2b97dc974`. [Hasil PHP asal](bukti/sempadan_20261212/php.json) SHA256 `6049794adbc4785a0c5b5495ed04048f9d6262fe9c3c1f8e761d8ef9835971f8` dibekukan sebelum sumber Scroll `cc2cf0b422757a5e7c33218ce30cffa8f99c6786` diambil. Kedua-dua semakan cap berjaya.
- Semua 43 pintu (−21 hingga 21), 317 pasangan calon terisih dikira mengikut konteks dan tahun, 18 pangkat, 90 medan tahun, 12 jahitan dan lapan kawalan negatif disahkan. Scroll mengira pangkat secara bebas. Python mengenumerasi semula pasangan daripada peta PHP dan menyemak pilihan pada pangkat yang dilaporkan.
- ZIP 16622646073, 6010 bait, SHA256 `e93af862a054ecdaec53ee226f0a7972aeea6444b8a9a1c69e5145956c722395`. CRC 17/17 dan manifes 16/16, enam blob skop sama dengan komit. Arahan audit dari akar QA selepas memuat turun ZIP sebagai sempadan.zip

```sh
python3 -B tools/stage56_gmp_qa/audit_sempadan_20261212.py sempadan.zip e93af862a054ecdaec53ee226f0a7972aeea6444b8a9a1c69e5145956c722395 6010 fd509e0482674dc0a0053d21e414de92655989ca
```

## Batas dan sambungan

Keputusan 8 menetapkan persediaan untuk penggunaan dan keluaran selepas 55 tahap. Stage56 ialah label sejarah bagi kerja ini. Status kekal `NOT_ACCEPTED`. Tiada perubahan pengeluaran atau penerbitan.

Pintu +1 ialah hari −13333901, pintu dalaman tahun 5000 dengan potongan wajib pada jurang keenam. Gunakan semula hasil PHP beku untuk menguji penyedia dan laluan PATCH22/PATCH23 secara terpencil pada tiga tahun, dengan panggilan balik dipercayai daripada Scroll yang bebas. Ujian ini belum membuktikan pembinaan struktur, semua tarikh atau integrasi automatik.
