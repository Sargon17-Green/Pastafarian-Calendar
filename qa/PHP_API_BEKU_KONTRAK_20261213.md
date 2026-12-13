# PHP · Dua konteks sebenar dalam API QA

PC-BRANCH-PHP-MALAY · 13 Disember 2026 · Keputusan 8, 11, 13 dan 14

Uji kaedah kelompok API dan pengesah sebenar dengan satu kernel dan dua objek. Hanya pembekal struktur diganti. Induk tunggal 59446adffaf213f3488360b12a253547fd46f8dc. Empat fail baharu sahaja. Satu percubaan. Kekalkan julat −12 hingga 14 dan maksimum sembilan sasaran. Tiada pembinaan tahun, eksport asas, penanda aras, promosi GMP, integrasi atau penerbitan.

- A ialah −13334246 daripada [eksport asas](bukti/asas_20261212/eksport.zip), B ialah −13333901 daripada [G₁](bukti/pintu_satu_20261212/pintu.zip). Semak SHA-256, CRC, manifes, hari pengiraan, tahun, saksi dan peta. Input PHP 77944 bait dengan SHA-256 126752e463163f2de98e4196fbeb7a356e61d4aabf66ad4d0493407f54b1f0ba hanya mengandungi peta, konteks, rekod tahun dan struktur.
- Gunakan 11317 tarikh bertindih secara menaik A→B kemudian menurun B→A, serta 2620 tarikh baki A sekali. Wajib 5324 kelompok, 47888 tuple, 239440 komponen dan 25254 pasangan unik. Bagi setiap kelompok rekod tarikh, konteks, tahun yang dipanggil mengikut urutan dan SHA-256 senarai tuple JSON UTF-8 padat. Semak semua cap terhadap pemasangan bebas Python daripada potongan dan kiraan bulan terkumpul. Tiada cache antara kelompok. Semua tarikh bertindih mesti berbeza antara konteks.
- Bagi setiap tahun dalam setiap konteks, suntik struktur silang kemudian ID bulan sifar dalam ujian berasingan. Dua tahun lain mesti dimuatkan dahulu. Wajib penolakan STAGE56_API_CUTLET_PARTITION_TOTAL dan STAGE56_API_WEAVING_ID, 12 penolakan tepat, 24 kelompok pemulihan dengan 216 tuple tambahan termasuk jahitan dan sasaran berulang. Input tidak berubah.
- PHP 8.3.37 64 bit tanpa GMP, 512 MiB dan 180 saat. Python 90 saat setiap proses, 30 saat audit G₁. RSS maksimum 524288 KiB dan had kerja 10 minit. Keluar sifar dan stderr kosong. Periksa kerja, log, SHA, artifak dan jejak dari luar selepas CI.

Perbandingan bagi semua hari menggunakan struktur beku. Hanya 271 sampel asas mempunyai perbandingan tuple luar terdahulu dan kesemua 11317 hasil G₁ mempunyai perbandingan Scroll terdahulu. Bukti ini tidak meliputi penjanaan bebas saksi untuk hari sebarang atau penerimaan pengeluaran. Stage56 kekal NOT_ACCEPTED.
