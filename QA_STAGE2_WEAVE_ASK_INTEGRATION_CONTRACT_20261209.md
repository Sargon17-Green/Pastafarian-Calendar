# Stage 2 — Integrado di weaving per la reala ASK

Projekto: PC-BRANCH-LOGO-IDO (Logo+Ido)  
Brancho: `qa/logo-ido-stage2-final-date-audit-20261205`  
Skopo: QA izolita; nur post la aceptita Weave-unrank subpordego.

## Normativa selekto

La Appendix-A normativa proceduro `nr.choose.weaving` en `test/normative_reference.logo` vokas `nr.ask :structureSauce 4 32`. Do la korekta produktala selekto esas `ASK(4,32)` (queriedId=4, seal=32).

La checkpoint-mencio `ASK(3,32)` ne konkordas kun la normativa proceduro. La selektili 3,30 e 3,31 apartenas a month-count e month-lengths; 4,32 apartenas a weaving. Ca kontrato sequas la normativa fonto, sen chanjar ol.

## Eniro, ekiro e oraklo

Eniro:
- reala `SAUCE_ONLY` kontexto produktita per la Year-5000 ankro;
- la month-lengths vektoro produktita per la ja kontrolita QA wrapper di ASK(3,31);
- la BI-aritmetiko e la CHOOSE.RANK QA kandidati kun precizaj blob-seruri.

La wrapper `qa.wx.choose.weaving(ctx,lengths)` devas retornar `[stream,N,rank,weave]` od `[]`.

- `stream` devas esar exakte la rezulto di `monster.stage02.ask(ctx,4,32)`.
- `N` devas esar la exakta nombro di validi weaving-vorti por `lengths`.
- `rank` devas esar la rezulto di la QA CHOOSE.RANK dispatcher sur `stream,N`.
- `weave` devas esar la lexikografiala unrank-vorto por `rank`, kun omna etiketo uzata exakte segun sua month-length.
- La retro-rango `qa.wx.rank(lengths,weave)` devas egalar `rank`.

La independanta oraklo komparas la ASK-stream kun `nr.ask(oracleSauce,4,32)`, la CHOOSE.RANK kun `nr.choose.rank`, e la tota nombro/unrank kun la aparta JavaScript BigInt residual-DP. Ol kontrolas anke la longeco, la nombro di omna etiketo, la ordino di unesma e lasta apari, e la retro-rango.

## Limiti e acepto

- UCBLogo 6.2.5, upstream SHA `a0215433f07384e4c42fe247525867f11e6f32f7`.
- Virtuala memor-limito: 2 GiB.
- Unu Native exekuto, timeout 2400 sekundi; nula relancho sur la sama SHA.
- Raw host/Native/resource logi, exit-kod, fonto-blob-listo e kompleta SHA256-manifesto.
- PASS nur se omna stream-, count-, rank-, unrank-, strukturo- e roundtrip-kontroli konkordas.

Ca subpordego ne aceptas nomi, cutlet materialization, la quineta Appendix-A dato, Stage 2, production source, kanonika brancho, merge od publikigo.
