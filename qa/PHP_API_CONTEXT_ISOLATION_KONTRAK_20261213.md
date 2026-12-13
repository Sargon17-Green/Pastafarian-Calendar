# Kontrak QA: pengasingan konteks API PHP (2026-12-13)

## Status dan skop

Ini ialah QA terasing untuk kaedah kelompok sebenar dalam Stage56OptInDateTupleApi56. Ia bukan penerimaan Stage56, bukan bukti ketepatan pembina struktur pengeluaran, dan bukan kebenaran integrasi pengeluaran.

Kod Stage56OptInDateTupleApi56, Stage56YearStructureValidator56, CanonicalJdnBoundary56 dan ContextualYear5000Anchor56 dimuatkan daripada SHA yang dipinkan dalam aliran kerja. Kelas API tidak diubah. YearStructureProvider56 pengeluaran tidak dimuatkan; pengganti khusus ujian dengan nama kelas yang sama membekalkan struktur beku sintetik yang lulus pengesah sebenar.

## Provenans konteks

Sampul dan rekod tahun berasal daripada artifact 16623030937, run 48989114623. SHA-256 ZIP ialah e049f7b8789bd23b977a5f045db169768c038dea32551e0b9348fc7aa1f7b289; SHA-256 saksi JSON ialah 113f9d2381be3a1fb012154db7856cda4ff2ed8751e877902de3531b7f137fc3.

Dua konteks utama:
- Hari pengiraan -13333902: tahun 4999, 5000 dan 5001 menggunakan indeks pintu -10 hingga 13.
- Hari pengiraan -13333901: tahun 4999, 5000 dan 5001 menggunakan indeks pintu -11 hingga 10.

Kedua-duanya berada dalam julat API asal -12 hingga 14. Konteks -13333900 disimpan sebagai kawalan negatif: tahun 4999 memerlukan indeks -14 dan -13, yang berada di luar julat API. Penolakan ini mesti kekal.

Peta 27 pintu diambil daripada fixture API sedia ada dan setiap nilai yang bertindih disemak terhadap saksi artifact. Sumber Scroll yang diikat ialah cc2cf0b422757a5e7c33218ce30cffa8f99c6786; sumber PHP pengeluaran yang dirujuk ialah fcaf1674d2c4125b6794fd37312f68d11aa2a8dd.

## Struktur ujian

Struktur sintetik dibina secara deterministik untuk setiap konteks dan setiap tahun, kemudian dibekukan dalam pengganti pembekal ujian. Setiap struktur diperiksa oleh Stage56YearStructureValidator56 yang sebenar sebelum digunakan. Struktur ini sengaja bukan keluaran algoritma pengeluaran; ia hanya menyediakan dua struktur sah yang berbeza untuk menguji pengasingan konteks, cache kelompok, penolakan dan pemulihan.

Sembilan sasaran dipilih daripada persilangan julat tarikh kedua-dua konteks: tiga sasaran bagi setiap tahun 4999, 5000 dan 5001. Sasaran yang sama dihantar kepada kedua-dua objek API. Setiap sasaran mesti menghasilkan tuple berbeza antara konteks, dan hasil mesti kekal sama tanpa mengira susunan A→B atau B→A.

## Gerbang ujian

1. Jalankan empat kelompok berjaya dalam satu proses dan dengan objek BootstrapKernel yang sama: A kemudian B, kemudian B kemudian A.
2. Bagi setiap kelompok, pembekal dipanggil tepat sekali bagi setiap tahun sasaran yang berbeza; tiga tahun bermaksud tiga panggilan, bukan sembilan.
3. Saksi tahun daripada konteks B yang diserahkan kepada API A mesti ditolak.
4. Struktur tahun 4999 daripada konteks B yang diserahkan kepada konteks A mesti ditolak oleh pengesah struktur.
5. Suntik kegagalan sekali pada tahun 5000 selepas struktur tahun 4999 telah dimuatkan. Sahkan panggilan separa, kemudian ulang kelompok dan sahkan pemulihan tanpa pembinaan struktur pengeluaran.
6. Kelompok sepuluh sasaran mesti ditolak sebelum pembekal dipanggil.
7. Konteks -13333900 mesti ditolak kerana pintu -14/-13 tidak tersedia dalam julat API.
8. Sahkan objek API tidak menyimpan cache, callback atau saksi mutable sebagai medan tambahan.

## Had pelaksanaan

- PHP 8.3.37, 64-bit, memory_limit 512M.
- Had luaran proses PHP: 180 saat; had memori RSS: 524288 KiB.
- Aliran kerja keseluruhan: 10 minit.
- Tiada binaan semula tiga tahun, tiada eksport asas, tiada Scroll, tiada Node, tiada GMP, tiada perubahan fail src dalam commit QA ini.
- Tiada perubahan pada branch PHP+Bahasa-Melayu, tiada merge, main, integrasi pengeluaran atau release.

## Tafsiran penerimaan

PASS hanya mengesahkan pengasingan konteks pada kaedah kelompok API menggunakan pembekal struktur ujian sintetik. Ia tidak mengesahkan pembinaan struktur pengeluaran atau penerimaan Stage56. Stage56 kekal NOT_ACCEPTED sehingga semua pintu penerimaan kanonik dipenuhi dengan bukti berasingan.
