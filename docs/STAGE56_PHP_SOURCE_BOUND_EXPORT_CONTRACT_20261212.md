# Kontrak eksport struktur tahun PHP terikat sumber — 12-12-2026

PROJECT_ID: PC-BRANCH-PHP-MALAY  
Skop: pengesahan sumber PHP produksi dan eksport struktur tahun QA; bukan penerimaan Stage56.

## 1. Penemuan seni bina yang disahkan

Repositori produksi `Sargon17-Green/Pastafarian-Calendar`, cabang `PHP+Bahasa-Melayu`, HEAD `fcaf1674d2c4125b6794fd37312f68d11aa2a8dd`, mengandungi `YearStructureProvider56.php`, `ContextualYear5000Anchor56.php`, `CanonicalJdnBoundary56.php` dan komponen PHP untuk membina cutlet, panjang bulan, month weaving dan nama.

`YearStructureProvider56::buildVerified()` ialah pembina struktur PHP sebenar. Ia menggunakan `BootstrapKernel`, `YearStructureSlices56`, `MonthWeavingRanker56` dan `UnboundedUniformChoice56`.

Namun, ia menerima `anchorCandidate`, `trustedAnchor`, `year`, `trustedYear` dan `gateDay` melalui input/callback pemanggil. `ContextualYear5000Anchor56` mengesahkan kesamaan dan konteks, tetapi tidak mengesahkan asal-usul callback. `DateTuplePatch23` kekal adapter yang menerima `yearStructureProvider` tersuntik; ia tidak membina provider ini secara automatik.

Kesimpulan: kod pembina struktur PHP boleh dipinkan dan diuji pada tahun sebenar; sauh Year5000 serta peta gate belum dijana secara bebas oleh PHP.

## 2. Pengepaman sumber PHP produksi

| Identiti | Nilai |
|---|---|
| Cabang | `PHP+Bahasa-Melayu` |
| Commit | `fcaf1674d2c4125b6794fd37312f68d11aa2a8dd` |
| Commit tree | `6b9556fbe418b7c51cc31eca8b03e9b036106ad3` |
| `src/` tree | `d5cfb0dbe02187404829f6b8e5d9a5e2b97dc974` |
| Provider blob SHA-1 | `8d4afe6838a31f76a8a94f5196c8f6c9e30fe73d` |
| Provider SHA-256 | `248b140eb77bcbc771b8e9322f8b85403ed11fd0d1c4f47030295e1a68d8375f` |
| Anchor binder blob SHA-1 | `6c0169b5705f1a4b06f96001e1b48210e057d9b1` |
| Anchor binder SHA-256 | `70e51b0a75623c6b2a7b8b3f58351b197a2f5cda01c5d19d70ce9662e93e1197` |

Fail dan hash komponen langsung serta fail sokongan ujian berada dalam `tools/stage56_gmp_qa/php_source_bundle_20261212.json`. Checkout produksi disahkan read-only: commit, tree, `src/` tree, blob SHA-1, SHA-256, origin dan worktree bersih.

## 3. Konteks Year5000 dan saksi luaran

- Repositori kanonik: `Sargon17-Green/pastafari-calendar`.
- Commit luaran: `cc2cf0b422757a5e7c33218ce30cffa8f99c6786`.
- `calculation_jdn`: `-13334246`.
- External reference JSON SHA-256: `46b2f316eb2b08c2dc99fd827d8e0a227061c9b97bbb708842318c08a7bf1880`.
- Gate witness SHA-256: `f2d5c4275dcc4294bd892b8699f8a41b07852940906c13c8f8e43229fefa46c1`.
- Python samples SHA-256: `10cb2b082e035c7eb28915b7edddec5f4a7fbe2f332efefa875893ebc1aa9635`.
- Independent Scroll gate report SHA-256: `ea04f4e97a6e3dac3ed3f7070f977fe10e1d30768c3b0a7b2727fec8ba87e7ad`.
- Normative Scroll text SHA-256: `d36b0c944b4685d1aa1d89bb20a8dd530ee3167c897dcdf85161a7ec0dde9c96`.

Anchor Year5000: open index -4, close index 4, open day -13336278, close day -13332034. Asal-usulnya mesti dilabel `EXTERNAL_CANONICAL_CONTEXTUAL_WITNESS_NOT_PHP_DERIVED`.

| Tahun | Open gate | Close gate | Hari | Bulan |
|---|---|---|---:|---:|
| 4999 | -12 / -13340404 | -4 / -13336278 | 4,126 | 34 |
| 5000 | -4 / -13336278 | 4 / -13332034 | 4,244 | 45 |
| 5001 | 4 / -13332034 | 14 / -13326467 | 5,567 | 46 |

Artifak provenance asal: run `48907203457`, artifact `16586683293`, ZIP SHA-256 `30c340843d329ad86b066a76c3cd783ac2def5b698135ac252f7940f3689452e`; semua 40 entri manifest telah disahkan.

## 4. Prosedur eksport dan semakan

Workflow mengambil artifak provenance yang dipinkan, checkout PHP produksi dan sumber kanonik secara read-only, mengesahkan semua fail bundle, kemudian menjalankan ujian source-bound sedia ada untuk setiap tahun. Ujian itu membina struktur dengan PHP produksi, menyemak oracle cutlet bebas, month lengths, keseluruhan month weaving dan roundtrip ranker. Satu verifier tambahan membandingkan tuple lima komponen PHP dengan semua sampel Python yang sebelum ini telah disahkan terhadap Scroll: 75 + 97 + 99 = 271 tuple.

Setiap tahun berjalan secara berasingan dengan had 900 saat dan 512 MiB. Kegagalan pertama menghentikan kempen; tiada retry. Ini bukan benchmark pasangan: tiada perbandingan BigInt/GMP atau kriteria prestasi, dan GMP tidak diperlukan. Masa dalaman yang direkod oleh harness sedia ada hanya diagnostik QA, bukan keputusan prestasi.

## 5. Batas keputusan

Jika eksport lulus, ia membuktikan bahawa kod PHP produksi yang dipinkan menghasilkan struktur dan tuple yang sepadan dengan saksi kanonik luaran bagi konteks calculation JDN yang dinyatakan. Ia tidak membuktikan PHP menjana sendiri Year5000, gate positions atau rekod tahun, dan tidak membuktikan DateTuplePatch23 telah diintegrasikan secara automatik.

Untuk menutup jurang tersebut, kerja berasingan diperlukan bagi sumber PHP yang menjana gate index-to-day dan pemilihan Year5000 daripada `calculationJdn`, atau autentikasi formal kepada sumber pengeluaran luaran. Integrasi PATCH22/PATCH23, promosi GMP, benchmark baharu, merge dan release tidak termasuk dalam kebenaran ini.

Status yang dibenarkan: `PHP_SOURCE_BOUND_YEAR_EXPORT_PASS_NOT_STAGE56_ACCEPTANCE` dan `PHP_SCROLL_TUPLE_DIFFERENTIAL_PASS_NOT_STAGE56_ACCEPTANCE` jika semua eksport lulus. Stage56 kekal `NOT_ACCEPTED`.
