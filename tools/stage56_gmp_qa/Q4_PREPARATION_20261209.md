# Persediaan Q4 — Stage56 PHP + Bahasa Melayu
Tarikh: 2026-12-09

## Status

**Q4_PREPARED_NOT_DISPATCHED. Stage56 kekal NOT_ACCEPTED.**

Skop yang dilaksanakan di sini hanyalah penyediaan prasyarat, inventori kerja dan pengesahan bukti Q1–Q3. Tiada proses Native Q4 penuh dijalankan, tiada `workflow_dispatch` dipanggil, dan tiada perubahan dibuat pada cabang pengeluaran, `main`, gabungan atau keluaran.

## Identiti sumber

| Perkara | Nilai |
|---|---|
| Projek | `PC-BRANCH-PHP-MALAY` |
| Cabang pengeluaran | `PHP+Bahasa-Melayu` |
| HEAD pengeluaran | `fcaf1674d2c4125b6794fd37312f68d11aa2a8dd` |
| Komit sumber kanonik | `cc2cf0b422757a5e7c33218ce30cffa8f99c6786` |
| Cabang QA | `PHP+Bahasa-Melayu-source-shape-qa` |
| HEAD QA selepas Q3 | `27d5d0697277a4278c5bc7a6a9635c3d83f7aca7` |

HEAD pengeluaran masih sama dengan sumber yang digunakan untuk Q1–Q3. Bukti QA tidak menggantikan bukti Native pada cabang pengeluaran.

## Rantaian bukti yang disahkan

### Q1 — pembekuan jangkaan bebas

- Run: `48158850584`, selesai dengan `success`.
- HEAD QA: `14a7f39f0b74421c6fbf78c6f893e4b9c16ba80a`.
- Artifak: `16212464388`, SHA-256 `fd93d4f3db96ef81b25d935c303a3c4bd10d3e502a096a9ad59689de968b31a1`.
- SHA-256 `expected.json`: `6439606714aa67975b1c923dda1f3fd75739dfbc4ba6a4151924a201a198dc47`.
- Keputusan: pembekuan jangkaan bebas berjaya; ini bukan penerimaan Stage56.

### Q2 — perbandingan terhad

- Run: `48255064673`, kerja `Kelayakan Q2 terhad` selesai dengan `success`.
- HEAD QA: `f73d32feea1e7ce8f0d0279fbdd3adb5f2a385a1`.
- Artifak: `16260901686`, SHA-256 `55bff981dbe71a053fbe245745ca48fbc0eb06e50fc51de98ce8bdabf56cadbb`.
- Sembilan sasaran dan 45 komponen dibandingkan.
- Struktur dalaman: 19 jahitan, 38 sasaran dan 190 komponen, berasaskan Python/Scroll.
- Calon PHP kekal bertanda `Q2_CANDIDATE_ONLY_NOT_ACCEPTANCE`.
- Keputusan: Q2 terhad berjaya; Stage56 tidak diterima.

### Q3 — penolakan, sempadan dan pemulihan

- Run: `48263885939`, kerja `Kelayakan Q3 penolakan dan pemulihan` selesai dengan `success`.
- HEAD QA: `27d5d0697277a4278c5bc7a6a9635c3d83f7aca7`.
- Artifak: `16264860590`, SHA-256 `56c27c325f1437f2c9a86e872302bf3b7b855993e3a5a575a52af2164a4fe205`.
- PHP 8.3.37, 64-bit; GMP tidak dimuatkan.
- Had proses: ruang alamat 512 MiB; CPU 82.44 s; masa dinding 82.48 s; RSS 205,848 KiB; tiada `ENOMEM`.
- Ujian negatif Stage55 yang dilaksanakan secara terhad: enam struktur tidak sah, dua kegagalan bajet sifar langkah, satu pengecualian pembekal dan pemulihan pada sasaran sama. Ujian positif Stage55 sembilan sasaran tidak diulang dalam Q3 (`stage55_positive_targets=0)); liputan sembilan sasaran/45 komponen berada dalam bukti Q2.
- Ujian Q3 lain: lapan kes pembekal tidak sah, tiga kes pintu tidak sah, satu ketidakpadanan PATCH22, dua sempadan koordinat, dua kes ranking, empat sempadan ranking, satu pemulihan cache dan pemeriksaan ketakmutasian.
- Tuple pemulihan disemak terhadap oracle Python/Scroll daripada jahitan dalaman Q2.
- Keputusan: `Q3_NEGATIVE_RECOVERY_PASS_NOT_STAGE56_ACCEPTANCE`.

Percubaan awal yang menjalankan keseluruhan ujian Stage55 tamat pada 898 saat dan terkena had sumber. Ia tidak menghasilkan keputusan semantik. Percubaan akhir Q3 menggantikan pengulangan mahal itu dengan subset negatif Stage55 yang ditetapkan di atas; ia tidak mendakwa lulus keseluruhan ujian Stage55.

## Pintu luar yang masih gagal

Run pengeluaran: `46142645805`, HEAD `fcaf1674d2c4125b6794fd37312f68d11aa2a8dd`.

Artifak bukti luar: `15263468829`, SHA-256 `27f6de6de2ff525e32d5d5f7bc55ce41ebeae9d488212f5c07a6a74ee800b500`.

Dalam run ini, kerja-kerja Native Stage55 dan komponen Stage56 berikut selesai dengan `success`: Stage55 lima komponen; pembekal struktur; hirisan pengeluaran; B1 frontier; B2 rank; B3 adjoint; B4 ranker; GMP terpencil; GMP sederhana; dan prapintu profil tahun sebenar B5. Namun, kerja `external-reference-differential` gagal.

Laporan perbandingan mentah berstatus `MISMATCH` bagi tahun 4999, 5000 dan 5001. Medan yang tidak sepadan termasuk `bowls`, `drop46_order`, `response_first`, `response_step` dan `next_bowl_id` (medan `response_step` bagi tahun 4999 tiada perbezaan yang direkodkan). Laporan `differential-report.json` bagi perbandingan semantik rujukan luaran berstatus `EXTERNAL_SEMANTIC_DIFFERENTIAL_PASS_NOT_PHP_B5`; ini bukan bukti eksport pengeluaran PHP lulus. Laporan mentah PHP dalam `sauce-compare-report.json` kekal `MISMATCH`. Diagnostik anjakan koordinat `-1721425` lulus, tetapi laporan menetapkan dengan jelas `raw_mismatch_still_fails=true`. Diagnostik koordinat itu **bukan** kelulusan perbandingan mentah.

Oleh itu, ketidakpadanan perbandingan mentah kekal sebagai penghalang penerimaan penuh. Q1, Q2 dan Q3 tidak membatalkannya dan tidak boleh digunakan untuk menandakan Stage56 sebagai diterima.

## Inventori aliran kerja pengeluaran

Semua cap berikut merujuk fail pada HEAD pengeluaran `fcaf1674d2c4125b6794fd37312f68d11aa2a8dd`.

### Aliran kerja kanonik

`.github/workflows/canonical-names-lock.yml`  
Git blob: `22ab2a9aed7020f8dea8a23dd144ddc169a4b7ee`.

Aliran kerja ini dicetuskan oleh `push` dan `pull_request`; kerja-kerja Stage56 mengehadkan cabang kepada `PHP+Bahasa-Melayu`. Tiada hubungan `needs` antara kerja-kerja Stage56 di bawah; setiap satunya ialah pintu berasingan, bukan satu proses integrasi penuh.

| Kerja | Had aliran kerja |
|---|---:|
| `stage55-five-components-native` | 20 minit |
| `stage56-structure-provider-native` | 17 minit |
| `stage56-production-slices-native` | 17 minit |
| `stage56-weaving-frontier-b1-native` | 16 minit |
| `stage56-weaving-rank-b2-native` | 16 minit |
| `stage56-weaving-adjoint-b3-native` | 16 minit |
| `stage56-weaving-ranker-b4-native` | 16 minit |
| `stage56-isolated-gmp-qa` | 65 minit |
| `stage56-isolated-gmp-medium-qa` | 20 minit |
| `stage56-real-year-profile-b5-preflight-native` | 3 minit |
| `external-reference-differential` | 70 minit |

### Aliran kerja komponen berasingan

| Fail | Git blob | Pencetus |
|---|---|---|
| `.github/workflows/php-malay-stage36-discovery18.yml` | `44b5c6b756505d0510e7dcb08ecdf12d28a2edc3` | Cabang pengeluaran; `workflow_dispatch`; Stage36, bukan integrasi Stage56 |
| `.github/workflows/php-malay-stage56-slices.yml` | `924e7402d2dbf576bca2d36fd0bcb83a76efc6ae` | Cabang pengeluaran dan perubahan laluan berkaitan; `workflow_dispatch` |
| `.github/workflows/php-malay-stage56-unbounded-choice.yml` | `05314916cb6e9de3ebd4d410ff9113aa890bbd07` | Cabang pengeluaran dan perubahan laluan berkaitan; `workflow_dispatch` |
| `.github/workflows/php-malay-stage56-weaving-b1.yml` | `5ad612acda20206d5323efe9f67178076ba7ef19` | Cabang pengeluaran dan perubahan laluan berkaitan; `workflow_dispatch` |
| `.github/workflows/stage56-php-malay-cutlet-oracle.yml` | `784345975755965957adf2fd38d5d2d1c9720545` | Cabang pengeluaran; tiada `workflow_dispatch` |

Aliran kerja komponen ini tidak membentuk bukti Q4 penuh. Keputusan berasingan tidak boleh digabungkan secara pentadbiran untuk mendakwa satu proses Native bersepadu telah lulus.

## Kontrak Q4 yang perlu dipatuhi sebelum pelaksanaan

1. **Satu proses integrasi penuh.** Semua lima medan dan struktur tahun sebenar mesti diuji dalam satu proses bersepadu. Jangan pecahkan kepada tiga proses tahunan dengan bajet 900 saat setiap satu lalu menamakannya kelulusan Native penuh.
2. **Sumber dan oracle dipisahkan.** Kerja pembekuan jangkaan kanonik yang baca sahaja menghasilkan jangkaan. Proses calon hanya menerima input yang cap dan asalnya disahkan. Perbandingan bebas dijalankan dalam kerja berasingan.
3. **Runtime dipinkan.** PHP 8.3.37, 64-bit. Jalankan garis dasar tanpa GMP dahulu. Jika GMP tiada, keputusan ujian GMP ialah `NOT_RUN`, bukan `PASS`. Proses GMP tambahan memerlukan skop dan kebenaran berasingan.
4. **Had proses.** `memory_limit=512M`; `RLIMIT_AS=536870912`; CPU dan masa dinding masing-masing maksimum 900 saat; watchdog 898 saat dengan eskalasi pembunuhan proses; output terhad; rekod RSS; jejak `mmap/mremap/brk`; semakan `ENOMEM`.
5. **Pintu perbandingan mentah kekal wajib.** Jangan gunakan `continue-on-error`, jangan langkau atau label semula kegagalan, dan jangan menukar diagnostik anjakan koordinat menjadi kelulusan.
6. **Pintu pendahuluan.** Sebelum dispatch, sahkan semula HEAD pengeluaran, cap setiap aliran kerja dan ujian, semua keputusan pendahuluan yang diperlukan, serta artifak Q1–Q3 yang belum luput.
7. **Kebenaran.** Dokumen ini tidak memberikan kebenaran untuk dispatch Q4 penuh, menolak ke cabang pengeluaran, menggabungkan, mengubah `main` atau menerbitkan keluaran.

## Keputusan persediaan

- Inventori aliran kerja dan cap sumber telah direkodkan.
- Rantaian bukti Q1–Q3 telah disahkan.
- Pintu perbandingan mentah masih gagal.
- Tiada kerja Q4 penuh yang setara dengan satu proses integrasi penuh dalam inventori semasa.
- Status akhir persediaan: **Q4_PREPARED_NOT_DISPATCHED**.
- Status penerimaan projek: **Stage56 NOT_ACCEPTED**.
