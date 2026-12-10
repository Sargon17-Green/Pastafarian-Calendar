# Pelaksanaan API opt-in Stage56 dan kelayakan exact-SHA

PROJECT_ID: PC-BRANCH-PHP-MALAY  
Tarikh: 2026-12-11  
Cabang kerja: qa/php-malay-stage56-production-candidate-20261210  
HEAD asas yang disahkan: 66b9823d93c98e0c954d7c380f4e7a6a88356bb7  
Komit sumber calon: 39ec54f982ebddd589de90eb82cc6ab54f02e7a3  
Asas pengeluaran: fcaf1674d2c4125b6794fd37312f68d11aa2a8dd (tidak diubah)

## Keputusan Q3 tanpa ulangan

Run 48522369861 telah diperiksa semula dengan senarai kerja penuh. Kerja Q3 yang tidak muncul dalam halaman pertama pembalut ialah 149068269326; kesimpulannya SUCCESS. Ia berjalan pada cabang PHP+Bahasa-Melayu-source-shape-qa, HEAD 124e5391bd02da650c73a4678b00def4deb129cb, bukan pada cabang calon terpencil.

Artifak Q3 16393126606:
- Saiz: 179,739 bait.
- SHA-256: 5e93a05f00833a951715d82fc5a17dafec4bc6daea626318fe61780faceea77b.
- CRC: 26/26; manifes dalaman: 25/25 (disahkan semula daripada kandungan ZIP).
- PHP 8.3.37, tanpa GMP; lima vektor, 34 tenunan sah, 10 semakan sempadan dan 10 penolakan negatif.
- Exit 0, stderr kosong, pembersihan dan reverse overlay tepat.
- Status laporan: Q3_NEGATIVE_RECOVERY_PASS_NOT_STAGE56_ACCEPTANCE; q3_accepted=false.

Oleh itu Q3 terhad diterima sebagai larian negatif/pemulihan yang berjaya sahaja. Ia bukan penerimaan Stage56. Q4 Native terdahulu tidak diulang. Tiada kerja GMP atau Native Stage56 dijalankan dalam semakan ini.

## API opt-in yang ditambah

Dua fail sumber baharu ditambah tanpa mengubah BootstrapKernel, DateTuplePatch23, YearStructureProvider56, atau dua blob teras yang telah dikunci:

- src/Patches/Stage56OptInDateTupleApi56.php
- src/Patches/Stage56YearStructureValidator56.php

Instance API diikat kepada calculationJdn, sourceCommit, anchor calon, saksi anchor, peta year dicadangkan/kanonik/terpercaya, peta gate dan maxSteps. sourceCommit mesti sama tepat dengan CanonicalJdnBoundary56::SOURCE_COMMIT; tiada fallback koordinat atau saksi tersirat.

Skop instance dihadkan kepada year 4999–5001, gate -12..14, maksimum sembilan sasaran setiap kelompok dan maxSteps 1–2048.

Semua input rekod dan gate disalin secara rekursif sebagai nilai skalar. Instance tidak menyimpan callback pemanggil. Callback dalaman diwujudkan semasa permintaan sahaja. Cache struktur hanya wujud dalam satu panggilan kelompok dan kuncinya merangkumi hash penuh konteks (c, sourceCommit, anchor, semua peta year, saksi dan gate) bersama lima medan year. Kegagalan tidak disimpan; tiada cache merentas permintaan.

Pelaksanaan menggunakan BootstrapKernel::targetYearSequentialPatch22, YearStructureProvider56::buildVerified dan DateTuplePatch23::calendarDate. Terjemahan -1721425 dibuat hanya di sempadan pilihan bowl; year, gate, target dan tuple kekal dalam koordinat sumber. Pengesah baharu memeriksa:

- 6–17 cutlet; partition positif dengan jumlah tepat closeGateIndex-openGateIndex;
- nama cutlet unik/sah dan padanan canonicalIndex, indeks gate, firstDay serta lastDay;
- 3–47 month; panjang setiap month 4–123 dan jumlah tepat closeGateDay-openGateDay;
- weaving dengan panjang tepat, ID 1..m, tally tepat, tertib kemunculan pertama meningkat ketat dan tertib kemunculan terakhir meningkat ketat;
- semua gate hadir, integer, jarak 42–963 dan endpoint tepat.

Pulangan kekal tuple lima komponen. Input atau struktur yang tidak konsisten ditolak dengan pengecualian; tiada tuple separa.

## Fixture dan ujian executable A01–A10

Ditambah:
- tests/fixtures/stage56_opt_in_api_20261211.json
- tests/stage56_opt_in_api_regression.php

Fixture diekstrak daripada q2-input.json dalam artifak Q3, bukan daripada output calon. Ia mengekalkan status=Q2_INPUT_ONLY_NOT_ACCEPTANCE, source commit cc2cf0b422757a5e7c33218ce30cffa8f99c6786, reference_zip_sha256=27f6de6de2ff525e32d5d5f7bc55ce41ebeae9d488212f5c07a6a74ee800b500, reference_sha256=46b2f316eb2b08c2dc99fd827d8e0a227061c9b97bbb708842318c08a7bf1880 dan hash gate f2d5c4275dcc4294bd892b8699f8a41b07852940906c13c8f8e43229fefa46c1. Ia mengandungi 27 gate, tiga rekod year dan sembilan sasaran.

Matriks executable:

| ID | Pemeriksaan |
|---|---|
| A01 | 9 tuple / 45 komponen dibandingkan tepat dengan NormativeOracle bebas selepas penukaran koordinat sumber kepada koordinat PHP. |
| A02 | Source commit, c, anchor dan saksi year yang salah ditolak. |
| A03 | Gate hilang/salah jenis, jarak 41 atau 964 dan endpoint bercanggah ditolak. |
| A04 | Vektor weaving yang salah tertib first dan salah tertib last ditolak secara berasingan walaupun tally 4/4/4. |
| A05 | Partisi cutlet, nama, indeks gate dan hari sempadan yang bercanggah ditolak. |
| A06 | Kegagalan baca gate disuntik sekali; percubaan kedua dan ketiga pada provider sama mesti berjaya dan stabil. |
| A07 | Mutasi input asal selepas pembinaan instance tidak mengubah snapshot; tiada callback atau cache kekal pada instance. |
| A08 | Sempadan open+1/close dan seam 4999/5000/5001 diklasifikasikan pada year yang betul; hari open ialah close year terdahulu. |
| A09 | PHP_INT_MIN pada sempadan translasi dan maxSteps di luar 1..2048 ditolak. |
| A10 | Regresi sparse terdahulu 12 kes disertakan; semua gate Stage56 asal kekal sebagai kelayakan exact-SHA berasingan. |

Ujian A10 memanggil tests/bigint_karatsuba_sparse_regression.php yang sedia ada. Ujian Stage56 asal tidak dijalankan oleh fail ini dan tidak dianggap lulus.

## Semakan statik yang dilakukan

- php -l lulus untuk kedua-dua fail sumber baharu dan fail ujian baharu.
- JSON fixture berjaya dihuraikan.
- PHP tempatan ialah 8.4.24; ia bukan runtime sasaran PHP 8.3.37.
- Fail ujian executable tidak dijalankan. Tiada Native, CI, GMP, atau ulangan pasangan dijalankan. Lint sahaja bukan PASS ujian.

## Inventori enam workflow dan pencetus

| Workflow | Pencetus push | Penapis laluan | Manual |
|---|---|---|---|
| canonical-names-lock.yml | Semua push dan PR | Tiada | Tiada |
| php-malay-stage36-discovery18.yml | PHP+Bahasa-Melayu | Tiada | workflow_dispatch |
| php-malay-stage56-slices.yml | PHP+Bahasa-Melayu | YearStructureSlices56.php, stage56_production_slices.php, fail workflow | workflow_dispatch |
| php-malay-stage56-unbounded-choice.yml | PHP+Bahasa-Melayu | UnboundedUniformChoice56.php, stage56_unbounded_choice.php, fail workflow | workflow_dispatch |
| php-malay-stage56-weaving-b1.yml | PHP+Bahasa-Melayu | MonthWeavingFrontier56.php, ujian frontier, dokumen B1, skrip Python dan fail workflow | workflow_dispatch |
| stage56-php-malay-cutlet-oracle.yml | PHP+Bahasa-Melayu | Tiada | Tiada |

canonical-names-lock.yml mempunyai kerja verify tanpa sekatan cabang, jadi ia berjalan pada push/PR biasa. Kerja audit penuh dikunci kepada push pada PHP+Bahasa-Melayu. Tiga workflow Stage56 yang mempunyai workflow_dispatch boleh dilancarkan pada ref calon secara manual walaupun penapis push mereka hanya menyebut cabang pengeluaran; tiada dispatch dibuat.

Dua kerja GMP automatik dalam canonical-names-lock.yml:

1. stage56-isolated-gmp-qa: hanya push ke PHP+Bahasa-Melayu, tanpa penapis laluan; PHP 8.3 + GMP, rank 240s dan row 3500s; had kerja 65 minit.
2. stage56-isolated-gmp-medium-qa: hanya push ke PHP+Bahasa-Melayu, tanpa penapis laluan; PHP 8.3 + GMP, medium rank 900s; had kerja 20 minit.

Kedua-duanya tidak dicetuskan. Komit calon menggunakan [skip ci]; tiada PR atau workflow_dispatch dibuat.

## Expected-RED dan tafsiran hasil

- Gate workflow EXPECTED_RED yang dikenal pasti ialah Stage36 Discovery18. Hasil yang diwajibkan ialah penanda tepat STAGE36_DISCOVERY18_NATIVE_EXPECTED_RED_COMPLETE; ini bukan PASS Stage56 dan bukan kegagalan workflow jika penanda itu wujud.
- Q3 mengandungi 10 penolakan negatif yang dijangka. Larian Q3 berjaya kerana semua penolakan/pemulihan memenuhi oracle; laporan tetap menyatakan bukan penerimaan Stage56.
- A02–A05 dan A09 mengandungi pengecualian yang dijangka dalam ujian unit. Ia bukan job EXPECTED_RED berasingan.
- Q4 Native terdahulu kekal Q4_FULL_NATIVE_PASS_NOT_STAGE56_ACCEPTANCE; tiada pengelasan semula.

## Pelan kelayakan exact-SHA (belum dibenarkan untuk dilaksanakan)

1. Bekukan SHA HEAD cabang calon selepas komit ini; sahkan ref cabang, parent, tree, blob setiap fail, fixture dan manifes pada SHA yang sama.
2. Kekalkan sumber pengeluaran fcaf1674d2c4125b6794fd37312f68d11aa2a8dd dan main tanpa perubahan. Jangan buka PR, merge, tag atau release.
3. Selepas kelulusan pemilik yang berasingan, jalankan hanya suite API pada SHA beku dengan PHP 8.3.37 64-bit tanpa GMP, memory_limit=512M, had dinding luaran 900s; simpan exit, stderr, CPU, wall, RSS, ENOMEM, SHA input/output dan manifes. Jangan gunakan PHP 8.4.24 tempatan sebagai pengganti runtime sasaran.
4. Audit 9 tuple/45 komponen, semua negatif A02–A09, snapshot/cache, serta 12 kes sparse secara bebas. Jalankan gate Stage56 asal satu demi satu hanya selepas kelulusan khusus; setiap keputusan mesti dipadankan kepada SHA, job, log dan artifak tepat.
5. GMP kekal langkah berasingan yang memerlukan kelulusan khusus. Tiada workflow automatik GMP, Native, CI atau Q4 penuh dijalankan dalam kerja ini.

Status akhir rekod ini: API opt-in dan ujian executable disediakan; lint statik lulus; ujian executable NOT_RUN; Q3 terhad PASS bukan penerimaan; Stage56 NOT_ACCEPTED.
