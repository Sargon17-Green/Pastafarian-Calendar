# Pelan benchmark berpasangan GMP row pada input tahun kanonik 4999/5000/5001

PROJECT_ID: PC-BRANCH-PHP-MALAY  
Cawangan QA: qa/php-malay-stage56-production-candidate-20261210  
Asas kod QA yang disemak: f4f81c60e96adb2fb426169f4ebc3f552bd3a8ed  
Status: **BENCHMARK_PASS_QA_ONLY_NOT_ACCEPTED — Stage56 NOT_ACCEPTED**

## 1. Tujuan dan skop

Mengukur sama ada laluan aritmetik baris GMP yang opt-in dalam MonthWeavingRanker56/MonthWeavingInterleaving56 memberi peningkatan prestasi yang bermakna berbanding laluan BigInt lalai apabila kedua-duanya menerima input tenunan bulan bagi tahun kanonik 4999, 5000 dan 5001.

Ini ialah benchmark terasing untuk ranker tenunan bulan sahaja: count, rank bagi perkataan tenunan sebenar, dan unrank semula pada rank tersebut. Ia **bukan** benchmark hujung-ke-hujung pembinaan struktur tahun oleh PHP dan bukan bukti bahawa PHP mempunyai penyedia tahun produksi yang telah disahkan.

### Had provenance yang mesti dikekalkan

Penemuan sumber terdahulu menyatakan PHP_PRODUCTION_PROVIDER=NOT_AUTHENTICATED, CONTEXTUAL_ANCHOR=NOT_PINNED dan GENUINE_EXPORTS=0. Oleh itu input yang dirancang di sini datang daripada pelaksanaan rujukan kanonik luaran yang dipinkan dan disemak silang dengan Scroll; rekodnya mesti kekal berlabel EXTERNAL_REFERENCE_NOT_PHP_PROVIDER. Jangan tukar label itu kepada production_export dan jangan dakwa ia keluaran penyedia PHP produksi.

Untuk tujuan mengukur kernel ranker pada input tahun sebenar yang mempunyai asal-usul sumber yang boleh diaudit, ini ialah sempadan yang sah dan eksplisit. Jika penerimaan yang dikehendaki memerlukan data yang dijana oleh penyedia PHP produksi, benchmark ini tidak menutup keperluan tersebut; penyedia PHP bebas dan sauh Year5000 kontekstual masih perlu disahkan secara berasingan.

## 2. Kunci sumber dan konteks input

### Sumber kanonik luaran

- Repositori: Sargon17-Green/pastafari-calendar.
- Commit sumber tetap: cc2cf0b422757a5e7c33218ce30cffa8f99c6786.
- calculation_jdn tetap: -13334246. Nilai ini ialah konteks boleh ulang yang dipilih daripada FOUNDATION_JDN; ia bukan sauh universal bagi Year5000.
- Pelaksana Python rujukan: implementations/python/pastafari_calendar/core.py, Git blob SHA-1 yang dikenal pasti dalam audit sumber: e99f6a6b2413bed2f972ef24360a466df59e34cd. SHA-256 bait sebenar mesti direkodkan semula oleh exporter pada larian provenance.
- Enjin JavaScript pantas tambahan: browser/pastafari-calendar-fast.js, SHA-256 9855be62ebe9e9e24d301f849dc010e8195fa8cf7857b45c492b60a2bb0c60ef. Ia bukan oracle normatif.
- Oracle Scroll bebas: verification/reference-oracle/reference.mjs, SHA-256 21c103d3540eb5481445a190cef98f2628de7eb90b7240879fede0d519cf4a95.
- Teks Scroll normatif: sources/מגילת העיתים.md, SHA-256 d36b0c944b4685d1aa1d89bb20a8dd530ee3167c897dcdf85161a7ec0dde9c96.
- Pengisytiharan hierarki oracle: docs/authority/ORACLE-AUTHORITY.md, SHA-256 029db4ce5b9a8a99565d277472eddb764ab80f80b2c5085e24cad826d699abb9.

Year5000 mesti dijana semula daripada calculation_jdn yang sama; jangan guna sauh angka yang dipetik daripada konteks lain. Exporter memetakan monthWeave sifar-asas kepada month_weaving satu-asas, open_gate_day=start_jdn-1 dan close_gate_day=end_jdn. Perubahan pemetaan ini mesti kekal nyata dalam audit dan ujian.

### Kunci kod PHP yang diukur

Pada asas QA f4f81c60e96adb2fb426169f4ebc3f552bd3a8ed, blob berikut telah dibaca terus daripada GitHub:

| Fail | Git blob SHA-1 |
|---|---|
| src/BigInt.php | 049bdf73242b24a51357da1ab832df6c92c69d83 |
| src/Patches/MonthWeavingInterleaving56.php | d544a15e58f88d882f8bbb7017d6f00b3b329bc8 |
| src/Patches/MonthWeavingAdjoint56.php | 3ef5161edc28e298b111c352548bac865f339694 |
| src/Patches/MonthWeavingRanker56.php | 3f7aecb69220ca15ab107d260c1bbc20e7707398 |

Laluan baseline ialah MonthWeavingRanker56 lalai (gmpRowExperiment=false). Laluan calon ialah konstruktor yang sama dengan gmpRowExperiment=true. GMP mesti dimuatkan dalam kedua-dua mod supaya persekitaran sepadan; baseline tetap menggunakan laluan BigInt dan tidak boleh jatuh balik secara senyap daripada calon. Sebelum larian, semua empat blob di atas mesti sepadan tepat; jika mana-mana berubah, pelan ini perlu disemak dan SHA pelaksanaan baharu direkodkan.

## 3. Gerbang provenance — wajib lulus sebelum PHP diukur

Satu job provenance berasingan akan menggunakan checkout bersih repositori kanonik pada commit cc2cf0b422757a5e7c33218ce30cffa8f99c6786 dan menjalankan alat sedia ada, tanpa mengubah checkout sumber:

1. tools/stage56_export_external_canonical_reference.py menghasilkan satu JSON rujukan deterministik bagi 4999/5000/5001 dengan calculation_jdn=-13334246, bersama fail .sha256. Alat ini mengesahkan origin, HEAD, status bersih, bait Git sebenar dan SHA-256 pelaksana Python serta fail JavaScript.
2. tools/stage56_external_semantic_samples.py menghasilkan sampel tuple Python berikat SHA-256 daripada checkout yang sama.
3. tools/stage56_export_external_gate_witness.py menghasilkan saksi 27 kedudukan gate yang berikat kepada SHA JSON rujukan dan commit sumber.
4. tools/stage56_verify_independent_gates.mjs mesti mengesahkan semua 27 kedudukan gate terhadap Scroll bebas.
5. tools/stage56_verify_external_reference.mjs mesti mengesahkan tahun, sempadan, month_lengths dan keseluruhan month_weaving terhadap ReferenceCalendar Scroll; sampel tuple daripada Python dan enjin JavaScript tambahan juga mesti sepadan dengan Scroll.

Rekod wajib: origin, commit, status worktree, versi Python/Node, Git blob dan SHA-256 sumber, calculation_jdn, sauh Year5000, SHA-256 JSON rujukan, SHA-256 sampel Python, SHA-256 saksi gate, laporan kedua-dua verifier, stdout, stderr dan exit code. Fail eksport dan semua sidecar disimpan tanpa pengubahsuaian.

Jika satu sahaja gerbang gagal, SHA tidak sepadan, checkout kotor, konteks sauh berbeza atau status sumber bukan EXTERNAL_REFERENCE_NOT_PHP_PROVIDER, hentikan kempen. Jangan jalankan sebarang proses PHP dan jangan gunakan data sintetik sebagai pengganti.

## 4. Protokol benchmark berpasangan

### Input dan proses

Satu fail JSON rujukan yang sama, dengan satu SHA-256 tetap, digunakan untuk semua proses dan semua mod. Setiap proses menerima: laluan JSON, SHA-256 yang dipinkan, nombor tahun, dan mod bigint atau gmp. Harness PHP QA baharu akan mengesahkan identiti projek, status provenance luaran, commit sumber, calculation_jdn, sauh, rekod tahun, jumlah hari, kiraan setiap ID bulan, susunan first/last dan SHA input sebelum memanggil ranker.

Bagi setiap proses, dalam urutan yang sama:

1. count(month_lengths);
2. rank(month_lengths, month_weaving) menggunakan ID bulan satu-asas daripada eksport;
3. unrank(month_lengths, rank) dan bandingkan seluruh perkataan hasil dengan month_weaving asal.

Satu objek ranker digunakan dalam satu proses bagi ketiga-tiga operasi, sama seperti urutan profiler B5 sedia ada. Setiap pasangan baseline/calon dan setiap ulangan berjalan dalam proses PHP baharu; tiada cache atau objek dikongsi antara proses.

### Bilangan ulangan dan susunan

Tiga ulangan berpasangan bagi setiap tahun: 3 tahun × 3 ulangan × 2 mod = 18 proses PHP. Susunan dipasangkan dan diseimbangkan untuk mengurangkan bias susunan:

| Ulangan | 4999 | 5000 | 5001 |
|---|---|---|---|
| 1 | BigInt kemudian GMP | GMP kemudian BigInt | BigInt kemudian GMP |
| 2 | GMP kemudian BigInt | BigInt kemudian GMP | GMP kemudian BigInt |
| 3 | BigInt kemudian GMP | GMP kemudian BigInt | BigInt kemudian GMP |

Semua 18 proses dijalankan secara bersiri pada runner yang sama, dalam satu job benchmark, supaya setiap pasangan berkongsi OS, CPU, imej runner dan persekitaran PHP yang sama. Tiada proses selari yang boleh bersaing untuk CPU atau memori.

### Persekitaran dan had

- Runner dipinkan kepada ubuntu-24.04; rekodkan imej runner, kernel, CPU dan seni bina.
- PHP 8.3.37 NTS, 64-bit; GMP dimuatkan untuk kedua-dua mod.
- PHP memory_limit=512M; opcache.enable_cli=0.
- Setiap proses dibungkus dengan timeout luaran 900 saat dan /usr/bin/time -v; rekodkan peak PHP bytes serta OS maximum resident set size.
- OS peak RSS maksimum: 524,288 KiB bagi setiap proses.
- Job benchmark: timeout-minutes=300. Had teori 18 × 900 saat = 270 minit; baki 30 minit untuk persediaan dan pengumpulan bukti.
- Tiada ulangan automatik, tiada pelanjutan timeout, tiada peningkatan memori dan tiada percubaan kedua pada kegagalan.

Jika satu proses keluar bukan sifar, timeout, mengeluarkan stderr, gagal mengesahkan roundtrip, melebihi RSS atau menghasilkan JSON tidak sah, hentikan kempen pada titik itu, simpan bukti separa dengan if: always(), dan tandakan INCONCLUSIVE/FAIL. Jangan teruskan ulangan seterusnya untuk menutup kegagalan.

## 5. Ukuran dan bukti setiap proses

Setiap JSON hasil mesti mengandungi sekurang-kurangnya:

- project_id, benchmark_source_sha, input_sha256, source_commit, calculation_jdn, year, mode, repetition dan susunan pasangan;
- PHP_VERSION, PHP_INT_SIZE, gmp_version(), memory_limit dan pengesahan bahawa flag GMP sebenar sepadan dengan mod;
- month_count, day_count, count_decimal, rank_decimal, SHA-256 count/rank, SHA-256 perkataan unrank, roundtrip=true;
- count_seconds, rank_seconds, unrank_seconds dan total_seconds menggunakan hrtime(true);
- peak_php_bytes serta nilai RSS daripada /usr/bin/time -v;
- status, exit code dan penanda bahawa tiada fallback berlaku.

Perbandingan baseline/calon mesti menyemak nilai perpuluhan count dan rank secara tepat, serta keseluruhan perkataan unrank (bukan hanya panjang atau prefix). SHA-256 output kanonik turut dibandingkan. Ketiga-tiga tahun mesti menggunakan SHA input yang sama bagi kedua-dua mod.

Artefak akhir mesti mengandungi input rujukan asal dan sidecar, semua laporan provenance, 18 JSON hasil (setakat proses yang benar-benar selesai), stdout/stderr/exit/time setiap proses, manifest SHA-256 dan summary perbandingan. Nama setiap fail mesti mengikat year, mode dan repetition. Tiada hasil yang hilang boleh dianggap sifar atau PASS.

## 6. Kriteria lulus benchmark

Benchmark hanya layak sebagai PASS jika semua syarat berikut dipenuhi:

1. Semua gerbang provenance luaran dan Scroll lulus sebelum proses PHP pertama.
2. Kesemua 18 proses selesai dengan exit 0 dalam 900 saat setiap satu, stderr kosong, RSS ≤524,288 KiB dan bukti lengkap.
3. Bagi setiap tahun dan setiap ulangan, baseline dan GMP menghasilkan count_decimal, rank_decimal dan perkataan unrank yang sama tepat; roundtrip mesti sepadan dengan input kanonik.
4. Bagi setiap tahun, median total_seconds GMP sekurang-kurangnya 10% lebih rendah daripada median BigInt: median_GMP ≤ 0.90 × median_BigInt.
5. Tiada median peringkat count/rank/unrank GMP melebihi median BigInt bagi peringkat sama sebanyak lebih 5%.
6. Bagi 5001, median total_seconds GMP ≤810 saat.
7. Peak RSS maksimum calon GMP bagi setiap tahun tidak melebihi peak RSS maksimum baseline bagi tahun sama; kedua-duanya kekal di bawah 512 MiB.

Jika satu tahun gagal, keseluruhan benchmark tidak lulus. Jangan puratakan kegagalan 5001 dengan keputusan 4999/5000. Jika baseline timeout, tiada perbandingan berpasangan yang sah bagi pasangan itu; jangan simpulkan speedup daripada had timeout sahaja.

Kriteria ini mengekalkan ambang sejarah ≥10% setiap tahun dan had 5001 ≤810 saat yang pernah digunakan dalam kontrak prestasi Stage56. Ia lebih ketat daripada sekadar mengukur microbenchmark kernel.

## 7. Bukti sejarah yang tidak boleh digunakan sebagai baseline baharu

| Eksperimen terdahulu | Hasil yang direkodkan | Cara penggunaan |
|---|---|---|
| Scratch real-year | 4999: 9.2426% (ditolak); 5000: 11.1580% (QA sahaja); 5001: timeout 900s | Konteks sejarah sahaja; larian bukan pasangan terkawal |
| Fused paired real-year | Keenam-enam proses default/fused bagi tiga tahun timeout 900s; tiada JSON akhir | Kegagalan terdahulu; jangan ulang |
| GMP row sintetik | 127 set baris, 446,715 sel, 120 vektor kecil, PASS; peak RSS 116,728 KiB | Bukti QA sintetik sahaja; bukan bukti prestasi tahun sebenar |

Tiada masa sejarah di atas akan dicampurkan dengan ukuran baharu. Baseline BigInt dan calon GMP mesti diukur semula pada SHA, runner dan input JSON yang sama dalam kempen baharu.

## 8. Batas kesimpulan

Benchmark ini mengukur laluan ranker bulan pada tiga struktur tahun rujukan kanonik yang dipinkan kepada calculation_jdn=-13334246. Ia tidak mengesahkan bahawa PHP mempunyai YearStructureProvider produksi yang bebas, tidak mengukur keseluruhan DateTuplePatch23 atau pembinaan struktur tahun, dan tidak membuktikan bahawa calculation_jdn ini ialah sauh universal.

Walaupun benchmark lulus, hasilnya hanya QA prestasi calon GMP pada input rujukan tersebut. Stage56 kekal NOT_ACCEPTED sehingga semua gerbang penerimaan penuh, termasuk provenance PHP jika diperlukan, dipenuhi. Tiada perubahan PATCH22/PATCH23, kod pengeluaran, main, merge atau release dibenarkan oleh pelan ini.

## 9. Keputusan pemilik seterusnya

A — luluskan satu kempen benchmark berpasangan seperti kontrak ini: satu job provenance dan satu job benchmark, maksimum 18 proses PHP, 900 saat setiap proses, 512 MiB, fail-fast dan tanpa ulangan automatik. Input ialah rujukan kanonik luaran yang dipinkan, bukan eksport penyedia PHP produksi.

B — jangan jalankan benchmark ini. Tunggu sehingga penyedia PHP produksi dan sauh Year5000 kontekstual disahkan secara bebas, atau hentikan pengoptimuman Stage56.

Pemilik meluluskan pelaksanaan satu kempen mengikut kontrak ini pada 2026-12-12. Implementasi harness/workflow QA sedang disediakan; tiada eksport atau proses benchmark dimulakan sebelum workflow kempen disemak dan dicetuskan pada SHA tepat. Stage56 kekal NOT_ACCEPTED.


## First workflow trigger — bootstrap failure (2026-12-12)

Run 48902830677 failed at the initial PHP-source checkout because a literal backslash preceded the GitHub Actions SHA expression. The canonical checkout and provenance steps were skipped; the benchmark job was skipped; zero of 18 PHP processes ran and no year export was generated. The same escaping defect made the provenance artifact name invalid. A corrected workflow has been prepared with a dedicated one-shot trigger file; it is intentionally not created until a new owner approval. No automatic retry. See docs/STAGE56_GMP_ROW_REAL_YEAR_BENCHMARK_ATTEMPT_20261212.md. Stage56 remains NOT_ACCEPTED.


## Second workflow attempt — provenance blocked before benchmark (2026-12-12)

Run 48903939129 passed both checkouts and Python/Node setup, then failed while creating the source SHA-256 manifest: the unquoted Unicode filename sources/מגילת העיתים.md was split at its space by Bash. The external reference export and all Scroll checks were skipped; benchmark job skipped; 0/18 PHP processes. Provenance artifact 16584674395 (3,193 bytes; SHA-256 a9ae3f627eb958edd73cacf21f2741aab7e192f8ef65b0ab797057c3fb198129) was retained. The workflow now quotes that path. The one owner-approved campaign attempt has ended; a new explicit owner decision is required before a new trigger. No automatic retry. See docs/STAGE56_GMP_ROW_REAL_YEAR_BENCHMARK_ATTEMPT_20261212.md. Stage56 remains NOT_ACCEPTED.

## Preventive provenance hardening before the authorized retry

A code review identified that the external exporter and Python semantic-sample script load the pinned core.py through importlib. Python may otherwise create an untracked __pycache__ entry inside the canonical checkout, while the subsequent gate-witness script requires that checkout to remain clean. The provenance shell step now exports PYTHONDONTWRITEBYTECODE=1 before invoking all three Python tools. This is preventive hardening, not the observed cause of run 48903939129; that run failed earlier at the unquoted Unicode filename. The trigger file remains unchanged until the authorized retry commit.

## Hasil kempen berpasangan (2026-12-12) — PASS, QA sahaja

Run 48907203457 pada trigger SHA c0aabe6f543ead27eb323e95510d3c27e655b349 berjaya: provenance PASS, 18/18 proses PHP, 9/9 pasangan semantik, runner exit0, stderr kosong. Input luaran commit cc2cf0b422757a5e7c33218ce30cffa8f99c6786, calculation_jdn=-13334246, JSON SHA256 46b2f316eb2b08c2dc99fd827d8e0a227061c9b97bbb708842318c08a7bf1880. Tahun 4999: 4126 hari/34 bulan; 5000: 4244/45; 5001: 5567/46. Scroll 27 gate positions PASS; 271 tuple samples dan complete month_weave equality PASS.

Median BigInt→GMP: 4999 70.512912→16.609976s (76.444%); 5000 70.125321→16.547619s (76.403%); 5001 70.359496→16.550745s (76.477%). Semua operasi count/rank/unrank GMP lebih pantas; tiada regresi >5%. 5001 GMP median 16.551s (<810s). Max RSS BigInt 218280KiB→GMP 74108KiB; PHP peak 190MiB→6MiB. Kesemua proses exit0, stderr kosong, tiada fallback, had 512MiB/900s dipatuhi.

Benchmark artifact16588140530, 378811 bait, SHA256 4ac0e17096d43a2fa84a063b34c7e9bb160cc9b132707a009f4d97d564c9d973; semua 162 entri manifest lulus. Laporan penuh: docs/STAGE56_GMP_ROW_REAL_YEAR_BENCHMARK_RESULT_20261212.md.

Had kesimpulan: input berasal daripada rujukan kanonik luaran, bukan penyedia PHP produksi. PHP_PRODUCTION_PROVIDER kekal NOT_AUTHENTICATED; Stage56 NOT_ACCEPTED, BigInt kekal default, GMP opt-in QA sahaja. NEXT: A — benarkan provenance PHP production YearStructureProvider/sauh kontekstual; atau B — hentikan dan kekalkan calon QA sahaja. Tiada promosi automatik.
