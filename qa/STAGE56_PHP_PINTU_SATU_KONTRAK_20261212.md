# QA pengendalian pintu +1 oleh penyedia tahun PHP

PC-BRANCH-PHP-MALAY · 2026-12-12 · Keputusan 8, 11 dan 13

## Mengapa pintu +1

[Ujian sempadan](STAGE56_PHP_SEMPADAN_HASIL_20261212.md) menghasilkan enam konteks PHP. Pada hari tepat G₁ = −13333901, tahun 5000 bermula selepas G₋₅ dan berakhir pada G₄. Potongan dalaman di G₁ wajib selepas enam jurang. Dua jiran masing-masing mempunyai minimum enam jurang. Ini menguji peralihan dua arah, had bawah bilangan jurang dan potongan wajib dalam satu konteks. Tiada pengulangan penjanaan PHP atau eksport hari asas.

## Pemisahan dan kriteria

- Induk `c6dc2cbb89975de9347b717bad8ef3510ae64f04`. Gunakan indeks 4 dalam hasil PHP asal bercap SHA256 `6049794adbc4785a0c5b5495ed04048f9d6262fe9c3c1f8e761d8ef9835971f8`. PHP menyediakan calon, jiran dan peta. Saksi dipercayai dijana sendiri oleh ReferenceCalendar daripada sumber Scroll `cc2cf0b422757a5e7c33218ce30cffa8f99c6786` tanpa membaca calon. Sahkan 22 pintu yang digunakan pada kedua-dua sumber.
- Gunakan kod PHP asal `fcaf1674d2c4125b6794fd37312f68d11aa2a8dd` secara baca sahaja. Jalankan YearStructureProvider56::buildVerified berasingan untuk 4999, 5000 dan 5001 mengikut urutan. Sahkan bilangan tenunan, pangkat dan songsangan pangkat. Panggil DateTuplePatch23::calendarDate melalui PATCH22 bagi setiap hari, dengan paling banyak satu langkah dari sauh. Panggilan balik struktur hanya boleh memulangkan struktur bagi tahun yang disahkan. Katalog Melayu dipin, nama literal ditukarkan secara padanan ketat kepada ID 1-asas.
- Scroll mengesahkan kelapan-lapan medan struktur termasuk setiap kedudukan tenunan, bilangan dan pangkat tepat, potongan wajib hanya bagi tahun 5000 dan kelima-lima komponen tuple pada setiap hari. Jumlah dijangka 2947 + 4677 + 3693 = 11317 hari. Tiada pensampelan. Setiap tahun mesti menolak tiga kerosakan dengan sebab khusus bagi identiti tahun, tenunan dan tuple terakhir.
- Satu percubaan pada induk dipin. Kerja 25 minit, PHP 8.3.37 64 bit 512 MiB dan 900 s setiap tahun, Node 22.16.0 ruang lama 384 MiB dan 180 s setiap proses. RSS maksimum 524288 KiB, kod keluar sifar, stderr kosong. Henti pada kegagalan pertama dan simpan bukti. Sahkan kerja, log, SHA, ZIP, CRC, manifes, dua jahitan dan semua tuple secara berasingan.
- Skop terhad kepada penyambungan komponen dalam pemacu QA. Saksi luaran masih diperlukan oleh pembekal dipercayai. Tiada penyambungan automatik pengeluaran, promosi GMP, penanda aras berpasangan, perubahan cabang pengeluaran atau penerbitan. Label sejarah Stage56 kekal NOT_ACCEPTED.
