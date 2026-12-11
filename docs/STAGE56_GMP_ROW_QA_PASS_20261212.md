# Stage56 — keputusan QA calon GMP row (2026-12-12)

PROJECT_ID: PC-BRANCH-PHP-MALAY  
Cawangan QA: qa/php-malay-stage56-production-candidate-20261210  
Commit ujian: 00013aff0cbe80f4545430f5c2f6352c64b529e0  
Run: 48894841744  
Job: 150370530974  
Keputusan: **PASS — QA calon terpencil sahaja; Stage56 NOT_ACCEPTED**

## Perubahan ujian

Satu pembaikan ujian sahaja ditambah pada commit ujian: output daripada require tests/stage56_weaving_frontier.php ditangkap dengan output buffering dan dibandingkan tepat dengan rentetan yang dijangka:

STAGE56_WEAVING_FRONTIER_B1 vectors=120 prefixes=18302 words=3940 rejected=6 status=PASS

Jika output berbeza walaupun satu aksara, ujian berhenti dengan mesej khusus pada STDERR. Ini mengekalkan stdout proses PHP untuk rekod JSON Lines sahaja. Perbandingan commit b70f93b8046ec7869905c0b3f7dfdbc062016f26...00013aff0cbe80f4545430f5c2f6352c64b529e0 mengesahkan satu fail ujian sahaja berubah (+7/-0); tiada perubahan algoritma GMP, recurrence, cache, kod pengeluaran, main, merge atau release.

## Keputusan pelaksanaan

- GitHub Actions run 48894841744: completed / success.
- Job 150370530974: completed / success.
- Masa: mula 2026-12-11T23:05:33Z, selesai 2026-12-11T23:07:40Z; 127 saat.
- PHP 8.3.37 NTS; sambungan GMP dimuatkan.
- memory_limit PHP: 512M.
- Had proses oracle: 900 saat; had kerja: 18 minit.
- Lint PHP: 4/4 PASS (BigInt, MonthWeavingInterleaving56, MonthWeavingRanker56 dan skrip calon).
- Python oracle exit: 0.
- stderr.txt: 0 bait.
- Ringkasan stdout yang tepat:

STAGE56_GMP_ROW_ORACLE row_sets=127 cells=446715 small_vectors=120 small_words=3940 month_shape_samples=9 max_days=5778 php_peak_rss_kib=116728 status=PASS

## Liputan yang disahkan

1. **120 vektor kecil:** semua vektor panjang 1–4 bulan dengan kiraan 1, 2 atau 3 diperiksa. Enumerasi DFS bebas mengesahkan 3,940 perkataan; rank/unrank satu-asas calon dan garis dasar dibandingkan.
2. **Kesamaan DP:** 120 set kecil dibandingkan sel demi sel dengan garis dasar BigInt. Oracle Python bebas mengira semula setiap sel menggunakan integer Python dan math.comb; SHA-256 baris kanonik dibandingkan bagi semua 127 set baris.
3. **127 set baris / 446,715 sel:** 120 vektor kecil, tiga bentuk bulan, tiga vektor hari sintetik dan satu vektor maksimum.
4. **Bentuk bulan:** 34, 45 dan 46 bulan, empat hari sebulan; rank pertama, pertengahan dan terakhir diuji, sembilan sampel keseluruhan.
5. **Vektor hari besar sintetik:** 4,126, 4,244 dan 5,567 hari, serta vektor maksimum 5,778 hari.
6. **Sempadan:** 5,778 diterima; 5,779 ditolak. Rank sifar dan rank melebihi jumlah ditolak.
7. **Ranker wrapper:** 1,301 perkataan bagi vektor [4,4,4] diuji melalui laluan ranker GMP dan garis dasar.
8. **Memori:** peak RSS proses PHP 116,728 KiB, di bawah had 524,288 KiB. Tiada timeout.

## Artifak dan integriti

- Artifak ID: 16577954110.
- Nama: php-malay-stage56-gmp-row-00013aff0cbe80f4545430f5c2f6352c64b529e0.
- Saiz ZIP: 2,315 bait.
- SHA-256 ZIP: ab0b4f7c6febc56828ad39474c5623d0c672ac94e6cb2cb5e7c2c049778acaf4.
- GitHub digest sepadan dengan SHA-256 ZIP.
- ZIP integrity: 11/11 entri lulus.
- PROJECT_ID.txt sepadan dengan PC-BRANCH-PHP-MALAY.
- SHA.txt sepadan dengan commit ujian 00013aff0cbe80f4545430f5c2f6352c64b529e0.
- oracle-exit.txt mengandungi exit 0; stderr.txt kosong.
- Empat fail lint merekodkan “No syntax errors detected”.

Pautan:
- Commit ujian: https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/00013aff0cbe80f4545430f5c2f6352c64b529e0
- Run: https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48894841744
- Artifak: https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48894841744/artifacts/16577954110

Run pendamping Canonical Names Lock 48894841739 juga berjaya.

## Tafsiran dan had bukti

Keputusan PASS membuktikan calon GMP row sepadan dengan garis dasar dan oracle bebas dalam skop ujian yang dinyatakan, termasuk 446,715 sel DP, 120 vektor kecil, sampel rank/unrank dan had 5,778 hari.

Keputusan ini **bukan** penerimaan Stage56 atau kebenaran integrasi produksi. Vektor hari besar dan bentuk bulan ialah sintetik, bukan input tahun sebenar 4999/5000/5001. Ujian maksimum 5,778 membuktikan semua sel DP, jumlah dan penolakan rank luar julat; ia tidak mendakwa full valid-word rank/unrank pada 5,778 hari. Tiada perbandingan prestasi hujung-ke-hujung pada input tahun sebenar dijalankan. Laluan BigInt kekal laluan lalai; calon GMP kekal opt-in QA sahaja.

Stage56 kekal NOT_ACCEPTED. Tiada perubahan kod pengeluaran, PATCH22/PATCH23, main, merge atau release.

## NEXT — benchmark real-year GMP disediakan

Pelan dan kontrak terperinci tersedia dalam docs/STAGE56_GMP_ROW_REAL_YEAR_BENCHMARK_PLAN_20261212.md. Ia menetapkan sumber kanonik luaran cc2cf0b422757a5e7c33218ce30cffa8f99c6786, calculation_jdn=-13334246, gerbang Scroll/JavaScript, tiga ulangan berpasangan bagi setiap tahun, 18 proses PHP maksimum, 900 saat/512 MiB, ambang median ≥10% setiap tahun dan syarat 5001 ≤810 saat. Input kekal EXTERNAL_REFERENCE_NOT_PHP_PROVIDER; penyedia PHP produksi belum disahkan.

A — luluskan satu kempen benchmark mengikut kontrak; pelaksanaan memerlukan kebenaran ini secara berasingan. B — jangan jalankan sehingga provenance penyedia PHP produksi disahkan atau hentikan pengoptimuman. Stage56 kekal NOT_ACCEPTED. Tiada eksport atau benchmark dijalankan dalam penyediaan pelan ini.
