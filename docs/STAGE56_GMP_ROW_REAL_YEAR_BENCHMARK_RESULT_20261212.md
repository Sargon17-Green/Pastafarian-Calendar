# Hasil benchmark berpasangan GMP row pada tahun kanonik 4999/5000/5001

PROJECT_ID: PC-BRANCH-PHP-MALAY  
Cawangan QA: qa/php-malay-stage56-production-candidate-20261210  
Trigger SHA / benchmark source: c0aabe6f543ead27eb323e95510d3c27e655b349  
GitHub Actions run: 48907203457  
Keputusan: **PASS — QA prestasi calon terpencil sahaja; Stage56 NOT_ACCEPTED**

## 1. Ringkasan

Kempen tunggal selesai dengan provenance dan benchmark berjaya. Semua 18 proses PHP (9 pasangan BigInt/GMP) keluar dengan kod 0, stderr kosong, tiada fallback, dan semua pasangan menghasilkan count, rank serta unrank yang sama tepat. Semua kriteria prestasi yang dipersetujui lulus.

Input tahun datang daripada rujukan kanonik luaran yang dipinkan, bukan eksport penyedia PHP produksi. Oleh itu keputusan ini membuktikan prestasi ranker GMP pada tiga struktur tahun kanonik yang disahkan silang; ia tidak mengesahkan PHP production YearStructureProvider dan tidak menerima Stage56.

## 2. Provenance dan identiti input

- Repositori rujukan: Sargon17-Green/pastafari-calendar.
- Commit sumber: cc2cf0b422757a5e7c33218ce30cffa8f99c6786.
- calculation_jdn: -13334246.
- Status sumber: EXTERNAL_REFERENCE_NOT_PHP_PROVIDER.
- SHA-256 JSON input: 46b2f316eb2b08c2dc99fd827d8e0a227061c9b97bbb708842318c08a7bf1880.
- Python samples SHA-256: 10cb2b082e035c7eb28915b7edddec5f4a7fbe2f332efefa875893ebc1aa9635.
- Scroll gate witness: 27/27 kedudukan disahkan.
- Differential bebas: 271 tuple Python/JavaScript/Scroll; month_lengths dan keseluruhan month_weaving sama tepat untuk ketiga-tiga tahun.
- Semua langkah provenance exit 0, stderr kosong, checkout kanonik bersih sebelum dan selepas.

| Tahun | Hari | Bulan |
|---|---:|---:|
| 4999 | 4,126 | 34 |
| 5000 | 4,244 | 45 |
| 5001 | 5,567 | 46 |

Provenance artifact ID 16586683293, 29,110 bait; ZIP SHA-256 30c340843d329ad86b066a76c3cd783ac2def5b698135ac252f7940f3689452e.

## 3. Persekitaran dan pelaksanaan

- Runner: ubuntu-24.04.
- PHP: 8.3.37 NTS, 64-bit.
- GMP: dimuatkan dan disahkan dalam kedua-dua mod.
- memory_limit: 512M; opcache.enable_cli=0.
- Had setiap proses: 900 saat; RSS maksimum: 524,288 KiB.
- 3 ulangan bagi setiap tahun, 2 mod setiap ulangan; 18 proses bersiri.
- Tempoh benchmark job: 13 minit 03 saat (00:39:55Z–00:52:58Z).
- 18/18 proses exit 0; 18/18 stderr kosong; runner exit 0; runner stderr kosong.
- Semua 9 pasangan membandingkan count_decimal, rank_decimal dan SHA-256 perkataan unrank; semua semantic_equal=true.
- Reflection mengesahkan flag GMP tepat mengikut mod; fallback_used=false bagi kesemua proses.

Blob kod PHP yang dipinkan:

| Fail | Git blob SHA-1 |
|---|---|
| src/BigInt.php | 049bdf73242b24a51357da1ab832df6c92c69d83 |
| src/Patches/MonthWeavingInterleaving56.php | d544a15e58f88d882f8bbb7017d6f00b3b329bc8 |
| src/Patches/MonthWeavingAdjoint56.php | 3ef5161edc28e298b111c352548bac865f339694 |
| src/Patches/MonthWeavingRanker56.php | 3f7aecb69220ca15ab107d260c1bbc20e7707398 |

## 4. Keputusan masa

Median masa bagi setiap tahun, dalam saat:

| Tahun | Operasi | BigInt | GMP |
|---|---|---:|---:|
| 4999 | Count | 11.213164 | 0.112797 |
| 4999 | Rank | 21.362084 | 5.557589 |
| 4999 | Unrank | 37.828558 | 10.930152 |
| 4999 | Jumlah | 70.512912 | 16.609976 |
| 5000 | Count | 11.143938 | 0.112348 |
| 5000 | Rank | 21.234297 | 5.529260 |
| 5000 | Unrank | 37.716129 | 10.906170 |
| 5000 | Jumlah | 70.125321 | 16.547619 |
| 5001 | Count | 11.118207 | 0.113075 |
| 5001 | Rank | 21.297787 | 5.514642 |
| 5001 | Unrank | 37.855355 | 10.901464 |
| 5001 | Jumlah | 70.359496 | 16.550745 |

Kelajuan keseluruhan GMP berbanding BigInt:

| Tahun | Pengurangan masa | Faktor kelajuan |
|---|---:|---:|
| 4999 | 76.444% | 4.24× |
| 5000 | 76.403% | 4.24× |
| 5001 | 76.477% | 4.24× |

Semua median peringkat GMP juga lebih pantas daripada BigInt; tiada regresi operasi melebihi 5%. Tahun 5001 median GMP 16.551 saat, jauh di bawah had 810 saat.

## 5. Penggunaan memori

| Tahun | BigInt max RSS KiB | GMP max RSS KiB | BigInt peak PHP | GMP peak PHP |
|---|---:|---:|---:|---:|
| 4999 | 218,100 | 74,108 | 190 MiB | 6 MiB |
| 5000 | 218,244 | 73,952 | 190 MiB | 6 MiB |
| 5001 | 218,280 | 74,080 | 190 MiB | 6 MiB |

Pada nilai maksimum merentas tahun, RSS turun daripada 218,280 KiB kepada 74,108 KiB (sekitar 66.0% lebih rendah). Peak PHP turun daripada 190 MiB kepada 6 MiB (sekitar 96.8% lebih rendah). Semua nilai jauh di bawah 512 MiB.

## 6. Integriti artifak

- Benchmark artifact ID: 16588140530.
- Saiz ZIP: 378,811 bait.
- SHA-256 ZIP: 4ac0e17096d43a2fa84a063b34c7e9bb160cc9b132707a009f4d97d564c9d973.
- GitHub artifact digest sepadan dengan SHA-256 ZIP.
- SHA256SUMS dalaman: semua 162 entri lulus pengesahan.
- 18 result JSON, 18 stdout JSONL, 18 stderr, 18 exit code dan 18 fail time direkodkan.
- Campaign summary: PASS; 18 proses; 9 pasangan; failures=[]; stage56_accepted=false.

Pautan bukti:

- Run: https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48907203457
- Benchmark artifact: https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48907203457/artifacts/16588140530
- Provenance artifact: https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48907203457/artifacts/16586683293
- Trigger commit: https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/c0aabe6f543ead27eb323e95510d3c27e655b349

## 7. Kesimpulan dan batas

Calon GMP row lulus semua kriteria prestasi yang ditetapkan untuk ranker bulan pada struktur tahun kanonik 4999, 5000 dan 5001. Peningkatan median 76.4% bagi setiap tahun, dengan pengurangan RSS dan PHP peak memory yang besar serta kesamaan semantik tepat dalam semua pasangan.

Namun, input ialah rujukan kanonik luaran pada calculation_jdn=-13334246. PHP_PRODUCTION_PROVIDER masih NOT_AUTHENTICATED; tiada eksport yang dijana oleh penyedia PHP produksi. Oleh itu keputusan ini tidak membuktikan kesetaraan keseluruhan pipeline DateTuplePatch23/YearStructureProvider PHP, tidak mengesahkan sauh Year5000 produksi, dan tidak membenarkan integrasi produksi.

Status kekal **Stage56 NOT_ACCEPTED**. Laluan BigInt kekal laluan lalai; GMP kekal opt-in QA. Tiada kod produksi, PATCH22/PATCH23, main, merge atau release diubah.

## 8. Keputusan pemilik seterusnya

A — benarkan kerja provenance PHP yang berasingan: mengenal pasti atau mengesahkan YearStructureProvider PHP sebenar dan sauh Year5000 yang terikat pada calculation day, kemudian menyediakan kontrak eksport PHP source-bound. Tiada integrasi atau benchmark baharu tanpa kelulusan berasingan.

B — hentikan di sini; kekalkan GMP sebagai calon QA yang telah lulus benchmark luaran, tetapi jangan promosikan atau ubah laluan produksi.

Stage56 kekal NOT_ACCEPTED sehingga bukti penyedia PHP produksi yang bebas dan pintu penerimaan penuh dipenuhi.
