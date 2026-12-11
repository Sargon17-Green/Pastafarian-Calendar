# Stage56 — calon QA terasing untuk aritmetik baris GMP

PROJECT_ID: PC-BRANCH-PHP-MALAY  
Cabang kerja: qa/php-malay-stage56-production-candidate-20261210  
Asas calon: 15b268c9055bcd02b0e5eae3347858edb594c4fc  
Status: **DISEDIAKAN SAHAJA — NOT_RUN; Stage56 NOT_ACCEPTED**

## Keputusan teknikal

Calon seterusnya menggunakan GMP hanya untuk membina baris suffix-DP dalam MonthWeavingInterleaving56. Semua nilai bagi satu baris kekal sebagai objek GMP sepanjang pengiraan; hanya sel yang diminta oleh ranker ditukar kembali kepada BigInt perpuluhan. Ia tidak menggunakan GMP untuk algoritma rank/unrank, tidak mengubah recurrence, urutan leksikografi, cache policy, bilangan baris aktif, atau kontrak pemanggil.

Laluan ini hanya boleh diaktifkan melalui flag eksplisit gmpRowExperiment=true. Nilai lalai kekal false. Jika extension GMP tiada, laluan calon menolak dengan ralat khusus; ia tidak jatuh balik secara senyap kepada laluan BigInt. Scratch dan fused kekal saling eksklusif dan tidak boleh digabungkan dengan calon GMP. Tiada perubahan BootstrapKernel, PATCH22/PATCH23, main, merge atau release.

## Audit eksperimen terdahulu — tiada ulangan

### Scratch rows

Eksperimen real-year yang telah ditolak kekal sebagai bukti:

| Tahun | Pengurangan masa terukur | Hasil |
|---|---:|---|
| 4999 | 9.2426% | Ditolak; kurang daripada ambang 10% |
| 5000 | 11.1580% | Lulus QA sahaja |
| 5001 | Timeout 900s | Ditolak; tiada hasil lengkap |

5001 mencapai 900s ketika binaan roundtrip kedua belum selesai. Tiada pelonggaran had, tiada ulangan scratch, dan tiada promosi.

### Fused diagonal multiply-accumulate

Eksperimen paired default/fused berakhir dengan keenam-enam proses 4999/5000/5001 mencapai timeout 900s. Tiada JSON tahun akhir, maka tiada perbandingan semantik lengkap atau tuntutan speedup real-year. Microbenchmark kernel sahaja tidak menggantikan bukti hujung-ke-hujung. Tiada ulangan fused.

### Rasional pemilihan GMP

Profil DP terdahulu menunjukkan pembinaan semula baris menguasai sebahagian besar masa unrank, sedangkan perubahan stride dan penyimpanan scratch tidak melepasi semua syarat. Kernel GMP terasing ialah perubahan aritmetik yang berbeza: ia mengekalkan setiap nilai dalam satu representasi integer natif sepanjang satu binaan baris, mengelakkan penukaran perpuluhan bagi setiap operand. Ia tidak menambah dependency kepada laluan produksi; GMP hanya diperlukan untuk kelayakan QA calon ini.

## Kontrak pengesahan

1. **Kesamaan setiap sel DP:** semua baris bagi 120 vektor kecil dibandingkan sel demi sel dengan laluan BigInt; setiap baris turut dibandingkan dengan oracle Python bebas menggunakan math.comb dan SHA-256 terhadap jujukan perpuluhan kanonik semua sel.
2. **Oracle bebas:** enumerator DFS sedia ada bersama ranker kanonik mengesahkan 120 vektor dan 3,940 perkataan. Laluan GMP ranker diuji berasingan pada 1,301 perkataan bagi vektor [4,4,4], serta roundtrip rank/unrank untuk 34, 45 dan 46 bulan.
3. **Rank/unrank:** 34, 45 dan 46 bulan menggunakan kawalan sintetik empat hari sebulan; rank pertama, pertengahan dan terakhir diuji melalui roundtrip dan dibandingkan dengan baseline. Ini kawalan bilangan bulan, bukan data tahun sebenar.
4. **Saiz DP besar:** tiga vektor sintetik mempunyai jumlah 4,126, 4,244 dan 5,567 hari; oracle Python mengira setiap sel setiap baris. Vektor maksimum 5,778 hari juga diperiksa sepenuhnya pada semua baris.
5. **Sempadan 5,778:** konstruktor menerima tepat 5,778 hari, menolak 5,779; rank sifar dan rank melebihi jumlah ditolak. Ujian ini tidak mendakwa full valid-word rank/unrank pada 5,778 hari.
6. **Sumber:** PHP 8.3.37 64-bit dengan GMP hanya dalam runner QA; memory_limit=512M; OS peak RSS mesti tidak melebihi 524,288 KiB; setiap proses PHP dihadkan kepada 900 saat; maksimum lapan baris DP kekal. Tiada peningkatan budget.
7. **Kegagalan:** extension tiada, mismatch satu sel, stderr, exit bukan sifar, timeout, RSS melebihi had atau cache row melebihi lebar yang dibenarkan bermakna calon gagal/NOT_RUN; tiada fallback atau pengurangan ujian.

## Had skop dan perkara yang belum dibuktikan

- Ujian bulan dan vektor hari besar adalah sintetik. Ia bukan profil tahun sebenar 4999/5000/5001 dan tidak menggantikan provider produksi yang masih tiada.
- Ujian maksimum 5,778 mengesahkan semua sel DP serta penolakan rank di luar julat, bukan full valid-word rank/unrank pada 5,778.
- Larian pertama pada SHA d8e0ac568549520fdda0e3f49f26a4f763b0bfb1 gagal pada langkah oracle (run 48864950666); lint PHP lulus, tetapi stdout/stderr oracle tidak direkodkan dalam log dan artifak gagal dimuat naik. Pepijat formula oracle dan konfigurasi nama artifak telah dikenal pasti serta dibetulkan dalam calon seterusnya, tetapi pembetulan belum diuji.
- Tiada hasil rank/unrank atau kesamaan sel DP yang boleh diterima. Tiada Native atau benchmark. Stage56 kekal NOT_ACCEPTED.
- Laluan BigInt lalai tidak berubah. Calon tidak diterima untuk integrasi produksi.

## NEXT

Pembetulan oracle dan penyimpanan artifak telah disediakan tetapi belum diuji. Minta kelulusan baharu sebelum satu run pembetulan pada SHA seterusnya. Jika diluluskan, periksa stdout/stderr, artifak ZIP/manifest, semua row digests, rank/unrank, RSS dan had masa. Jika tidak diluluskan, kekalkan calon yang telah dibetulkan tanpa pelaksanaan. Stage56 kekal NOT_ACCEPTED; tiada PATCH22/PATCH23, main, merge atau release.


## Rekod pelaksanaan pertama — gagal, bukan penerimaan (2026-12-11)

Run 48864950666, job 150265601546, SHA d8e0ac568549520fdda0e3f49f26a4f763b0bfb1. Runner berjaya menyediakan PHP 8.3.37 dengan GMP; keempat-empat lint PHP berjaya. Langkah oracle Python tamat dengan exit 1. Output stdout/stderr telah dialihkan ke fail dan tidak dipaparkan dalam log. Muat naik artifak juga gagal kerana nama artifak mengandungi aksara backslash literal; tiada artifak disimpan. Oleh itu bukti yang tersedia tidak menentukan sama ada ujian PHP calon selesai atau gagal sebelum oracle bebas bermula.

Audit kod selepas run menemui pepijat deterministik tambahan dalam oracle: bagi r=0 dan next_length=1, ungkapan math.comb(-1,0) tidak sah. Pembetulan menetapkan pekali r=0 kepada 1 secara eksplisit, pekali r>0 kepada 0 apabila next_length=1, dan menggunakan math.comb bagi kes selebihnya. Workflow juga dibetulkan untuk mencetak stdout/stderr sebelum gagal dan menggunakan nama artifak tanpa backslash. Ini pembaikan harness yang disediakan selepas run; belum diuji.

Run sampingan Canonical Names Lock 48864950500 SUCCESS. Tiada pengulangan, tiada Native, tiada benchmark dan tiada penerimaan Stage56. Stage56 kekal NOT_ACCEPTED. Satu lagi run hanya selepas kelulusan pemilik yang baharu.
