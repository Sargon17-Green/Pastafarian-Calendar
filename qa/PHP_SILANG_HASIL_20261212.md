# Kelayakan PHP · Pengasingan dua konteks disahkan dalam pemacu QA

PC-BRANCH-PHP-MALAY · 2026-12-12 · Keputusan 8, 11, 13 dan 14

**Semua 45268 tuple sepadan.** Tarikh sasaran yang sama memberi hasil berlainan pada setiap satu daripada 11317 tarikh bertindih apabila hari pengiraan bertukar antara −13333901 dan −13333900. Pada tarikh sasaran −13333900, urutan ID ialah (5000, 13, 1, 15, 69) dan (5000, 1, 1, 10, 84). Cache yang hanya menggunakan tarikh sasaran sebagai kunci akan mencampuradukkan kedua-duanya.

[Kontrak](PHP_SILANG_KONTRAK_20261212.md) · [Komit ujian](https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/285a19ef17362188ddd4a44e613d97dd082fb192) · [Kerja 150718132038](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49001206588/job/150718132038) · [Artifak 16627933741](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49001206588/artifacts/16627933741) · [ZIP disimpan](bukti/silang_20261212/silang.zip)

| Semakan | Keputusan |
|---|---|
| Sumber | PHP `fcaf1674d2c4125b6794fd37312f68d11aa2a8dd` dan saksi Scroll `cc2cf0b422757a5e7c33218ce30cffa8f99c6786`. ZIP 16621939555 dan 16623017600 disahkan termasuk CRC 82/82 dan manifes 80/80 |
| Laluan utama | 5032 kelompok, 45268 tuple, 226340 komponen, 5039 muatan struktur, 40229 penggunaan semula dalam kelompok |
| Kawalan | 44/44 ditolak dengan kod tepat, 88/88 kelompok pemulihan, 792 tuple tambahan sepadan. Input tidak berubah |
| Sumber pengiraan | PHP 8.3.37 64 bit, 15.05 s, RSS 55780 KiB. Penyediaan Python 0.34 s dan audit 0.46 s. Tiga proses keluar sifar dan stderr kosong |
| CI | Larian 49001206588 berjaya pada percubaan pertama. Semakan nama 49001206494 berjaya. Log kerja, empat blob, SHA, artifak dan semua baris jejak disemak |
| Integriti | ZIP 306087 bait, CRC 20/20, manifes 19/19. SHA-256 jejak `7f74595451c7ed6c1110636289c16fe63124086de52ac0223eeb6520a768235c` |

```sh
python3 -B tools/stage56_gmp_qa/audit_silang_20261212.py zip qa/bukti/silang_20261212/silang.zip 458da41399089d8d6a98fa2b08ab78f0b0fb4685f1d2c030e4249efde9248aa0 306087 285a19ef17362188ddd4a44e613d97dd082fb192
```

## Skop bukti

Satu kernel dan satu objek PATCH23 berkongsi proses. Cache milik pemacu QA dilupuskan setiap kali kelompok selesai. Python memeriksa jawapan yang dibekukan selepas perbandingan Scroll terdahulu. API pilihan masuk dengan julat tetap belum diuji melalui kaedah tarikhnya dalam larian ini. Konteks kedua masih memerlukan indeks −14 dan −13 yang tiada dalam pembina tetap.

Langkah seterusnya ialah menguji cache sebenar kaedah kelompok API QA dengan dua konteks yang muat dalam julat asal, menggunakan struktur beku melalui pengganti penyedia khusus ujian. Periksa bilangan panggilan, penolakan selepas sebahagian kelompok diproses dan pemulihan tanpa mengulang pembinaan tahun. Kekalkan penolakan untuk julat tidak diliputi. Tiada perubahan pengeluaran, promosi GMP, penggabungan atau penerbitan. Stage56 kekal NOT_ACCEPTED.
