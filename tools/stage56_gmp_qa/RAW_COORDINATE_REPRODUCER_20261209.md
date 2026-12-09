# Pembiak semula ketidakpadanan koordinat mentah — PHP + Bahasa Melayu

Tarikh: 2026-12-09  
Status: `RAW_COORDINATE_CAUSE_REPRODUCED_NOT_ACCEPTANCE`

## Artifak sumber yang dipinkan

1. Perbandingan mentah pengeluaran: [run 46142645805](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46142645805), artifak `15263468829`, SHA-256 `27f6de6de2ff525e32d5d5f7bc55ce41ebeae9d488212f5c07a6a74ee800b500`. Manifest dalaman: 80/80 fail sepadan; CRC ZIP lulus. `sauce-php.exit=0`; `sauce-compare.exit=1` seperti dijangka bagi pintu mentah yang gagal.
2. Jejak terjemahan 46 jatuhan: [run 46183249911](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/46183249911), artifak `15277509886`, SHA-256 `bc691ab3ab8941583301a9bd75e4f59658b2ada7a46c3ac586c1b50b6b20c29e`. Run dan kerja jejak selesai `success`; `exit-code=0`; `DIAGNOSTIC_PASS`.
3. Pintu pariti koordinat sembilan pasangan: [run 48016876253](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48016876253), artifak `16148586267`, SHA-256 `4196b50fe3a470da991109d7d49b358f4b33ab3a5d00cdb8ded7a0c03bfda11d`. Artifak menunjukkan `gate.exit=0`, sembilan baris lulus dan `source_bound_coordinate_parity=true`. **Run/kerja GitHub Actions keseluruhan berstatus `failure`**, bukan `success`: selepas gate selesai, pengesah resit masa gagal dengan `AttributeError: 'NoneType' object has no attribute 'group'` ketika menghuraikan baris masa dinding. Log menunjukkan corak regex dalam rentetan mentah menggandakan garis miring terbalik (`\\(`), lalu tidak sepadan dengan label GNU `time`. Pembiak semula baharu berjaya menghuraikan semula resit yang sama dengan regex dibetulkan: CPU luaran 39.34 s dan masa dinding 39.36 s. Ini mengesahkan kegagalan berada pada pengesah pascagate, bukan pelaksanaan gate; keputusan CI asal tetap `failure` dan tidak diubah.

Ketiga-tiga artifak disahkan terhadap SHA-256 dan manifesnya; ZIP CRC diperiksa. Skrip pembiak semula tidak menganggap kegagalan CI sebagai kejayaan.

## Keputusan perbandingan

| Tahun | Medan berbeza dalam input mentah | Selepas terjemahan | Jejak jatuhan |
|---|---|---|---:|
| 4999 | `bowls`, `drop46_order`, `response_first`, `next_bowl_id` | Kelima-lima medan sepadan; `response_step` memang sama dalam input mentah | 46/46 sepadan |
| 5000 | Kelima-lima medan | 5/5 sepadan | 46/46 sepadan |
| 5001 | Kelima-lima medan | 5/5 sepadan | 46/46 sepadan |

Perbezaan pertama dalam jejak kaunter ialah `/counts/0`: PHP `3442851`, oracle Python `1`. Asal koordinat rujukan ialah `-13334246`; asal PHP ialah `-15055671`. Anjakan yang dibuktikan ialah tepat `-1721425`.

Penukaran yang sepadan ialah:

- `c_php = c_source - 1721425`
- `t_php = t_source - 1721425`

Kedua-dua input kernel ditukar sekali pada sempadan sumber. Rekod tahun, pintu dan hasil tidak dianjak. Selepas penukaran, enam mangkuk, susunan jatuhan ke-46, `response_first`, `response_step` dan `next_bowl_id` sepadan dengan oracle; jejak 46 jatuhan juga sepadan bagi ketiga-tiga tahun.

## Pembaikan QA dan pembanding

Pintu `CanonicalJdnBoundary56::translatedPair()` sedia ada ialah penyesuai sumber-terikat QA yang melaksanakan penukaran tepat sekali. `sauce_first_divergence.py` mengesahkan jejak penuh terhadap sumber kanonik. `coordinate_parity_gate.py` mengesahkan sembilan pasangan baharu, kaunter, enam mangkuk, permutasi jatuhan ke-46, tujuh deskriptor respons dan kawalan negatif. Tiada perubahan diperlukan pada cabang pengeluaran untuk pembuktian koordinat ini.

Skrip baharu `raw_coordinate_reproducer_20261209.py` mengadjudikasi ketiga-tiga artifak secara deterministik. Ia mengesahkan identiti sumber, SHA-256, CRC, manifes, lima medan mentah, lima medan terjemahan dan jejak 46 jatuhan. Ia **tidak menjalankan PHP** dan tidak menggantikan ujian runtime. Exit `0` hanya bermaksud rantaian bukti artifak konsisten dan punca koordinat berjaya dihasilkan semula.

- SHA-256 skrip: `b2e17a5446c43261bb45928d45e650007c6cc331925df7be57b72d8c2e84a817`
- SHA-256 laporan: `4dffb86aeea004e6024c17ec70ad362a7a4332d6cc9ce215c466f02f706d19ab`

## Sempadan penerimaan

- `raw_parity=false` kekal.
- `stage56_accepted=false` kekal.
- Q4 Native penuh: `NOT_RUN`.
- Tiada perubahan pada cabang pengeluaran, `main`, gabungan atau keluaran.
- Keputusan koordinat QA tidak membatalkan keputusan mentah sejarah dan tidak meluluskan Stage56.

## Cara mengulang adjudikasi artifak

Muat turun tiga ZIP daripada pautan artifak di atas, kemudian jalankan:

```powershell
python tools/stage56_gmp_qa/raw_coordinate_reproducer_20261209.py `
  --raw-artifact .\PC-BRANCH-PHP-MALAY-RAW-MISMATCH-15263468829.zip `
  --trace-artifact .\PC-BRANCH-PHP-MALAY-COORDINATE-TRACE-15277509886.zip `
  --coordinate-gate-artifact .\PC-BRANCH-PHP-MALAY-COORDINATE-GATE-16148586267.zip `
  --output-dir .\raw-coordinate-reproducer-output
```

Direktori output mesti belum wujud. Laporan dan cap SHA-256 ditulis di dalamnya. Tiada CI, Native, Soak atau perubahan pengeluaran dilancarkan oleh skrip ini.