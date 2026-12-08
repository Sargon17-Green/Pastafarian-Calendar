# Keputusan audit bebas pariti koordinat — 2026-12-08

Projek: PC-BRANCH-PHP-MALAY. Keputusan terhad: source_bound_coordinate_parity=true; Stage56 NOT_ACCEPTED; raw_parity=false (diagnostik sejarah).

## Bukti tepat
- Larian 48016876253, kerja 147307966070, SHA QA 479accbf80ad0888a4815910f4b1aa52ed322e24: completed/failure. Kerja lain dilangkau. https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48016876253/job/147307966070
- Artifak 16148586267, 9204 bait; SHA256 4196b50fe3a470da991109d7d49b358f4b33ab3a5d00cdb8ded7a0c03bfda11d disahkan daripada ZIP sebenar; CRC 25/25, manifes 24/24, tiada nama pendua atau entri tambahan. https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48016876253/artifacts/16148586267
- report.json SHA256 7a5ca548ecf31510ca38d756964f47344e40264fe0a888a2dfa844406f7feba5 sepadan dengan stdout; gate.exit=0, stderr kosong.
- HEAD pengeluaran fcaf1674d2c4125b6794fd37312f68d11aa2a8dd dan QA 479accbf80ad0888a4815910f4b1aa52ed322e24 disahkan secara langsung sebelum rekod ini. Sumber kanonik cc2cf0b422757a5e7c33218ce30cffa8f99c6786. Ketiga-tiga HEAD sebelum/selepas sepadan, enam fail status kosong.
- Blob gerbang 60990737a58672b6f9fed5fb6a2a9be53f931a44, pindaan 879e1c4d7395894ec477027f6cbac85bc2329ade, sempadan 10104e21335e04f59255e779e0963e22e6c38a4d dan teras kanonik e99f6a6b2413bed2f972ef24360a466df59e34cd disahkan melalui bacaan GitHub dan pin dalam log. Hash sumber dalam laporan sepadan dengan resit sumber.

## Audit
Semakan berasingan terhadap ZIP, tanpa menjalankan semula PHP atau oracle: sembilan pasangan tepat dalam susunan kontrak, 9/9 objek actual/expected sama secara ketat; anjakan -1721425 sekali dan songsangan; lima kaunter, enam mangkuk, permutasi drop46 dan tujuh deskriptor setiap pasangan; 36/36 kawalan negatif berbeza daripada kaunter betul, 27/27 penolakan dengan kod tepat. PHP 8.3.37 64-bit tanpa GMP. Resit luaran: CPU 39.20+0.14=39.34s, dinding 39.36s, RSS maksimum 25372 KiB (bukan ukuran agregat memori); RLIMIT_AS 536870912, timeout 898s +2s. Resit dalaman CPU anak 39.248142s dan dinding 39.284474269s. Tiada had dilepasi.

Kegagalan CI berlaku pada baris 7 penghurai Python selepas pengiraan, manifes dan semakan exit/stderr/status: regex mentah mempunyai backslash berganda bagi kurungan medan masa dinding, menyebabkan AttributeError. Audit bebas menggunakan awalan literal medan dan menukar komponen masa kepada saat; status GitHub kekal failure, tidak diubah kepada success. Penerimaan gerbang khusus berdasarkan bukti terikat yang diaudit, bukan pelabelan semula CI. Tiada ulangan, perubahan sumber pengeluaran, pelonggaran had atau kelulusan penuh.

## Seterusnya
Keputusan pemilik berasingan diperlukan untuk kempen Q1–Q3 penuh seperti kontrak FULL_QUALIFICATION_CONTRACT_20261207.md dan pindaan koordinat. Q4 Native penuh, promosi, main, merge dan release tidak dibenarkan. Semua gerbang lain kekal. Tiada kerja latar belakang.
