# DISCOVERY24-v1 — onafhankelijke Native-audit (2026-12-11)

## Besluit

**Beperkte routebeoordeling: PASS voor exact de zeven vastgelegde gevallen.**  
Dit is geen algemene datum-API-acceptatie en geen acceptatie van fase 2. `Stage 2` blijft `OPEN`; in alle zeven resultaatbestanden staat `:stage2-accepted? false`.

De audit is uitgevoerd op de geteste branch-head `e6cbefed912e93877db151129c2bbc8dfa052d83`, run `48845088074`, poging 1. De branch `Clojure+Nederlands` en de run-head verwezen beide naar exact deze SHA. De run was `completed/success`, gestart door één push.

## Zeven Native-resultaten

Alle zeven afzonderlijke jobs zijn `completed/success`; iedere job eindigde met `oracle_EXIT=0` en `PASS_DISCOVERY24_V1_CASE_ONLY`. De vijf verwachte datumvelden uit de onafhankelijke normatieve berekening zijn in elk geval gelijk aan de vijf werkelijk berekende velden.

| Geval | Berekening | Doel | Jaar / positie | Route | Verwachte = werkelijke velden | Cap / gefactureerd |
|---|---:|---:|---:|---|---|---:|
| base-first | -15055671 | -15057702 | 5000 / 1 | eerste | [5000, 15, 1, 18, 1] | — |
| base-middle | -15055671 | -15055581 | 5000 / 2122 | P2122-v1 | [5000, 14, 90, 30, 68] | 13056276 / 13056276 |
| base-last | -15055671 | -15053459 | 5000 / 4244 | laatste | [5000, 13, 218, 26, 105] | — |
| previous-last | -15055671 | -15057703 | 4999 / 4126 | laatste | [4999, 15, 433, 32, 121] | — |
| next-first | -15055671 | -15053458 | 5001 / 1 | P1 | [5001, 9, 1, 41, 1] | 5000000 / 0 |
| shifted-plus-17 | -15055654 | -15055654 | 5000 / 520 | P520-v2 | [5000, 7, 17, 27, 18] | 5218257 / 5218257 |
| shifted-minus-23 | -15055694 | -15055694 | 5000 / 3332 | P3332-v1 | [5000, 12, 480, 35, 110] | 8579804 / 8579804 |

De productie-ingang bevat uitsluitend deze zeven exacte paren. Niet-gehele invoer wordt geweigerd; twee expliciete paren buiten de toegestane set worden met `:discovery24-v1-case-not-supported` geweigerd. Er is geen terugvalroute of door de aanroeper instelbaar budget.

De tests controleren ook dat de uitkomst precies vijf gehele velden bevat, dat jaar, poortgrenzen en positie overeenkomen, dat het juiste bewijsbereik is gerapporteerd, dat `:month-weaving-computed? false` geldt en dat de sleutel `:month-weaving` ontbreekt. De P1-uitkomst heeft prefix `[1N]`, positie 1 en kosten 0N.

## Artefactintegriteit

Alle zeven artefacten zijn opnieuw gedownload. Voor ieder artefact zijn de SHA-256 van het ZIP-bestand vergeleken met de GitHub-artefactmetadata, de ZIP-CRC gecontroleerd en alle regels uit het interne `SHA256SUMS`-manifest opnieuw berekend. Alle controles slaagden. De identiteitbestanden noemen de juiste project-ID en de geteste SHA.

| Geval | Job-ID | Artefact-ID | Bytes | SHA-256 |
|---|---:|---:|---:|---|
| base-first | 150195171807 | 16556150755 | 3055 | `3818dd849d34eb574bb20cb34e2831793b52c6328714f73e034d0f3cba72ab5f` |
| base-middle | 150195171797 | 16556430652 | 59417 | `0bd69a76437fd7f9e76f6c0b6a2dc65d9a580c1febb5d0ac757e820cd6b44da4` |
| base-last | 150195171714 | 16555486622 | 3067 | `0ab21cb910cdaa9c02286757881a9fd3639c7c20f0380a11ecb429a3f1cdbd21` |
| previous-last | 150195171256 | 16556145918 | 3071 | `b9376790e0c4e1d8703509f4373724fd863afa26c4bc69ad32c683a7204220db` |
| next-first | 150195171955 | 16556535272 | 3103 | `60520047b83bdc66292785abd3c985e3852bcdf579a15d65bb2403c2dba03e58` |
| shifted-plus-17 | 150195172085 | 16554964975 | 19043 | `674917681be13dbbf8c21835806134ce25898f55f8c65388773bbac29c288db5` |
| shifted-minus-23 | 150195172054 | 16556216567 | 26542 | `893830e6a21625e6a067860a40776bafc4900208e01087460eec4e6371adc706` |

## Onafhankelijke prefixbewijzen

De drie binnenposities gebruiken uitsluitend de reeds vastgelegde onafhankelijke historische prefixarchieven. Ze zijn opnieuw gedownload; hun SHA-256 en ZIP-CRC zijn gecontroleerd. De exacte invoer- en bewijsbestanden zijn met de vastgezette hashes vergeleken.

| Route | Historisch artefact | Bytes | ZIP-SHA-256 | Invoer-SHA-256 | Bewijs-SHA-256 |
|---|---:|---:|---|---|---|
| P520-v2 | 15427597263 | 8686 | `d20f9b49ab6f1b109a3fbd938a183dacdb54eaaf21a0abeb67d78e5f9f105e7d` | `3c23ca964deaf3986f4a00fae711c3cb1281800902456bb132ebc700ad81259a` | `b34fba84efcd44e5597309cb4ff32f01b0d623142170e2e9eed77df592deab47` |
| P2122-v1 | 16382161237 | 51595 | `73a88f62c500343516b8adfa01ff29440b3df3f1ec409b13c69d030d2ffc803b` | `f1c61c5f3b779e3a44ac3ed4d7f062f7635b25d6519fa8e4a67adce7b870ad05` | `3a7cb18d08b40ee0e1616a84731a63adee1cd18187c83a8b5a4382223bde7823` |
| P3332-v1 | 16498357742 | 12544 | `7dd83af3e045ef47dba0607cad4f56de53829cb8f320de7479a1380cbf9bc3a5` | `dd4c027a3bfb830e9da981519fc0d3ccac51b61d2ae46982e68d56a2570a9705` | `f9f3c9f073de6f72600ccf935f5d05e6b1cea857e67f490dfa1b0188fb59a913` |

De testorakelcontrole koppelt profielhash, onafhankelijke totale telling, ranghash, prefixhash, maand-ID, dag-in-de-maand en de vijf velden aan hetzelfde geval. Voor P2122 zijn bovendien `:five-field-oracle? true` en `:independent-decompositions-match? true` vereist. Voor P3332 wordt de prefixhash ook aan het vastgelegde in-place-bewijs gekoppeld. Er is bij deze audit geen nieuwe volledige onafhankelijke prefixdecompositie berekend; de historische bewijzen zijn hergebruikt en opnieuw geverifieerd.

## Resourcegrenzen

Alle zeven jobs bevestigen dezelfde cgroup-grenzen: `memory.max=805306368` bytes (768 MiB), `memory.swap.max=0`, `cpu.max=200000 100000` (200%) en `pids.max=128`. Alle OOM-killtellers zijn nul. De gemeten cgroup-geheugenpieken:

| Geval | Piek bytes |
|---|---:|
| base-first | 111820800 |
| base-middle | 206372864 |
| base-last | 115224576 |
| previous-last | 106278912 |
| next-first | 206708736 |
| shifted-plus-17 | 149213184 |
| shifted-minus-23 | 157040640 |

De drie begrensde prefixroutes bleven ook binnen hun interne volledige-aanroepgrenzen:

| Route | Verstreken ns / limiet ns | Heapdelta bytes / limiet | DP-schrijfacties / limiet | Payload-bovengrens bits / limiet |
|---|---:|---:|---:|---:|
| P2122 | 142336452914 / 300000000000 | 77731736 / 268435456 | 9820613 / 11000000 | 344031454 / 344031454 |
| P520 | 62321182391 / 90000000000 | 38418208 / 268435456 | 3656684 / 5000000 | 987726308 / 1000000000 |
| P3332 | 144286359528 / 180000000000 | 34018792 / 268435456 | 5947265 / 11000000 | 1311791198 / 1550000000 |

Ook de gemeten scalaire bewerkingen en bit-work bleven onder hun respectieve vastgelegde grenzen. De verzamelaanvragen waren nul. De payload-bovengrens van P2122 bereikte de limiet exact, maar overschreed haar niet.

## Algemene regressie en Names Lock

Run [48845087381](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48845087381) is op dezelfde SHA voltooid met `success`.

- Native Stage 2-regressie, job 150195168694: `success`; 168 tests, 272910 beweringen, 0 fouten en 0 uitzonderingen.
- Verify, job 150195169111: `success`; stap **Verify canonical names lock**: `success`.
- De afzonderlijke generic-E2E-feasibility-job 150195171906 en dertien andere aanvullende witness-/probejobs zijn overgeslagen. Ze tellen niet als PASS of als bewijs van algemene E2E-acceptatie.

De regressie bevestigt dus de bestaande Stage 2-suite en Names Lock, maar niet de volledige generieke E2E-poort.

## Bron- en scopecontrole

De vergelijking van basiscommit `c463cd6c657240e030177c928b5f6777800d320e` met de geteste SHA toont twee commits vooruit, nul achteruit en precies vijf toegevoegde bestanden: de nieuwe route, de test, de routebeschrijving, de oracle-pins en de workflow. Er zijn geen bestaande bestanden verwijderd of gewijzigd. De standaarddispatcher, bestaande datumprojectie, budgetten en bestaande opt-ins zijn niet aangepast.

De test en workflow pinnen de bron, test, oracle-pins en onafhankelijke normatieve oracle. De Native-resultaten zijn beperkt tot de nieuwe expliciete route; ze wijzigen geen algemene productie-ingang.

## Afbakening en vervolg

De route is uitsluitend bewezen voor de zeven exacte paren in de tabel. Dit bewijs mag niet worden veralgemeniseerd naar willekeurige dagen, de standaarddispatcher of de volledige kalenderweving.

De oorspronkelijke generieke E2E-poort met 100000N blijft afzonderlijk en is niet door deze run geaccepteerd. De eerder vastgelegde analytische ondergrens 765828N blijft hoger dan die oude 100000N-grens. De overgeslagen generic-E2E-job levert geen bewijs.

**Status:** DISCOVERY24-v1 beperkte routebeoordeling PASS; Stage 2 OPEN / NOT_ACCEPTED; geen main, merge of publicatie.

**NEXT:** onderzoek afzonderlijk de generieke E2E-poort en formuleer meetbare Stage 2-acceptatiecriteria. Houd de bestaande dispatcher en budgetten ongewijzigd totdat daarvoor afzonderlijk bewijs en, indien nodig, een expliciet eigenaarsbesluit bestaan. Herstart geen van de reeds geslaagde jobs op dezelfde SHA.
