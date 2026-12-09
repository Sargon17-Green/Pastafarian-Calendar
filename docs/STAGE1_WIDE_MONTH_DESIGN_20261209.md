# Stage1 — Qaammatit annertusisat (2026-12-09)

## Atassuseq

- `pcal_month_engine_wide` Wide Cutlet-imik aamma `pcal_sauce_engine_wide`-mik atuisarpoq.
- Creation aamma target ullut signed64 input-iupput; year/opening/closing signed64/69 output-iupput.
- Opening/closing assigiinngissut signed70-imi naatsorsorneqartarpoq, kingornatigut 1..5778-imut killilerneqarluni; DP nammineq 384-bit-imi allanngortinneqanngilaq.
- Cutlet ends/names aammalu month lengths/names packed format-it allanngortinneqanngillat.
- Gate cursor Wide Cutlet-ip iluani ataasiinnaq atorneqarpoq; F-imit nutaamik aallartinneqanngilaq.

## QA

- `tests/tb_month_wide.sv`: 18 canonical positive vectors, busy-input mutation, reset abort kingorna 1 test; katillugit 19/19.
- Year, opening/closing, cutlet geometry, qaammatit amerlassusaat, lengths aamma names tamarmik pinneqassapput.
- Workflow compile timeout 60s, runtime timeout 900s, virtual memory 3 GiB; Icarus 12.0.
- CI-mi uppernarsarneqannginnermini Native status NOT_VERIFIED.

## Killiliussat

H-root table pipeline, rank, lex/date end-to-end suli ilanngunneqanngillat. Sequential gate cursor-ip full signed64 domain runtime suli aaqqinneqanngilaq. Bounded QA PASS-ip full-domain performance imaluunniit Stage1 acceptance isumaqanngilaq. Catalog64 PENDING; Stage1 OPEN/NOT_ACCEPTED. ASIC, Stage2, main, merge, release aamma external enquiry akuersissutigineqanngillat.
