# QA · Liputan pintu untuk tiga tahun bersebelahan

PC-BRANCH-PHP-MALAY · 2026-12-12 · Keputusan 8, 11 dan 13

## Soalan terhad

[Ujian harian pintu +1](STAGE56_PHP_PINTU_SATU_HASIL_20261212.md) memanggil PATCH22/PATCH23 melalui pemacu QA. Ia tidak menggunakan pembina Stage56OptInDateTupleApi56. Pembina QA itu memerlukan tepat 27 indeks dari −12 hingga 14. Periksa had ini pada enam konteks PHP beku dan pengesah QA berasingan. Jangan ubah pengesah atau antara muka sedia ada.

## Kaedah

1. Calon asal daripada ZIP 16622646073, SHA256 fail PHP JSON `6049794adbc4785a0c5b5495ed04048f9d6262fe9c3c1f8e761d8ef9835971f8`. Saksi sendiri daripada ReferenceCalendar dipin. Kali ini perlu rekod lengkap saksi bagi ketiga-tiga tahun dan semua pintu dalam setiap julat. Tiada pengiraan semula calon PHP, pembinaan struktur atau pengiraan tuple.
2. Asingkan 27 indeks tetap daripada peta PHP. Panggil pembina sebenar untuk setiap konteks. Penerimaan pembina hanya dijangka jika setiap indeks bagi tahun 4999 hingga 5001 tersedia. Jika ada indeks yang diperlukan di luar julat, padankan hanya penolakan STAGE56_API_GATE_MISSING_OR_TYPE. Rekod hasil sebenar sebelum merumuskan keserasian. Penolakan mengikut kontrak bukan kecacatan atau bukti kejayaan laluan harian.
3. Pengesah QA baharu hanya menerima julat tepat G_buka(4999) hingga G_tutup(5001), termasuk kedua-dua hujung. Tiga tahun berturutan masing-masing mempunyai 6 hingga 137 jurang. Maka 19 hingga 412 pintu, di bawah had 600. Sahkan konteks, sumber, lima medan setiap tahun, dua jahitan, sauh, indeks tepat, semua hari saksi dan semua syarat pengesah tahun asal. Asal-usul saksi kekal tanggungjawab pemanggil.
4. Bagi setiap konteks, uji pertukaran saksi hari lain, sumber salah, indeks hilang, indeks tambahan, pertukaran indeks tanpa mengubah bilangan, mutasi hari dalaman, tahun salah dan jahitan putus. Semak sebab khusus setiap penolakan dan pulihkan input asal. Syarat lulus meliputi enam keputusan pembina seperti diramalkan, enam julat sah, 48 penolakan dan enam pemulihan.
5. Induk `bef6b4a5d8467e899c8e645558367bd8f4a29906`, satu percubaan. Had 60 s setiap proses, PHP 512 MiB, Node ruang lama 384 MiB, RSS 524288 KiB, kerja 8 minit. Audit SHA, log, kod keluar, stderr, ZIP dan manifes. Tiada perubahan src, pemasangan pengeluaran, penggabungan atau penerbitan. Stage56 NOT_ACCEPTED.
