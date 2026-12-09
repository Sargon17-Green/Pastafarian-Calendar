# Stage1 — Wide Cutlet (2026-12-09)

## Atassuseq

- Wide Year-imut gate-it ukioq toqqarneqartoq ilanngullugu tunniunneqassapput: `gate_count[7:0]` aamma `gate_offsets_packed[1793:0]`.
- Offset-it opening_day-mut naleqqiullugit naatsorsorneqassapput; siulleq 0, kingullerpaaq closing_day-opening_day, tamarmik 0..5778 iluaniittassapput.
- Label10-imi gate-it toqqarneqartut ascending-upput; Label11-imi opening-imiit forward; Label12-imi closing-imiit backward. Label12-imi output ascending-imut utertinneqassaaq.
- Wide Cutlet Wide Year-ip gate-offset output-ii atorlugit naatsorsuisarpoq. Gate cursor F-imit aappassaanik aallartinneqanngilaq; Wide Year ataasiinnaq persistentiusumik atorneqarpoq.
- Ullut signed69, assigiinngissutit signed70, gate offsets 13 bit, combinatorial intermediates 384 bit. External memory address allanngortinneqanngilaq.

## QA

- `tests/tb_cutlet_wide.sv`: 18 canonical positive vectors, busy-input mutation, reset abort kingorna 1 test; katillugit 19/19.
- Packed cutlet ends/names, year, opening/closing, selected name/day tamarmik pinneqassapput.
- Workflow compile timeout 60s, runtime timeout 600s, virtual memory 3 GiB. Icarus 12.0.
- CI-mi uppernarsarneqannginnermini Native status NOT_VERIFIED.

## Killiliussat

Sequential gate cursor-ip full signed64 domain runtime suli aaqqinneqanngilaq. Bounded QA PASS-ip full-domain performance imaluunniit Stage1 acceptance isumaqanngilaq. Catalog64 PENDING; Stage1 OPEN/NOT_ACCEPTED. ASIC, Stage2, main, merge, release aamma external enquiry akuersissutigineqanngillat.
