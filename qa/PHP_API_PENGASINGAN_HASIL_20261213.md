# PHP · Pengasingan kelompok dalam API pilihan masuk

PC-BRANCH-PHP-MALAY · 13 Disember 2026 · Kelayakan selepas 55 tahap mengikut keputusan 8

**Kesemua 54 tuple dalam enam kelompok sepadan dengan rujukan Python.** Ujian ini memanggil kaedah sebenar `calendarDates` dengan satu kernel, dua objek API dan pengganti pembekal struktur sintetik. [Kontrak](PHP_API_CONTEXT_ISOLATION_KONTRAK_20261213.md) · [Ujian pemacu terdahulu](PHP_SILANG_HASIL_20261212.md)

## Dua kegagalan sebelum PHP

| Komit | Kerja | ZIP asal dan SHA-256 |
|---|---|---|
| `26597ec9bbcae8402be7dd6442df167eeb60f9d9` | [49098199283](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49098199283/job/151029991194) | [16669507335](bukti/api_20261213/gagal_1.zip) · 14094 bait · `f8f91d4ac0f5bdc362fc732743fcb39bbb60f3a56ff4ff7a16ad1b480ebbabf8` |
| `e73ad72d1547b4ba862e0f2017119797aa2f542b` | [49098341684](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49098341684/job/151030455271) | [16669541796](bukti/api_20261213/gagal_2.zip) · 14084 bait · `39623f1e8edc6083d8a4acf3fd22e2ff739a55c2adc4ce3c65d398ce1d6aa9c9` |

Kedua-dua log menunjukkan langkah 3 keluar dengan kod 1. Kedua-dua ZIP mengandungi sepuluh cap pertama dan tiada kod keluar PHP. CRC dan tujuh baris manifes dalaman setiap ZIP disahkan. Baris ke-11 memeriksa `src/BigInt.php`. Pengeluaran `fcaf1674d2c4125b6794fd37312f68d11aa2a8dd` mempunyai blob `3ec9a816ed2c704998018abab36efa5a8e98d20c`. Asas QA `af817e83cd79336e3bdc349c166e01118000b4be` dan kedua-dua komit gagal menggunakan `049bdf73242b24a51357da1ab832df6c92c69d83`. Perbezaannya satu baris untuk mengisi ruang kosong dalam hasil darab. Mengeluarkan tiga import global tidak membetulkan semakan ini.

## Pembetulan dan bukti

[Komit 52d560e1](https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/52d560e175d898d2468e3cc385b9abe92fb611db) mengikat kedua-dua blob secara berasingan. Kandungan src dan tests sama dengan asas QA. Dua belas cap QA diperiksa. Pemacu merekodkan setiap tuple sebenar. Python membandingkan setiap komponen menggunakan sempadan terkumpul dan carian binari, bebas daripada rutin pemasangan PHP. Saksi 16623030937 disemak termasuk 27 pintu tetap, tiga konteks dan sembilan rekod tahun.

- [Larian 49103636788 dan kerja 151047172940](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49103636788/job/151047172940) berjaya. PHP 8.3.37 64 bit tanpa GMP, 512 MiB, had 180 s, masa dinding 0.03 s, RSS 19248 KiB, keluar 0, stderr kosong.
- [Artifak 16671627514](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49103636788/artifacts/16671627514) dan [salinan](bukti/api_20261213/lulus.zip) 19542 bait, SHA-256 `d8300c8df6e8a71a92a59b5379cc8d9353aced3521022b8c43a57af3f3b727e5`. ZIP dalaman 20624 bait, SHA-256 `18daf182bb60e373b7e8ed8730f4f8357897d59ab64abcc6b1f929caad4ce202`. CRC luar 2/2, dalaman 18/18 termasuk direktori, manifes 16/16. Ketiga-tiga blob perubahan dipadankan dan audit luar talian menghasilkan laporan yang sama bait demi bait.
- Dua urutan bagi −13333902 dan −13333901. Sembilan sasaran bersama memberikan hasil berbeza bagi setiap konteks. Setiap kelompok berjaya memuatkan setiap tahun sekali. Semua 270 komponen sepadan termasuk dua kelompok pemulihan. Saksi silang, struktur silang, kegagalan selepas tahun pertama, kelompok sepuluh dan konteks −13333900 ditolak mengikut kod tepat.
- Lima salinan bukti yang dirosakkan secara tempatan ditolak atas sebab yang dijangka. Ujian meliputi cap berganda, cap sumber QA, nama potongan, bilangan panggilan dan stderr. Tiada ulangan PHP.

## Batas dan langkah seterusnya

Pengasingan pada struktur sintetik telah disahkan. Langkah berikutnya menggunakan [eksport asas 16613469878](bukti/asas_20261212/eksport.zip) dan [G₁ 16621939555](bukti/pintu_satu_20261212/pintu.zip) tanpa pembinaan semula. Dua konteks ini muat dalam julat tetap. Pengeluaran dan kontrak API tidak berubah. Tiada penerimaan menyeluruh, promosi GMP, penggabungan atau penerbitan. Label sejarah Stage56 kekal NOT_ACCEPTED.
