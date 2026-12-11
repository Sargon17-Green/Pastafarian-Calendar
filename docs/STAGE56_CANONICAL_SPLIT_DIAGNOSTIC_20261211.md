# Diagnostik terpisah dengan rujukan kanonik — 2026-12-11

Pemilik memilih A: sediakan QA sahaja. Tiada pelaksanaan, lint atau penerimaan Stage56.

Kempen PHP Oracle terpisah pada ecc64f2bb8076ded503d9a2fcb898c2f1f5cb061 tamat watchdog900.047s; calon tidak bermula. Jangan ulang kempen itu. Rujukan baharu menggunakan commit kanonik cc2cf0b422757a5e7c33218ce30cffa8f99c6786, tree 7d6af36db062cad249e6ad768790fa99129922e6; hanya tiga blob kanonik yang diperlukan dipungut dan disahkan terhadap metadata tree serta pin blob. Python core dan Scroll dipinkan SHA256.

Q1 run48158850584/artifact16212464388 telah diperoleh semula: ZIP 8979 bait SHA256 fd93d4f3db96ef81b25d935c303a3c4bd10d3e502a096a9ad59689de968b31a1, CRC20/20 dan manifes19/19. expected.json asal SHA256 6439606714aa67975b1c923dda1f3fd75739dfbc4ba6a4151924a201a198dc47 disimpan sebagai base64 byte tepat dalam pelancar, bukan hasil ciptaan baharu. Pelancar mesti mengesahkan hash sebelum penggunaan. Kedua-dua enjin mengira 10 sasaran: 9 Q1 dan calculation_jdn untuk A07. Semak persetujuan lengkap, 27 gate, tiga rekod tahun dan dua jahitan terhadap fixture, kemudian 9 rekod pertama mesti sama tepat dengan Q1. Tiada hasil A07 direka.

Nama sumber dibandingkan tanpa normalisasi. Kedua-dua enjin mesti bersetuju pada katalog 17 cutlet dan 47 bulan. Indeks satu-asas memetakan nama sumber kepada katalog Melayu blob e01ddb69525e866bad46b943189c3f5050750a03. Ini menguji kesetaraan indeks dan output katalog Melayu yang sudah dipinkan, bukan mengesahkan mutu terjemahan bebas. Rekod bukti indeks untuk semua 10 tuple.

Calon dan bootstrap QA asal dikekalkan byte tepat, tanpa GMP. Sumber PHP, A01–A10 asal, semantik A06/A07/A08 dan 12 kes sparse tidak berubah. Hasil rujukan mentah dan frozen hanya dalam memori induk semasa calon berjalan; folder rujukan dibuang sebelum calon. Tiada fail expected tersedia kepada calon, tetapi bukan sandbox OS. Pembanding proses ketiga kekal 50 komponen tepat. Bukti mentah dua enjin, indeks, hash, profil calon, resit dan ZIP disimpan selepas pelaksanaan. Tiada ulangan; hentikan pada kegagalan.

Cadangan had untuk kelulusan seterusnya: bajet masa gabungan Python+Node 900s (setiap proses menggunakan baki bajet), calon PHP heap512M/watchdog900s; preflight dan pembanding 30s. Python/Node Windows tiada had keras RSS/AS dalam draf ini; Q1 terdahulu memakai AS2GiB di Linux, jadi ini bukan keadaan sumber serupa. Kelulusan berasingan diperlukan untuk had ini dan satu kempen. Versi Python/Node perlu direkod; ketiadaan Node ialah halangan preflight, bukan alasan memasang tanpa izin. Lint fail baharu sebelum pelaksanaan. Jangan gunakan keputusan diagnostik sebagai pengganti gerbang asal.

Arahan hanya selepas kelulusan: python tools/stage56_gmp_qa/stage56_canonical_split_runner_20261211.py SHA_KOMIT_TEPAT.
