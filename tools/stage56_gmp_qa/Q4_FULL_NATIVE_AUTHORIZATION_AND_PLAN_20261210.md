# Pelan pelaksanaan Native penuh Q4 — kelulusan pemilik 2026-12-10

PROJECT_ID: PC-BRANCH-PHP-MALAY

Status sebelum pelaksanaan: Q4_PREPARED_NOT_DISPATCHED; Stage56 NOT_ACCEPTED.
Keputusan pemilik: A — sediakan topologi integrasi Q4 dan jalankan tepat satu proses Native positif penuh pada calon terkunci.

## Skop dan sempadan

- Cabang QA: \`PHP+Bahasa-Melayu-source-shape-qa\`.
- Sumber pengeluaran yang dipinkan: \`fcaf1674d2c4125b6794fd37312f68d11aa2a8dd\`.
- Sumber kanonik bebas: \`Sargon17-Green/pastafari-calendar@cc2cf0b422757a5e7c33218ce30cffa8f99c6786\`.
- Tiada perubahan kepada sumber pengeluaran, cabang pengeluaran, main, merge, release atau promosi.
- Q1, Q2 dan Q3 terdahulu digunakan sebagai bukti terdahulu yang disahkan; tiada ulangan pasangan atau pengulangan kempen tersebut.
- Q4 Native positif dilaksanakan sekali sahaja. Jika gagal, bukti dipelihara dan tiada percubaan semula tanpa keputusan pemilik yang baharu.

## Topologi bersepadu

1. **Preflight** mengesahkan run/artifak persediaan Q4, manifest ZIP, Q1/Q2/Q3, artifak perbandingan luaran, semua kerja asal yang diwajibkan dan SHA sumber pengeluaran.
2. Preflight menghasilkan dua artifak berasingan:
   - input calon sahaja: \`q2-input.json\`;
   - bahan oracle beku: \`expected.json\`, \`q2-structure.json\` dan ringkasan preflight.
3. **Native Q4** menerima input calon sahaja. Ia tidak memuat turun atau menerima fail jangkaan/oracle. Satu proses PHP mengira tiga tahun 4999–5001, sembilan sasaran dan struktur penuh termasuk 19 jahitan dalaman.
4. **Perbandingan bebas** menerima output Native dan oracle beku. Ia menjalankan pembanding lima medan bagi 9 sasaran (45 komponen), audit Python bebas bagi 19 jahitan (38 rekod, 190 komponen), serta gate SOURCE_BOUND_COORDINATE_PARITY.
5. **Adjudikasi akhir** memerlukan kejayaan setiap kerja, identiti SHA tepat, resit sumber/masa/memori, pembersihan, dan manifest lengkap. Status lulus Q4 tidak menaik taraf Stage56 secara automatik.

## Gate dan had

- Runtime: PHP 8.3.37, 64-bit, tanpa GMP.
- Ruang alamat: 536870912 bait; PHP memory_limit: 512M.
- Had proses Native: CPU maksimum 900 saat dan masa dinding maksimum 900 saat; watchdog dalaman 898 saat dengan eskalasi penamatan.
- Jejak mmap/mremap/brk dan semakan ENOMEM wajib; stderr kosong; pembersihan worktree dan pembalikan overlay tepat.
- Gate koordinat baharu mesti membuktikan 9 pasangan sumber, terjemahan/invers tepat, lima pembilang, enam mangkuk, susunan drop-46, tujuh respons kanonik dan tiga kawalan negatif.
- Ketidakpadanan koordinat mentah sejarah kekal \`raw_parity=false\` dan \`HISTORICAL_COORDINATE_MISMATCH\`. Ia tidak dipadam, tidak disamarkan dan tidak ditandakan PASS. Hanya gate source-bound baharu menggantikan syarat kesamaan mentah yang tidak serasi, mengikut Pindaan A yang telah diluluskan.
- Semua gate asal yang lain kekal wajib. Tiada \`continue-on-error\`, skip atau pelarasan retrospektif.

## Calon dan bukti yang dipinkan

- Q4 preparation run: \`48266702402\`; artifak \`16264314560\`; SHA256 \`08ca5e1730c1c0120f7624a0742bfc720a00f9c2f0d91884dea5885b6e7568a9\`.
- Input Q2: SHA256 \`ea0482d2c9777766f06e4fbf6c28d4de145cb1fa0e2ae9b822e2601fd314cb6e\`.
- Jangkaan beku: SHA256 \`6439606714aa67975b1c923dda1f3fd75739dfbc4ba6a4151924a201a198dc47\`.
- Struktur jangkaan: SHA256 \`285a33347003387843b93aaa52f436275cd627120566020abcb25ded8a377da7\`.
- PHP calon: blob \`db1b4d56a01c741ea27e03fca04e833d7d41800a\`.
- Overlay BigInt: \`049bdf73242b24a51357da1ab832df6c92c69d83\`; overlay interleaving: \`a522a7b18a48a711da4b1803aa75da86802255c0\`.
- Asal yang mesti dipulihkan tepat: BigInt \`3ec9a816ed2c704998018abab36efa5a8e98d20c\`; interleaving \`05a348188f1752c8f10699ea7b76ecd24ad44238\`.

## Keputusan selepas run

- Q4_FULL_NATIVE_PASS_NOT_STAGE56_ACCEPTANCE hanya boleh dicatat jika semua gate di atas lulus pada SHA yang sama.
- \`stage56_accepted=false\` kekal dalam laporan ini; tiada penerimaan produksi, merge, main, release atau promosi yang dibenarkan oleh keputusan ini.
- Jika mana-mana gate gagal, simpan semua log/artifak, tandakan Q4 tidak diterima dan hentikan. Jangan jalankan semula Native tanpa kelulusan baharu.

## Laluan pengaktifan CI

Jobs Q4 disepadukan ke dalam `.github/workflows/canonical-names-lock.yml` yang memang sedia aktif pada push cabang QA. Fail workflow baharu yang hanya wujud pada cabang QA tidak mencetuskan aliran kerja dalam repositori ini; oleh itu fail sementara tersebut tidak digunakan. Job Q4 hanya berjalan pada push dengan penanda `[q4-full-native-only]`, selepas job `verify` berjaya. Penanda yang sama mengecualikan job GMP pilihan supaya tiada kempen GMP tambahan dilancarkan. Job pengesahan nama kanonik kekal aktif. Tiada perubahan dibuat pada cabang utama.

## Rekod preflight pertama

Run `48503934321` tamat gagal pada pemeriksaan liputan manifest dalaman Q4: manifest `q4-output` sengaja tidak menyenaraikan manifest bersarang kerana setiap manifest tersebut disahkan secara berasingan oleh preflight Q1/Q2/Q3. Pemeriksa baharu telah diperbetulkan untuk mengecualikan hanya manifest bersarang daripada liputan manifest dalaman, sambil mengekalkan pengesahan SHA256 manifest luar dan semua manifest bersarang. Adjudikasi run pertama merekodkan `q4_native_invocations=0`; job Native dan perbandingan bebas dilangkau. Oleh itu, proses Native yang diluluskan belum digunakan. Kegagalan ini ialah kecacatan pengesah preflight baharu, bukan kegagalan calon atau gate pengeluaran.

## Keputusan Native dan perbandingan bebas — 2026-12-10

Run asal `48504295436`, cubaan 1, pada QA HEAD `a35e6b5bf72759232e00df6323d36bd6d3e87839`:

- Preflight job `149006181234`: SUCCESS.
- Satu-satunya proses Native positif, job `149006308461`: SUCCESS; runner_exit=0, process_exit=0, cleanup=true, overlay_reverse_exact=true.
- Runtime PHP 8.3.37, 64-bit, GMP tidak dimuatkan. RLIMIT_AS=536870912 bait; CPU=160.56 saat; masa dinding=160.99 saat; RSS puncak=322752 KiB; ENOMEM=0; PHP peak=349175808 bait.
- Output calon: SHA256 `71a339f462d42cb7fc35f8c084ba3c492e9cc9759cd60a9e59e4757342791077`; input SHA256 `ea0482d2c9777766f06e4fbf6c28d4de145cb1fa0e2ae9b822e2601fd314cb6e`; 9 rekod, 19 jahitan dalaman. Status output kekal `Q2_CANDIDATE_ONLY_NOT_ACCEPTANCE`.
- Artifak Native 16383520348, SHA256 ZIP `4cf3165d76016ef4b7ca6c4b16571838942cd174f37f7379a69e96dddf38d4ca`.
- Perbandingan bebas, job `149008070654`: SUCCESS. Sembilan sasaran/45 komponen; audit jahitan 19/19, 38 rekod/190 komponen; gate koordinat source-bound 9/9 lulus, masa dinding 23.676 saat dan CPU anak 23.636 saat. Artifak 16382611767, SHA256 ZIP `4f35e0fd273d08c1004adad02f8c3331e0d0d4b02ca5b95ef7723a8fb0d1699d`.
- Ketidakpadanan koordinat mentah sejarah kekal `raw_parity=false`; ia tidak diubah. Gate source-bound baharu lulus. Stage56 masih belum diterima.

Adjudikator pertama (job `149008649878`) menolak laporan semata-mata kerana wrapper menulis ke stderr mesej Git yang dijangka: `Preparing worktree (detached HEAD fcaf167)`. Stderr proses PHP Native sendiri kosong; exit code proses ialah 0. Pemeriksa akhir diperbetulkan untuk menerima hanya baris kemajuan Git yang tepat itu, sambil menolak sebarang stderr lain. Adjudikasi semula menggunakan empat artifak run asal sahaja; tiada Native kedua dijalankan.

## Adjudikasi akhir disahkan — 2026-12-10

Run adjudikasi semula `48505993924`, cubaan 1, job `q4_full_re_adjudication`: SUCCESS. Job ini hanya memuat turun dan mengesahkan empat artifak run asal `48504295436`; semua job Q4 Native baharu, perbandingan baharu dan GMP dilangkau. Tiada proses Native tambahan.

Laporan akhir `Q4_FULL_NATIVE_PASS_NOT_STAGE56_ACCEPTANCE` mempunyai `failures=[]`, `q4_native_invocations=1`, `q4_native_positive_processes=1`, `source_bound_coordinate_parity=true`, `raw_parity=false`, `stage56_accepted=false`, `production_mutated=false`, `main_modified=false`, `merged=false` dan `released=false`. Wrapper stderr diklasifikasikan tepat sebagai `EXPECTED_GIT_WORKTREE_PROGRESS`; stderr PHP Native kekal kosong.

Artifak laporan akhir 16384260688, SHA256 ZIP `408894c1b613521d6e54a0a984dd150d5e9144bb2063e95be1c3167b876cc9d6`. Artifak Native 16383520348 dan perbandingan bebas 16382611767 telah disahkan secara berasingan terhadap digest API dan kandungan dalaman.

Run integrasi YAML sementara `48505594432` tidak menghasilkan sebarang job akibat kesilapan susunan blok workflow; tiada Native atau kerja lain bermula dalam run itu. Fail workflow kanonik dipulihkan daripada versi asas yang sah, kemudian job adjudikasi semula berjalan dengan berjaya. Sumber pengeluaran kekal pada SHA `fcaf1674d2c4125b6794fd37312f68d11aa2a8dd`; Stage56 kekal NOT_ACCEPTED.
