# Diagnosis pemacu QA bagi hari selepas pintu +1

PC-BRANCH-PHP-MALAY · 2026-12-12

[Larian 48989479790, kerja 150680468793](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48989479790/job/150680468793) gagal pada SHA `7d941cf57895cd2492800ba83b60ca59e8c260c7`. Kunci nama 48989479796 berjaya. [Artifak 16622941646](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48989479790/artifacts/16622941646), [salinan ZIP](bukti/selepas_pintu_20261212/gagal.zip) 5091 bait, SHA256 `6bab4bd700b6693d6771932741403274e330518cce67cf83cc9e3fb5e452f76d`. CRC 18/18, manifes 17/17.

Semakan sintaks lulus. Saksi Scroll keluar 0, stderr kosong, SHA256 `c26c28603a21688f64a572ba74a88cb1fc0ac01ae5157d201ca26c2c3aeeb12f`. Tahun 4999 terhenti selepas 36.98 s pada baris 82 pemacu PHP, RSS 281244 KiB, kod PHP 2, langkah CI 1. Kelas Stage56YearStructureValidator56 dipanggil tanpa import ruang nama Pastafari\\Stage01\\Patches. Fail telah dimuatkan, namun nama kelas pendek dirujuk dalam ruang nama global. Keluaran JSON kosong. Tiada perbandingan struktur 4999. Tahun 5000 dan 5001 belum dijalankan.

## Skop pembetulan

Tambah satu import dan semakan is_callable sebelum pengiraan. Tiada perubahan pengesah, penyedia, oracle, calon atau had. Satu larian pada SHA pembetulan dengan induk `7d941cf57895cd2492800ba83b60ca59e8c260c7`. Ikat semula cap saksi dan ZIP gagal. Tiada struktur 4999 disimpan untuk digunakan semula. Pembinaan tahun 4999 diperlukan untuk menyelesaikan semakan yang gagal, diikuti dua tahun yang belum diuji jika berjaya. [Kontrak asal](STAGE56_PHP_SELEPAS_PINTU_KONTRAK_20261212.md) kekal. Tiada perubahan pengeluaran atau penerimaan Stage56.
