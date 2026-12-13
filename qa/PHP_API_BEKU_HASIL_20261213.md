# PHP · Pengasingan kelompok API dengan enam struktur beku

PC-BRANCH-PHP-MALAY · 13 Disember 2026 · Kelayakan penggunaan selepas 55 tahap

**Kesemua 47 888 tuple utama sepadan dengan pemasangan bebas Python daripada struktur tersimpan.** Dua hari pengiraan meliputi 25 254 pasangan unik. Bagi 11 317 tarikh yang bertindih, setiap tarikh menghasilkan tuple berlainan apabila konteks berubah. Tiada pencampuran hasil dikesan dalam kedua-dua urutan.

[Kontrak](PHP_API_BEKU_KONTRAK_20261213.md) · [Keputusan sintetik dan dua kegagalan terdahulu](PHP_API_PENGASINGAN_HASIL_20261213.md) · [Ujian pemacu QA terdahulu](PHP_SILANG_HASIL_20261212.md)

## Apa yang diuji

Satu proses PHP menggunakan satu kernel dan dua objek API pilihan masuk. Kod sebenar `calendarDates`, cache setempat, PATCH22, PATCH23 dan pengesah struktur digunakan. Pengganti pembekal khusus ujian membaca enam struktur bagi tahun 4999, 5000 dan 5001. API kekal pada 27 indeks −12 hingga 14 dan maksimum sembilan sasaran setiap kelompok.

| Hari pengiraan | Julat sasaran inklusif | Pasangan unik | Bukti luar bagi tuple |
|---|---|---:|---|
| A · −13334246 | −13340403 hingga −13326467 | 13 937 | 271 sampel asas, iaitu 75, 97 dan 99 mengikut tahun |
| B · −13333901 | −13339657 hingga −13328341 | 11 317 | 11 317 perbandingan Scroll terdahulu |

Sebagai contoh, pada sasaran −13336710, A memberikan (4999, Akkad, 1, tiga bahagian daripada lima, 109) dan B memberikan (5000, tanduk, 1, harimau bintang, 1). Kunci cache yang mengabaikan hari pengiraan boleh memilih tahun yang salah.

- Dua laluan bertindih A→B menaik dan B→A menurun memberikan 45 268 tuple. Dua bahagian di luar pertindihan menambah 2620 tuple A. Jumlah 5324 kelompok, 239 440 komponen dan 5331 muatan tahun. Setiap tahun dimuat sekali bagi setiap kelompok yang memerlukannya.
- Dua tahun yang sah dimuat dahulu sebelum kerosakan pada tahun ketiga. Enam pertukaran struktur antara konteks ditolak dengan `STAGE56_API_CUTLET_PARTITION_TOTAL`. Enam ID bulan sifar ditolak dengan `STAGE56_API_WEAVING_ID`. Kesemua 24 kelompok pemulihan, termasuk 216 tuple tambahan, sepadan.
- Setiap baris jejak menyimpan konteks, sasaran, urutan muatan tahun serta kod penolakan atau cap SHA-256 bagi senarai tuple sebenar. Python mengira hasil melalui sempadan potongan dan kiraan awalan bulan serta memeriksa setiap cap. Enam salinan jejak yang diubah ditolak pada baris yang tepat. Ujian ini menggunakan perubahan konteks, susunan sasaran, panggilan berulang, cap silang, kod penolakan dan cap pemulihan.

## Bukti larian

[Komit ujian 6fb606a3](https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/6fb606a31ddf560451c408ce7b1e04ad50f6db23) menambah empat fail QA pada induk `59446adffaf213f3488360b12a253547fd46f8dc`. [Larian 49104255713 dan kerja 151049114710](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49104255713/job/151049114710) berjaya. [Semakan nama](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49104255708/job/151049114864) berjaya. SHA, log, empat blob dan artifak diperiksa. Ketiga-tiga proses keluar sifar dengan stderr kosong.

| Proses | Masa dinding | RSS maksimum |
|---|---:|---:|
| Penyediaan Python | 0.28 s | 27 144 KiB |
| PHP 8.3.37 64 bit tanpa GMP | 32.85 s | 20 040 KiB |
| Audit Python | 0.40 s | 27 720 KiB |

[Artifak 16671739505](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49104255713/artifacts/16671739505) · [ZIP tersimpan](bukti/api_20261213/beku.zip) · 286378 bait · SHA-256 `ec95c239d2d5dc7c5b4fc92b558a317a3b0d0f4d0bccd6b29a137b246a2d3913` · CRC 17/17 · manifes 16/16. Kesemua 5360 baris jejak disahkan semula. SHA-256 jejak `cae27d58ab852081dce207f8b44f882fc9f90eae424b5e62ff0fd2c9b633111c`.

## Pengikatan di luar talian

[Penjana asas 16617654184](bukti/asas_20261212/penjana.zip) dan [penjana sempadan 16622646073](bukti/sempadan_20261212/sempadan.zip) membekalkan semula 27 pintu setiap konteks serta enam rekod tahun. Apabila digabungkan dengan enam struktur daripada [eksport asas 16613469878](bukti/asas_20261212/eksport.zip) dan [G₁ 16621939555](bukti/pintu_satu_20261212/pintu.zip), hasilnya sama dengan kesemua 77944 bait input ujian. SHA-256 `126752e463163f2de98e4196fbeb7a356e61d4aabf66ad4d0493407f54b1f0ba`. Audit menolak setiap satu daripada 54 perubahan pintu dan 30 perubahan medan tahun secara berasingan. Ini membuktikan keserasian keluaran yang disimpan. Larian API masih menggunakan input beku.

Audit ZIP boleh diulang dari akar cabang QA tanpa melaksanakan PHP.

```sh
python3 -B tools/stage56_gmp_qa/audit_api_beku_20261213.py zip qa/bukti/api_20261213/beku.zip ec95c239d2d5dc7c5b4fc92b558a317a3b0d0f4d0bccd6b29a137b246a2d3913 6fb606a31ddf560451c408ce7b1e04ad50f6db23
```

Untuk audit semua ZIP API, kawalan dan 271 sampel, gunakan [core.py kanonik](https://github.com/Sargon17-Green/pastafari-calendar/blob/cc2cf0b422757a5e7c33218ce30cffa8f99c6786/implementations/python/pastafari_calendar/core.py) daripada komit yang dinyatakan. Simpan salinan bacaan sahaja sebagai core.py di akar kerja. Audit menyemak blob `e99f6a6b2413bed2f972ef24360a466df59e34cd` dan membaca dua katalog secara statik.

```sh
python3 -B tools/stage56_gmp_qa/audit_bukti_api_20261213.py core.py
```

## Had bukti dan sambungan

Ujian ini tidak mengesahkan pembinaan langsung struktur, semua hari pengiraan atau perbandingan luar baharu untuk semua tuple. Empat daripada enam konteks sempadan masih di luar liputan pembina tetap. Hari −13333900 memerlukan indeks −14 dan −13. Kekalkan penolakan pembina asal. Pengeluaran `fcaf1674d2c4125b6794fd37312f68d11aa2a8dd` tidak berubah. Tiada promosi GMP, penanda aras pasangan, penggabungan atau penerbitan. Stage56 ialah label sejarah dan kekal NOT_ACCEPTED.

Langkah QA seterusnya ialah menguji pengikatan satu pakej konteks sebelum panggilan API. Gunakan keluaran penjana tersimpan dan sahkan identiti setiap struktur dengan cap yang dipin secara berasingan. Uji pertukaran nama yang masih sah bentuknya, penggantian struktur berlabel semula dan penolakan awal empat konteks di luar julat. Sahkan tiada panggilan pembekal ketika ditolak dan pemulihan dalam proses yang sama. Elakkan pembinaan semula, eksport asas dan ulangan penuh semua tarikh.
