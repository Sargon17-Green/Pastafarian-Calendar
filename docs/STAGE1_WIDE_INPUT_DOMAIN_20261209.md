# Stage1 — Wide input domain aamma fail-closed bounds (2026-12-09)

## Killiliussat

F = −15055671.

- Creation day: `[F−50000, F+50000]` = `[−15105671, −15005671]`.
- Target day: `[F−55778, F+55778]` = `[−15111449, −14999893]`.
- Selected year gate indices: `−1400..+1400`.
- Year span: `252..5778` ullut; month lengths 4..123; qaammatit 1..47.

Target envelope creation envelope-mit 5778 ullunik annertuneruvoq, ukiup geometry-ata killiffii creation envelope-ip avataani inissisimasinnaammata. Existing Wide Year vectors 19/20 target day F±50000 avataaniittoq, kisianni F±55778 iluaniittoq, akuersissutigineqartussaavoq.

Wide Year invalid creation/target bounds itigartittarpai cursor scanning aallartinnginnerani. Wide Cutlet selected opening/closing indices ±1400 iluaniittariaqarnerat aamma misissorpaa. Taamaattumik signed64 ports input-domain full signed64 range tamarmi support-erlugu isumaqanngilaq.

## QA

- Wide Year: 18 canonical positive + 4 bounds-negative + reset recovery; 25 markers.
- Wide Cutlet: 18 positive + 4 bounds-negative + reset recovery; 23 markers.
- Wide Month: 18 positive + 4 bounds-negative + reset recovery; 23 markers.
- Date engine C++ controls: base alignment, creation bound, target bound, address overflow, reset/flush.
- Bounds-updated Native workflows suli ingerlanneqassapput; PASS aatsaat exact HEAD/artifact logs misissorneqareerpat nalunaarutigineqassaaq.

## Killiliussat

Input bounds avataani output date naatsorsorneqassanngilaq; error fail-closed. Full signed64 domain, ASIC timing, Stage2, main, merge, release imaluunniit catalog64 approval oqaatigineqassanngillat. Stage1 OPEN/NOT_ACCEPTED; catalog64 PENDING.
