# Stage 1 — Wide Date Engine: uppernarsaatit 2026-12-10

## Uppernarsaatit

HEAD misilinneqartoq: `69dbce8b1fd053cd5f0fcb952248775a19884892`.
Stage1 OPEN/NOT_ACCEPTED. Production RTL fields tallimat naatsorsorpai; killiliussat suli atuupput.

[Wide Date Engine run 48410657089](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48410657089): jobs 4/4 SUCCESS.

| Case | Year | Cutlet | Ulloq | Qaammat | Ulloq | H writes | H reads | Cycles | Runtime s | RSS KiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 13 | 5000 | 13 | 218 | 26 | 105 | 101594 | 8740 | 427242 | 445.16 | 620000 |
| 14 | 5001 | 9 | 1 | 41 | 1 | 129785 | 0 | 488849 | 842.34 | 618968 |

- Case 13: artifact 16337552707, 11843 bytes, SHA256 `67dd0a61e5d111a9d4b4ae03eed18033e672e8698e0fb9a23c8114703cde51e3`, CRC8/8.
- Case 14: artifact 16339211839, 11841 bytes, SHA256 `19b801c42fb4036af0e4085cd830e31f9c7a78ed8d8774d8e87f0e7873333cb9`, CRC8/8.
- ZIP-it SHA256 namminerisamik naatsorsorneqarput; checked-head, run.log aamma exit0 uppernarsarneqarput. Alignment, creation/target bounds, address overflow, reset, busy input allanngortinneqarnerat aamma done pulse TB-mi misissorneqarput.
- Case 11/12 CI metadata SUCCESS; taakkua ZIP-it siornatigut misissorneqarsimapput, uani nutaamik ZIP-imik misissuineq pinngilaq.
- Case 14-mi H reads=0: ukiup ulluani siullermi naatsorsuutigisatut; case 13-mi H reads=8740. Taakku tamarmik ataatsimut fields tallimat uppernarsarpaat, H record-it tamarmik immikkut recurrence-mut uani naleqqiunneqanngillat.

[H-root pipeline/rank run 48410657622](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48410657622), job 148685013500 SUCCESS. Artifact 16336749121, 20566 bytes, SHA256 `fd44c3b32acea91a4ce1123923147386cd7f0d9a6e4bf3161f4b843e2f86b360`, CRC13/13, checked-head eqqortoq. H records 101594, bytes 416129024, writes 101594, write stalls 28782, reads 4, invalid 3, memory error 1, reset flush 1. Runtime 495.42s, RSS471820KiB; rank 0.84s RSS8460KiB, 22469 bits, cycles22944, exit0/0.

| Binary | Bytes | SHA256 |
|---|---:|---|
| root |4096|b6177d732b37dd3e99cddeaae404834790fa30c2af5947e5437f49f381a69cfb|
| root minimal |2809|925c8a377ab6e61ed5d71f5ca7b7b5b184923308a0b7a27113bbd0085af0c5da|
| rank |4096|61c98350827a287174869c155623ebd97b3bdede8723e0a767d9892141faba2b|
| rank minimal |2809|2c447438a567fbc40a79c68fb8b3f27f308cb89a2f59aaba1d2275dd3acf1a06|

SHA256 4/4 namminerisamik naatsorsorneqarput, CI-mi pinned hashes-imut naapertuullutik.

## Killiliussat aamma misissuinerit tullii

- `rtl/pcal_date_engine_wide.sv` blob b660258ac18070f8dcbf196c6f340f8820ebddcf: c,t signed64, actual production pipeline, rank aamma lex; done/date_valid cycle ataatsimut. QA/oracle import top module-mianngilaq.
- `rtl/pcal_year_engine_wide.sv` blob 11de8f7675435eecf3e868e0cb331785458e7b43: F±50000 creation, F±55778 target. `rtl/pcal_cutlet_engine_wide.sv` blob 070c07b1bd12bd3c62ce6d5d93464b044596922e: selected gate indices −1400..+1400. Signed64 port domain tamarmiusoq akuersissutigineqanngilaq.
- `tests/tb_pcal_date_engine_wide.cpp` blob 8310d53947bfc9f11f405b1beffc420a0227ead0: request naammassereerpat ready uternera misissorneqarpoq; request nutaaq reset-eqarani suli misilinneqanngilaq. Suliassaq nutaaq: oracle-p nutaamik c,t toqqakkat atorlugit transaction-it marluk reset-eqanngitsumik, H memory base allanngorlugu, stale table/response aamma outputs eqqortumik atorneqannginnerat misissorneqassapput; AC.1/#11–14 uteqqinneqassanngillat. Test nutaaq suli NOT_RUN.
- Full signed64 domain, worst-case runtime, synthesis/ASIC aamma katalog 64 PENDING. Stage1 akuersissutigineqanngilaq; 1.6/1.7 catalog gate-it ammapput. Oqaasileriffik-mut saaffiginnittoqassanngilaq. H45/H11/join25007/linked20763/AC.1/#11–14 uteqqinneqassanngillat. Stage2/main/merge/release pinngillat.
