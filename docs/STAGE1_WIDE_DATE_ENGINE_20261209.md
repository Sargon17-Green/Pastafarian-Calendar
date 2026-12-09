# Stage1 — Wide Date Engine (2026-12-09)

## Atassuseq

- `pcal_date_engine_wide` production RTL-imi field-it tallimat naatsorsortarai: ukioq, cutlet canonical index, day-in-cutlet, month canonical index aamma day-in-month.
- Wide Month H-root pipeline, Wide rank aamma existing lex engine atorneqarput.
- Creation/target signed64; year signed64; opening/closing signed69; position/span signed70.
- Position target_day-opening_day; span closing_day-opening_day. 70-bit arithmetic kingorna 1..5778-imut killilerneqarpoq.
- External memory interface 64-bit address aamma 4096-byte records allanngortinneqanngilaq.
- Creation day F±50000; target day F±55778; selected year gate index ±1400. Bounds avataani fail-closed.

## QA

- Cases 11–14: ukiut 4999, 5000 aamma 5001; H-record counts 71836, 101594 aamma 129785.
- Five-field tuples AC.1 oracle-imut naleqqiullugit pinneqassapput.
- Alignment rejection, creation/target bounds, base-address overflow rejection, reset/flush, memory backpressure, H-record writes aamma lookups misilinneqassapput.
- Verilator/Clang, 3 GiB virtual-memory limit; compile 900s, per-case runtime 1200s.
- CI-mi uppernarsarneqannginnermini Native status NOT_VERIFIED.

## Killiliussat

Signed64 port width full signed64 input-domain support-iunngilaq. Full-domain performance, ASIC timing imaluunniit Stage1 acceptance oqaatigineqassanngilaq. Catalog64 PENDING; Stage1 OPEN/NOT_ACCEPTED. ASIC, Stage2, main, merge, release aamma external enquiry akuersissutigineqanngillat.
