# Audit akhir diagnostik kanonik Stage56 — 2026-12-11

## Status dan bukti

- Projek: PC-BRANCH-PHP-MALAY. Komit diuji: `d6c5f56b5d4b66fb29c4f35ce9c5ef07cce19db0`; pokok: `42e3c10c21c42a7b0bc437a8449735923ccab0b7`; prapemeriksaan 333/333 blob, lint PHP 2/2, sintaks Python dan JavaScript lulus.
- Bukti tempatan: `Downloads\PC_PHP_MALAY_CANONICAL_SPLIT_20261211_165238_726309\PC_PHP_MALAY_CANONICAL_SPLIT_EVIDENCE.zip`. 18503 bait; SHA256 `39cf6ce0157427fef4b378c4e2399a61766e55cd970bf3be8563e74c2b308e68`; CRC 15/15, 14/14 entri manifes mengikut saiz dan SHA256; 15/15 bait entri sepadan fail direktori. SHA256 prapemeriksaan `a5ceb22c8494a02eb04c8093e9a7f979e8e9cebead50a10004972745d0cb39cd`.
- Satu pelancaran sahaja, bermula 14:52:38.729569Z, tamat 15:08:39.528384Z; pelancar exit2, STOPPED/QA_CANDIDATE_EXIT, cleanup=true.
- Python 3.11.0: exit0, 30.359s; Scroll Node26.7.0: exit0, 15.094s; jumlah45.453s. Calon PHP8.3.37 NTS x64 tanpa GMP, had heap512M: exit124, watchdog900.157s, stderr0, stdout9 bait (MULA A01). Tiada actual.json dan tiada pembanding dilaksanakan.

## Audit data rujukan (tanpa larian semula)

Audit baca sahaja bebas daripada pelancar: JSON mentah kedua-dua enjin sama; fixture SHA256 `7718db363ec9c916bb84b993db53f95a1e0c5bd9f99ab187f9897d6d11e25038` dan blob katalog `e01ddb69525e866bad46b943189c3f5050750a03` disahkan daripada fail GitHub. Q1 terbenam dalam pelancar dipinkan SHA256 `6439606714aa67975b1c923dda1f3fd75739dfbc4ba6a4151924a201a198dc47`. Audit mengesahkan 9/9 tuple Q1, 27 pintu, 15 medan tahun, dua jahitan, urutan 10 sasaran, katalog 17/47 dan pemetaan indeks tepat untuk kesemua 10 tuple (50 komponen rujukan). Semua 11 semakan bebas lulus. A07 rujukan baharu pada -13334246: (5000, kala jengking, 503, perigi, 56). SHA256 data rujukan beku `e1896519a58b8aec17d3eb4bc190e8a49ea3eb6f7fa5632ed130d3ec3b1b7680`. Fail itu kekal belum diadili terhadap calon; bukan PASS calon.

## Profil calon

| Kumpulan bulan | Pembinaan DP bermula | Selesai | DP awal (s) | Jumlah DP selesai (s) |
| --- | ---: | ---: | ---: | ---: |
| 34 | 8 | 8 | 66.391483 | 122.127607 |
| 45 | 16 | 16 | 57.305638 | 142.536320 |
| 46 | 10 | 9 | 215.394172 | 386.800071 |

319 peristiwa DP: 34 mula, 252 baris, 33 tamat. Jumlah tempoh DP selesai 651.463998s; DP ke-34 sekurang-kurangnya 25.974453s hingga baris29, jadi sekurang-kurangnya 677.438451s (75.26% daripada 900.157s). Jumlah ini tidak ditambah kepada tempoh unrank kerana DP boleh berlaku di dalam unrank. Kumpulan unrank pertama merekodkan 4125 posisi (92.937326s, 7 bina semula suffix), kumpulan kedua 4243 posisi (156.504997s, 15 bina semula); tiada baldi lengkap bagi kumpulan ketiga. Puncak heap PHP terukur 350224384 bait (334 MiB), bukan RSS OS dan bukan ukuran lengkap selepas baris terakhir. Tiada bukti kehabisan memori atau kesalahan tuple, tetapi masa gagal dan ketiadaan keluaran calon adalah nyata.

Kod dipinkan: `src/Patches/MonthWeavingInterleaving56.php` blob a522a7b18a48a711da4b1803aa75da86802255c0. Fungsi rebuildSuffix membina baris DP tepat melalui cumulative + weight * following[target]; laluan biasa menyimpan baris aktif dan titik semak setiap 8 baris. `MonthWeavingRanker56::fastEngineFor` memilih enjin biasa tanpa bendera eksperimen scratch/fused. Profil menyokong fokus kos pembinaan baris dan pembinaan semula, bukan perubahan semantik. Profil tidak membuktikan bahawa alternatif scratch/fused lebih pantas atau sesuai, dan persekitaran Windows berprofil tidak setara dengan Q4 Linux terdahulu.

## Cadangan langkah seterusnya — belum diluluskan

A: Sediakan satu calon pengoptimuman QA terasing, tanpa pelaksanaan baharu. Audit dahulu hasil scratch/fused terdahulu supaya tiada percubaan gagal diulang; pilih perubahan terhad dengan invariant kesamaan setiap sel DP, urutan leksikografi, rank/unrank songsang, 5778 hari maksimum, dan tiada GMP pada calon. Tetapkan ujian kecil bebas (semua perkataan sah bagi vektor kecil, rank 1 dan terakhir, penolakan luar julat, sempadan panjang), pembandingan baris berbanding rekuren asal, dan ukur bilangan pembinaan serta masa/heap; kekalkan semantik A01–A10 dan 50 komponen rujukan yang sudah dibekukan. Perubahan kod pengeluaran, pelaksanaan QA baharu atau pelonggaran had tidak termasuk. Sebarang kempen pelaksanaan selepas draf perlu kelulusan khusus.

B: Kekalkan bukti dan hentikan pengoptimuman Stage56 sekarang.

Tiada ulangan, tiada perubahan sumber, tiada Q4 Native tambahan, main, gabungan atau keluaran. Stage56 NOT_ACCEPTED. Audit ini bukan penerimaan atau hasil ujian baharu.
