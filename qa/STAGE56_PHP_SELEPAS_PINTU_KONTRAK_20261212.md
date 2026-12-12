# QA · Hari selepas pintu +1 dengan julat beralih

PC-BRANCH-PHP-MALAY · 2026-12-12 · Keputusan 8, 11 dan 13

[Ujian sampul](STAGE56_PHP_SAMPUL_HASIL_20261212.md) membuktikan bahawa pembina QA tetap tidak meliputi dua indeks yang diperlukan oleh c = −13333900. Bilangan pintu kekal 27. Uji laluan terasing melalui SampulPintuQa56 dan YearStructureProvider56 tanpa mengubah Stage56OptInDateTupleApi56 atau julat tetapnya. Pemacu terdahulu masih menyokong arahan asal tanpa argumen tambahan. Hanya mod `selepas` dijalankan.

1. Gunakan konteks keenam daripada keluaran PHP beku, SHA256 `6049794adbc4785a0c5b5495ed04048f9d6262fe9c3c1f8e761d8ef9835971f8`. Sahkan G₁+1, selang 1 dan julat −14 hingga 12 termasuk kedua-dua hujung melalui saksi Scroll bebas. Tiada penjanaan PHP berulang. Semak semua indeks, hari, tahun dan jahitan sebelum pembinaan.
2. Gunakan sumber asal, had dan prosedur perbandingan [ujian harian](STAGE56_PHP_PINTU_SATU_KONTRAK_20261212.md). Tambah pengesahan penuh struktur oleh Stage56YearStructureValidator56. Tiada potongan wajib kerana hari pengiraan bukan pintu. Potongan biasa masih dibenarkan.
3. Semak tahun 4999, 5000 dan 5001 mengikut urutan, masing-masing 4163, 5349 dan 4628 hari. Kesemua 14140 tuple (70700 komponen), dua jahitan, semua medan struktur, pangkat dan bilangan tenunan mesti sama. Sembilan kawalan negatif dengan sebab khusus. Tiada pensampelan atau penanda aras.
4. Satu percubaan pada induk `3ffd4574f08aeb6be84add61363f25a4bf516184`. Kerja 25 minit, PHP 8.3.37 64 bit 512 MiB 900 s setiap tahun, Node 22.16.0 ruang lama 384 MiB 180 s setiap proses. RSS 524288 KiB, sifar kod keluar dan stderr kosong. Audit SHA, log, ZIP dan semua hari.
5. Had hasil kekal pada dua konteks harian yang berbeza jika kedua-duanya lulus. Tiada pengubahsuaian src, integrasi pengeluaran, promosi GMP, penggabungan atau penerbitan. Label sejarah Stage56 kekal NOT_ACCEPTED.
