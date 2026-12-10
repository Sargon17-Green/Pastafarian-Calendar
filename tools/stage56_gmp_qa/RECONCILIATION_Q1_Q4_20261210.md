# Penyelarasan bukti dan kontrak — 2026-12-10
PROJECT_ID: PC-BRANCH-PHP-MALAY

HEAD QA yang diaudit: `1ca3cde40d6c35bd5d51d03cd10e2215db09b32f`; HEAD pengeluaran: `fcaf1674d2c4125b6794fd37312f68d11aa2a8dd`. Kedua-duanya disahkan melalui GitHub sebelum rekod ini. Titik sambungan 8108879e7e3fe090f225f08b1fa7d3130341e4c1 ialah sejarah (52 komit di belakang).

## Audit bebas arkib sedia ada
Semua lima ZIP dimuat turun semula, cap SHA-256 dipadankan dan CRC semua entri disemak. Manifes disahkan tanpa melaksanakan semula calon.
| Bukti | Artifak | SHA-256 | Entri CRC | Entri manifes |
|---|---:|---|---:|---:|
| Mentah | 15263468829 | 27f6de6de2ff525e32d5d5f7bc55ce41ebeae9d488212f5c07a6a74ee800b500 | 81 | 80 |
| Q1 | 16212464388 | fd93d4f3db96ef81b25d935c303a3c4bd10d3e502a096a9ad59689de968b31a1 | 20 | 19 |
| Q2 | 16260901686 | 55bff981dbe71a053fbe245745ca48fbc0eb06e50fc51de98ce8bdabf56cadbb | 49 | 47 |
| Q3 | 16264860590 | 56c27c325f1437f2c9a86e872302bf3b7b855993e3a5a575a52af2164a4fe205 | 26 | 25 |
| Q4 persediaan | 16264314560 | 08ca5e1730c1c0120f7624a0742bfc720a00f9c2f0d91884dea5885b6e7568a9 | 200 | 199 |

Manifes Q1 tersarang yang dikecualikan oleh manifes luar Q2 sepadan tepat dengan manifes ZIP Q1 asal. ZIP Q1 dalam Q2 dan ZIP Q2 dalam Q3 sepadan bait demi bait dengan ZIP yang dimuat turun secara berasingan. Jangkaan Q1 dalam Q2 juga sepadan. Sintaks skrip Q1 dalam ZIP diuji menggunakan compile Python, lulus; SHA-256 skrip fcd91f3bb47477a99a8c7747ac409b10caa10952970ff0dbce76c66aae85141a. Jangkaan beku SHA-256 6439606714aa67975b1c923dda1f3fd75739dfbc4ba6a4151924a201a198dc47.

Run dan kerja sebenar, percubaan 1, semuanya completed/success, log dimuat turun:
- Q1 48158850584 / 147805570092 / 14a7f39f0b74421c6fbf78c6f893e4b9c16ba80a: sintaks dan pelaksanaan exit0, 9 sasaran, 45 komponen, 27 pintu, 2 jahitan, CPU 15.69s, dinding 17.58s, RSS 202884 KiB; ruang alamat 2 GiB.
- Q2 48255064673 / 148134632910 / f73d32feea1e7ce8f0d0279fbdd3adb5f2a385a1: 9/45 dan 19 jahitan/38 sasaran/190 komponen; hanya kelayakan terhad.
- Q3 48263885939 / 148164343436 / 27d5d0697277a4278c5bc7a6a9635c3d83f7aca7: subset negatif/pemulihan exit0, CPU 82.44s, dinding 82.48s, RSS 205848 KiB; bukan ujian positif Stage55 penuh.
- Q4 48266702402 / 148173849281 / 0dc46ca5efd6344d9e5241749a40ecdef5d494ad: Q4_PREPARED_NOT_DISPATCHED; dispatch_ready=false; full_native_dispatched=false; stage56_accepted=false.

## Percanggahan rekod dasar
COORDINATE_PARITY_AMENDMENT_A_20261207.md secara nyata merekodkan pilihan A pemilik pada 7 Disember dan menggantikan hanya syarat keras kesamaan mentah yang menggunakan dua sistem koordinat berbeza. Kelulusan 8 Disember meliputi Q1–Q3 terhad dan persediaan Q4 sahaja. Q4_PREPARATION_20261209.md, item kontrak 5 dan halangan mentah, masih menggambarkan syarat keras sebelum pindaan. Rekod hamparan 9 Disember turut bertanya semula A/B. Ini percanggahan dokumentasi, bukan bukti keputusan pemilik membatalkan A. Jangan menafsirkan semula kegagalan CI sejarah sebagai lulus atau melonggarkan sebarang pintu lain. Kekalkan raw_parity=false, hasil CI mentah failure, dan hasil gate koordinat dalaman terhad berasingan daripada CI pembalut failure. Sebarang perbezaan selepas penukaran tepat c,t sekali sebanyak -1721425 masih kegagalan keras.

## Langkah seterusnya
Persediaan sahaja telah selesai. Kebenaran baharu yang khusus diperlukan bagi reka bentuk dan pelaksanaan integrasi Q4 penuh serta perubahan topologi QA/CI yang diperlukan; jangan menganggap pindaan A membenarkan perkara tersebut. Jangan menghantar Q4, mengulangi pasangan atau mengubah sumber pengeluaran, aliran kerja, main, gabungan atau keluaran berdasarkan rekod ini. Rekod ini ialah tambahan dokumentasi sahaja; bukan kontrak baharu dan bukan penerimaan Stage56.
