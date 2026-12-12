# QA PHP · Laluan harian pada pintu +1

PC-BRANCH-PHP-MALAY · 2026-12-12 · Keputusan 8, 11 dan 13

**Semua 11317 tarikh sasaran sepadan bagi satu hari pengiraan −13333901.** Skop ini meliputi setiap hari dari −13339657 hingga −13328341, termasuk kedua-dua jahitan tahun. Kesamaan melibatkan 56585 komponen. Ujian menggunakan kod pengeluaran dipin dalam pemacu QA berasingan.

[Kontrak](STAGE56_PHP_PINTU_SATU_KONTRAK_20261212.md) · [Penjanaan terdahulu](STAGE56_PHP_SEMPADAN_HASIL_20261212.md) · [Komit diuji](https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/b6b45ec4479fce281fbe19196741be066d7fd533) · [Kerja 150676551931](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988228806/job/150676551931) · [Artifak 16621939555](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988228806/artifacts/16621939555)

| Tahun | Hari sepadan | Potongan | Bulan | Digit pangkat | PHP (s) | RSS PHP (KiB) | Scroll (s) | RSS Scroll (KiB) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 4999 | 2947 | 6 | 46 | 4503 | 41.53 | 188244 | 0.84 | 121248 |
| 5000 | 4677 | 6 | 40 | 7337 | 111.21 | 342016 | 1.94 | 140332 |
| 5001 | 3693 | 6 | 47 | 5846 | 74.43 | 241140 | 1.45 | 134276 |

## Apa yang disahkan

1. Larian 48988228806 pada SHA `b6b45ec4479fce281fbe19196741be066d7fd533`, percubaan pertama berjaya. Kunci nama 48988228701 berjaya. PHP 8.3.37 64 bit, Node 22.16.0. Kod keluar sifar dan stderr kosong bagi ketujuh-tujuh proses. Had masa dan ingatan dipatuhi. Puncak heap PHP tertinggi 333447168 bait.
2. Input PHP dibekukan dalam larian 48987695931 sebelum saksi Scroll diambil. Tiada pengulangan penjanaan PHP. Sumber PHP `fcaf1674d2c4125b6794fd37312f68d11aa2a8dd` dan Scroll `cc2cf0b422757a5e7c33218ce30cffa8f99c6786`. Pemanggil membekalkan calon PHP dan panggilan balik dipercayai daripada Scroll secara berasingan. Semua 22 pintu yang digunakan sepadan.
3. YearStructureProvider56::buildVerified, pangkat dan songsangannya, serta DateTuplePatch23::calendarDate melalui PATCH22 dijalankan dalam QA. Scroll memadankan semua lapan medan struktur setiap tahun, bilangan serta pangkat tenunan tepat dan lima komponen setiap tuple. Nama dibandingkan mengikut ID 1-asas menggunakan katalog Melayu yang dipin. Sembilan kawalan negatif ditolak dengan sebab khusus.
4. Pada G₁, potongan wajib tahun 5000 berlaku selepas enam jurang. Pada hari itu ID potongan 12 berada pada hari ke-345. Keesokannya ID 13 bermula pada hari pertama. Tiada potongan wajib pada tahun 4999 atau 5001.
5. ZIP 95252 bait, SHA256 `4473f8a72d4a4043345bd28a8ddc2dbb981bfdb4fca1938d0c3badce67212e15`. CRC 41/41 dan manifes 40/40. Audit Python bebas menyemak empat blob, sumber, cap input dan keluaran, turutan bukaan serta penutupan bulan, liputan potongan, setiap tuple, jahitan, had dan laporan. Audit ini membina semula tuple daripada struktur PHP. Pengiraan rujukan bebas bagi struktur dan pangkat ialah tugas Scroll.

## Semakan semula tanpa menjana tarikh

Kedua-dua ZIP disimpan dalam cabang QA. Jalankan dari akar repositori dengan Python 3.12.

```sh
python3 -B tools/stage56_gmp_qa/audit_sempadan_20261212.py qa/bukti/sempadan_20261212/sempadan.zip e93af862a054ecdaec53ee226f0a7972aeea6444b8a9a1c69e5145956c722395 6010 fd509e0482674dc0a0053d21e414de92655989ca
python3 -B tools/stage56_gmp_qa/audit_pintu_satu_20261212.py qa/bukti/pintu_satu_20261212/pintu.zip 4473f8a72d4a4043345bd28a8ddc2dbb981bfdb4fca1938d0c3badce67212e15 95252
```

## Batas

Laluan ini tidak menggunakan Stage56OptInDateTupleApi56. Pemeriksaan kod pada blob `a5a5ff7c5224b736d11e4046a516c017f9dd7805` mendapati kontrak API QA tersebut menerima tepat 27 indeks −12 hingga 14. Empat daripada enam konteks memerlukan pintu di luarnya. Ini dapatan skop, bukan kegagalan larian API. Uji keserasian secara berasingan tanpa melonggarkan kontrak asal.

Status sejarah Stage56 kekal NOT_ACCEPTED. Keputusan 8 merangkumi persediaan penggunaan selepas 55 tahap. Kelayakan semua tarikh dan penyambungan automatik tanpa saksi luar masih belum terbukti. Tiada perubahan pengeluaran, promosi GMP, penanda aras berpasangan, gabungan atau penerbitan.
