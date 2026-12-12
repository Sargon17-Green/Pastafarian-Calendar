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
La Native-driver devas uzar `qa/logo_weave_dual_backward_candidate.logo` e la `crt-cache.logo` de la precize verifikita 749-aserta artifakto. La 24-a Native-aserto postulas almenaŭ un cache-hito por la fiksita ankro; la reala nombro devas aparar en `WX_ASK_CRT_CACHE_HITS`. Nula alia stato povas esar anstataŭigita per hardkodita nombro.

La independanta oraklo komparas la ASK-stream kun `nr.ask(oracleSauce,4,32)`, la CHOOSE.RANK kun `nr.choose.rank`, e la tota nombro/unrank kun la aparta JavaScript BigInt residual-DP. Ol kontrolas anke la longeco, la nombro di omna etiketo, la ordino di unesma e lasta apari, e la retro-rango.

## Antecedanta Weave-unrank subpordego (2026-12-11)

La runo `48402998698` ye SHA `ff84895582d41ef0bc5668feff13396f97fbeeaa` ne pasis: la Native-exekuto atingis la 2400-sekunda timeout dum COUNT, post nur la unuaj kvin `WX_DUAL_LAYER` markoj; la exit-kodo estis 124. Ol ne esas PASS e ne esas uzata kom antecedanta rezulto.

La nova subpordego pasis ye SHA `c1b7a18e5bc2730f455efe26c481498d1809bdc2`, run `48868773226`, job `150279242859`, artifact `16567086138`. La ZIP havis 284174 byte e SHA-256 `6db22ea8a28ac7c71148bce90fce364c59d1230b054caeb7a01e872e12a58ad6`; ZIP-CRC, la supra manifest e la internaj `crt/` e `multipliko/` manifesti pasis. Native: 749/749, exit 0, `WX_NATIVE_PASIS`, 7 cache-hiti, 16.12 s muro-tempo, RSS 12468 KiB. UCBLogo-SHA: `a0215433f07384e4c42fe247525867f11e6f32f7`.

La ASK-workflow importas nur tiun artifakton post kontrolo di run, branch, source-SHA, digest, CRC e manifest; ol ne reuzas la timeout-artifakto.

## Korekto di la Native-driver-wrapper (2026-12-12)

La unua ASK-runo `48904709486` / job `150404501062` ne exekutis la test-kodon. La generita `driver.logo` havis superflua fina citilo en la unesma `load`-komando por `bi-optimized.logo`; UCBLogo do serchis dosiero kun citilo en lua nomo. La logu enhavas nur `I can't open file ...bi-optimized.logo"` e la normala ferm-mesajo; nula `WX_ASK_*` marko, nula aserto, nula Native PASS. La Native-exit 0 ne esas test-rezulto. La workflow korektas la komando-formo, kontrolas la unesma linio ante exekuto, e relansas nur la ASK-integration sur nova SHA.

## Limiti e acepto

- UCBLogo 6.2.5, upstream SHA `a0215433f07384e4c42fe247525867f11e6f32f7`.
- Virtuala memor-limito: 2 GiB.
- Unu Native exekuto, timeout 2400 sekundi; nula relancho sur la sama SHA.
- 24 Native-aserti, inkluzante la uzado di la verifikita ankro-cache.
- Raw host/Native/resource logi, exit-kod, fonto-blob-listo e kompleta SHA256-manifesto.
- PASS nur se omna stream-, count-, rank-, unrank-, strukturo-, cache- e roundtrip-kontroli konkordas.

Ca subpordego ne aceptas nomi, cutlet materialization, la quineta Appendix-A dato, Stage 2, production source, kanonika brancho, merge od publikigo.
