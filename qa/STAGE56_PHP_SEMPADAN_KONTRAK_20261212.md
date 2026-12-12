# Stage56 · Ujian QA pada dua pintu bukan asas

PC-BRANCH-PHP-MALAY · 2026-12-12 · Keputusan 11 dan 13

## Input dan pengasingan

Induk QA `fae606ccad088240312834d8a57cbc69069eb843` merekodkan hasil hari asas. Ujian ini tidak mengulanginya. Kod peta yang sama dipisahkan ke dalam PetaPintuQa56.php. Jejak pilihan baharu diaktifkan hanya oleh pemacu sempadan. Pemacu lama hanya menjalani semakan sintaks.

PHP 8.3.37 64 bit menjana pintu daripada kernel PHP `fcaf1674d2c4125b6794fd37312f68d11aa2a8dd`, pepohon src `d5cfb0dbe02187404829f6b8e5d9a5e2b97dc974`. Tiada jadual pintu, rekod tahun atau pangkat rujukan dibekalkan. Bagi j dalam (−1, +1), jana c = G_j + ofset untuk −1, 0, +1 mengikut urutan. Kongsi hanya peta dan kernel. Setiap c mesti berbeza daripada hari asas. Bekukan SHA256 php.json sebelum mengambil sumber Scroll `cc2cf0b422757a5e7c33218ce30cffa8f99c6786`. Semak cap sebelum dan selepas perbandingan.

## Syarat lulus

1. Peta berturutan melalui indeks sifar. Bandingkan setiap kedudukan dengan ReferenceGateTable. Julat meliputi kedua-dua hujung carian jiran. Jurang 42 hingga 963 hari.
2. Selang (G_k, G_{k+1}] memberi k = j−1, j−1, j. Calon sauh hari sebelum dan hari tepat mesti sama mengikut urutan. Hari selepasnya menggugurkan semua calon yang tutup pada j dan menambah semua calon yang buka pada j. Kedudukan relatif calon bersama kekal sama. Pangkat dikira semula bagi setiap c.
3. Scroll menjana rujukan sendiri dengan referenceYear5000 dan discoverYearCandidates serta selectYearCandidate untuk jiran. Tahun 4999 berakhir pada bukaan sauh dan 5001 bermula sehari selepas penutup sauh. Kedua-dua pilihan jiran menggunakan c dan hari pintu tetap. Meterai 12, 10, 11 masing-masing bagi 4999, 5000, 5001.
4. Bandingkan setiap pasangan indeks terisih, bilangan calon, pangkat 1-asas dan lima medan tahun. Sekurang-kurangnya enam jurang, 252 hingga 5778 hari, susunan panjang kemudian hari buka. Sahkan 18 pilihan, 90 medan dan 12 jahitan pada indeks serta hari. Tiada padanan separa.
5. Tolak lapan kerosakan secara berasingan dengan sebab tepat bagi pintu hujung, bilangan konteks, hari, selang tepat pada pintu, bilangan calon, pertukaran dua calon bukan pilihan, pangkat salah dalam julat dan medan tahun jiran.
6. Satu percubaan pada induk dipin. Had 600 pintu, PHP 512 MiB dan 900 s, Node 22.16.0 dengan ruang lama 384 MiB dan 180 s, RSS setiap proses maksimum 524288 KiB, kerja 25 minit. Kedua-dua kod keluar mesti sifar dan stderr kosong. Periksa SHA, log, saiz dan SHA256 ZIP, CRC serta manifes. Audit bebas atas peta mesti menyemak semula senarai calon dan pilihan.

Ujian terhad ini tidak memberikan penerimaan Stage56, pengesahan semua tarikh atau kebenaran integrasi. Tiada perubahan produksi, pengaktifan GMP, eksport semula 271 tuple, penanda aras pasangan atau penerbitan.
