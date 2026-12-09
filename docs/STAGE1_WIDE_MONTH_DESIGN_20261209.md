# Stage1 — Qaammatit annertusisat (2026-12-09)

## Atassuseq

- `pcal_month_engine_wide` Wide Cutlet-imik aamma `pcal_sauce_engine_wide`-mik atuisarpoq.
- Creation aamma target ullut signed64 input-iupput; year/opening/closing signed64/69 output-iupput.
- Opening/closing assigiinngissut signed70-imi naatsorsorneqartarpoq, kingornatigut 1..5778-imut killilerneqarluni; DP nammineq 384-bit-imi allanngortinneqanngilaq.
- Cutlet ends/names aammalu month lengths/names packed format-it allanngortinneqanngillat.
- Gate cursor Wide Cutlet-ip iluani ataasiinnaq atorneqarpoq; F-imit nutaamik aallartinneqanngilaq.
- Creation day F±50000; target day F±55778; selected year gate index −1400..+1400.

## QA

- `tests/tb_month_wide.sv`: 18 canonical positive vectors, 4 domain-bound rejection cases, busy-input mutation aamma reset-abort kingorna recovery; katillugit 23/23 markers naatsorsuutigineqarput.
- Year, opening/closing, cutlet geometry, qaammatit amerlassusaat, lengths aamma names tamarmik pinneqassapput.
- Workflow compile timeout 60s, runtime timeout 900s, virtual memory 3 GiB; Icarus 12.0.
- Domain-bound test-it suli Native CI-mi uppernarsarneqanngillat; Stage1 OPEN/NOT_ACCEPTED.

## Killiliussat

H-root table pipeline, rank, lex/date end-to-end suli ilanngunneqanngillat. Signed64 port width full signed64 domain-imi akuersissutaaneqanngilaq. Creation/target bounds aamma year-index bounds avataani fail-closed; bounded QA PASS Stage1 acceptance isumaqanngilaq. Catalog64 PENDING; Stage1 OPEN/NOT_ACCEPTED. ASIC, Stage2, main, merge, release aamma external enquiry akuersissutigineqanngillat.
