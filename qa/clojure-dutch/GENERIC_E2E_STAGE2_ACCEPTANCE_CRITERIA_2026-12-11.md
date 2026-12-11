# Generieke E2E-poort en Stage 2 — onderzoeksresultaat en meetbare acceptatiecriteria

Project-ID: `PC-BRANCH-CLOJURE-DUTCH`  
Tak: `Clojure+Nederlands`  
Datum: 2026-12-11  
Status: ontwerp- en QA-document; geen productie-, dispatcher-, budget- of beleidswijziging.

## 1. Gecontroleerde bron- en CI-identiteit

- Huidige branch-HEAD vóór dit document: `a204d0be2a23b984c68ac3dcb4e330ccb5ea10bb`.
- De enige commit tussen de geteste DISCOVERY24-v1-bron `e6cbefed912e93877db151129c2bbc8dfa052d83` en die HEAD voegde uitsluitend `qa/clojure-dutch/DISCOVERY24_V1_NATIVE_AUDIT_2026-12-11.md` toe. Productie-ingang en tests zijn ongewijzigd gebleven.
- DISCOVERY24-v1-run [48845088074](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48845088074): push, attempt 1, exact bron-SHA `e6cbefed...`, completed/success; zeven afzonderlijke Native-jobs completed/success.
- Algemene regressierun [48845087381](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48845087381): dezelfde SHA, completed/success; Native Stage 2 en Verify/Canonical Names Lock geslaagd.
- Huidige HEAD-regressierun [48854709074](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48854709074): exact `a204d0be2a23b984c68ac3dcb4e330ccb5ea10bb`, completed/success. Native: 168 tests, 272910 assertions, 0 failures, 0 errors. De aanvullende Native-diagnose bevatte 3 tests/75 assertions, eveneens 0/0. Verify/Canonical Names Lock slaagde.
- De log van run 48854709074 meldt voor de oorspronkelijke generieke E2E-test expliciet `0 bewezen / 7 geweigerd` bij `100000N`. De afzonderlijke opt-in-job `clojure-dutch-generic-e2e-feasibility` was overgeslagen; die job levert voor deze HEAD dus geen nieuw bewijs.

## 2. DISCOVERY24-v1: wat wél bewezen is

De zeven artefacten van run 48845088074 zijn afzonderlijk gedownload en lokaal gecontroleerd:
- ZIP-SHA-256 en grootte komen overeen met GitHub-artifactmetadata voor alle 7/7.
- ZIP-CRC-controle: 7/7 PASS.
- Alle interne `SHA256SUMS`-manifesten zijn geldig; geen bestandshashverschil.
- Alle `identiteit.txt`-bestanden binden het resultaat aan exact bron-SHA `e6cbefed912e93877db151129c2bbc8dfa052d83` en aan de vastgelegde productie-, test- en pinbestanden.
- Alle zeven `exit.txt`-bestanden geven `oracle_EXIT=0`; de resultaatstatus is telkens `:PASS_DISCOVERY24_V1_CASE_ONLY`.

| Geval | Positie | Route | Onafhankelijke vijf velden | Prefixkosten / routecap |
|---|---:|---|---|---:|
| `base-first` | 1 | eerste dag | [5000, 15, 1, 18, 1] | niet van toepassing |
| `base-middle` | 2122 | P2122 | [5000, 14, 90, 30, 68] | 13056276 / 13056276N |
| `base-last` | 4244 | laatste dag | [5000, 13, 218, 26, 105] | niet van toepassing |
| `previous-last` | 4126 | laatste dag | [4999, 15, 433, 32, 121] | niet van toepassing |
| `next-first` | 1 | P1 | [5001, 9, 1, 41, 1] | 0 / 5000000N |
| `shifted-plus-17` | 520 | P520-v2 | [5000, 7, 17, 27, 18] | 5218257 / 5218257N |
| `shifted-minus-23` | 3332 | P3332-v1 | [5000, 12, 480, 35, 110] | 8579804 / 8579804N |

Voor alle zeven gevallen zijn de verwachte en werkelijke vijf numerieke velden gelijk. Alle resultaten hebben `:stage2-accepted? false`, `:month-weaving-computed? false` en bouwen geen volledig maandweefwoord. De productie-ingang `kies-datum-discovery24-v1` accepteert echter uitsluitend de zeven exacte geordende invoerparen; buiten de set en bij niet-gehele invoer wordt fail-closed geweigerd. Dit is daarom een **beperkte, versiegebonden route**, geen bewijs van de algemene datumdispatcher.

### Onafhankelijke prefixbewijzen

De drie historische prefixarchieven zijn in de artefacten opnieuw aanwezig en onafhankelijk opnieuw gehasht en op ZIP-CRC gecontroleerd:
- P520, artifact 15427597263: 8686 bytes, SHA-256 `d20f9b49ab6f1b109a3fbd938a183dacdb54eaaf21a0abeb67d78e5f9f105e7d`; invoer-SHA `3c23ca964deaf3986f4a00fae711c3cb1281800902456bb132ebc700ad81259a`; oracle-SHA `b34fba84efcd44e5597309cb4ff32f01b0d623142170e2e9eed77df592deab47`.
- P2122, artifact 16382161237: 51595 bytes, SHA-256 `73a88f62c500343516b8adfa01ff29440b3df3f1ec409b13c69d030d2ffc803b`; invoer-SHA `f1c61c5f3b779e3a44ac3ed4d7f062f7635b25d6519fa8e4a67adce7b870ad05`; vijfvelden-oracle-SHA `3a7cb18d08b40ee0e1616a84731a63adee1cd18187c83a8b5a4382223bde7823`.
- P3332, artifact 16498357742: 12544 bytes, SHA-256 `7dd83af3e045ef47dba0607cad4f56de53829cb8f320de7479a1380cbf9bc3a5`; invoer-SHA `dd4c027a3bfb830e9da981519fc0d3ccac51b61d2ae46982e68d56a2570a9705`; oracle-SHA `f9f3c9f073de6f72600ccf935f5d05e6b1cea857e67f490dfa1b0188fb59a913`.

De test koppelt elk pinbewijs opnieuw aan het exacte normatieve profiel, totaal, rang, prefixdigest, maand-ID, dag-in-de-maand en vijf velden. Voor P2122 worden bovendien de vastgelegde onafhankelijke vijfveldenontbinding en decompositie-identiteit geëist; voor P3332 wordt de in-place-prefixidentiteit mee gecontroleerd. Er is geen nieuwe volledige onafhankelijke prefixberekening uitgevoerd.

### Resourcecontrole

Alle zeven artefacten rapporteren dezelfde buitenste cgroup-instellingen: `memory.max=805306368` (768 MiB), `memory.swap.max=0`, `cpu.max=200000 100000` (200%) en `pids.max=128`. Alle zeven geheugenpieken liggen onder de limiet; de hoogste is 206708736 bytes. Alle OOM-, OOM-kill- en OOM-group-killtellers zijn nul.

De drie dure routes bleven binnen hun afzonderlijke interne limieten:
- P520: 62.321.182.391 ns van 90.000.000.000 ns; heapdelta 38.418.208 van 268.435.456 bytes; 3.656.684 van 5.000.000 DP-schrijfacties; payloadbovengrens 987.726.308 van 1.000.000.000 bits.
- P2122: 142.336.452.914 ns van 300.000.000.000 ns; heapdelta 77.731.736 van 268.435.456 bytes; 9.820.613 van 11.000.000 DP-schrijfacties; payloadbovengrens 344.031.454 van 344.031.454 bits. Deze laatste maat raakt de ingestelde limiet exact; er is dus geen payloadmarge.
- P3332: 144.286.359.528 ns van 180.000.000.000 ns; heapdelta 34.018.792 van 268.435.456 bytes; 5.947.265 van 11.000.000 DP-schrijfacties; payloadbovengrens 1.311.791.198 van 1.550.000.000 bits.

Deze cijfers bewijzen alleen de genoemde drie routegevallen binnen hun eigen contracten. Ze wijzigen of vervangen de algemene grens van `5000000N` niet.

## 3. Generieke E2E-poort: feitelijke bevinding

De bestaande test `echte-end-to-end-jaargrenzen-met-budgetpoort` roept de standaardproductiefunctie `kies-bewezen-datum` aan met zoekbudget `128N` en celbudget `100000N`. De huidige HEAD-regressielog bevestigt `0 bewezen / 7 geweigerd`; de weigering is `:weaving-unrank-budget-unproven`. Dit is een correcte fail-closed-diagnose, geen numerieke differential-pass.

De bestaande analytische test berekent voor de huidige volledige-weef-bovengrens:
`N*m*(1+(m+1)*(N+1)) >= 252*3*(1+4*253) = 765828N`.
Daarom kan `100000N` zelfs de minimale voldoende bovengrens van dit **bestaande volledige-weefmodel** niet dekken. Dit bewijst niet dat een ander selectief algoritme onmogelijk is; het bewijst alleen dat de huidige 100000N-poort geen voldoende budgetcertificaat voor deze route kan leveren.

De beperkte DISCOVERY24-v1-route lost dit generieke probleem niet op:
- Zij is een exacte zeven-paren-whitelist en heeft geen fallback of algemene dispatcherintegratie.
- De gemeten P520-, P2122- en P3332-caps zijn respectievelijk 5218257N, 13056276N en 8579804N; alle drie liggen boven de bestaande algemene selectieve grens van 5000000N.
- De P1-route kost 0N, maar bewijst alleen de eerste dag van het volgende jaar.
- Een eerdere p16- of p15/p81-prefixproef is een beperkte positieproef en geen bewijs voor de zeven canonieke posities.

**Conclusie:** de beperkte route is 7/7 aanvaard binnen haar eigen exact begrensde contract. De generieke E2E-poort blijft niet bewezen; Stage 2 blijft OPEN/NOT_ACCEPTED.

## 4. Meetbare acceptatiecriteria voor Stage 2

Stage 2 mag uitsluitend worden aanvaard wanneer alle onderstaande gates op één exact geteste branch-SHA zijn aangetoond. Een groene CI-run, een beperkte route of een deelverzameling is op zichzelf onvoldoende.

### Gate A — identiteit en reproduceerbaarheid
1. Project-ID is exact `PC-BRANCH-CLOJURE-DUTCH`; branch is `Clojure+Nederlands`.
2. Native-, verify- en eventuele afzonderlijke witnessresultaten verwijzen allemaal naar dezelfde volledige 40-tekens-SHA en dezelfde run/attempt.
3. Alle vereiste jobs zijn `completed/success`; een overgeslagen vereiste job telt niet als bewijs.
4. Canonical Names Lock slaagt op dezelfde SHA. Alle artefacten bevatten project-ID, bron-SHA, run-ID en attempt.

### Gate B — volledige regressie
1. De volledige `clojure -M:test`-suite draait, inclusief Stage 1-regressies en Stage 2-tests; geen selectie van losse tests als vervanging.
2. Ruwe Native-log toont het uitgevoerde aantal tests en assertions, met exact 0 failures en 0 errors.
3. De huidige 168 tests/272910 assertions zijn een geverifieerde baseline, geen onveranderlijke toekomstige telling. Nieuwe tests mogen de telling verhogen; niet-uitgevoerde of overgeslagen vereiste tests mogen niet als geslaagd worden gerapporteerd.

### Gate C — generieke canonieke E2E-differential
1. De zeven canonieke invoerparen uit de bestaande Stage 2-specificatie worden elk precies eenmaal door de **algemene productie-ingang/dispatcher** verwerkt; niet door een functie die de zeven exacte paren als whitelist bevat.
2. Resultaat: exact 7/7 bewezen, 0/7 geweigerd en 0 onverwachte fouten. De oude `100000N`-weigering mag niet worden herlabeld als succes.
3. Voor elk geval zijn alle vijf numerieke datumvelden exact gelijk aan een onafhankelijke normatieve oracle. Voor binnenposities moeten ook de maand-ID, dag-in-de-maand en relevante lexicografische prefix/rangidentiteit onafhankelijk overeenkomen.
4. Het referentiepad gebruikt geen productie-`tel-rest`, `prefix-op-rang`, productiecaches of dezelfde productie-kostenteller. De onafhankelijke kleine-familietests dekken volledige legale woorden en ten minste rang 1, midden, totaal en overgangsgrenzen.
5. Als het selectieve pad wordt gebruikt: `:date-proof-scope :bounded-prefix-only`, `:month-weaving-computed? false`, geen `:month-weaving`-sleutel en geen volledige maandweving in geheugen.
6. Geen hardgecodeerde vijfveldenuitvoer, exacte-datum-whitelist, stille fallback of resultaat uit een oud artefact in plaats van een nieuwe productieaanroep.

### Gate D — budget en weigeringen
1. Zoekbudget blijft exact `128N`.
2. De algemene selectieve prefixgrens blijft exact `5000000N`. Elk van de zeven gevallen moet onder of gelijk aan die cumulatieve bovengrens worden bewezen. De drie routecaps boven 5000000N tellen niet als naleving van deze algemene grens.
3. Een grensproef op de exacte vereiste kosten slaagt; een proef met `kosten-1N` weigert vóórdat datumvelden of een gedeeltelijk resultaat worden uitgegeven.
4. Niet-gehele invoer, niet-ondersteunde invoer, ongeldige rang/profiel en onvoldoende budget worden met de vastgelegde foutcodes fail-closed geweigerd; er is geen fallback.
5. De oude `100000N`-poort blijft ongewijzigd totdat afzonderlijk bewijs en, indien nodig, een expliciet eigenaarsbesluit een andere contractgrens rechtvaardigen. Een wijziging van die grens is geen routinefix.

### Gate E — resource- en artefactintegriteit
1. Behoud de vastgelegde buitenste limieten: 768 MiB cgroup, geen swap, CPU 200%, maximaal 128 taken en JVM-heap 512 MiB.
2. Per route worden de bestaande wall-time-, heapdelta-, DP-write-, scalar-, bit-work-, payload- en woordlimieten vóór of tijdens het werk gecontroleerd. Geen overschrijding, OOM of onbegrensde fallback.
3. De artefacten worden echt gedownload; ZIP-CRC, totale SHA-256, interne manifesten en hashes van invoer/oracle worden onafhankelijk opnieuw gecontroleerd.
4. Alle zeven resultaten zijn uniek, aan de exacte SHA gekoppeld en bevatten de werkelijke invoer, route, verwachte/werkelijke vijf velden, kosten, telemetry en exitcode.

### Gate F — formele faseacceptatie
1. Gates A–E zijn allemaal PASS op dezelfde SHA.
2. Een afzonderlijk acceptatierecord vermeldt de volledige bewijsset en zet `:stage2-accepted? true` pas na deze controles.
3. Een 7/7 beperkte whitelist-route, een 1/7 prefixproef, een 0/7 fail-closed-run of alleen een groene Native-suite is geen Stage 2-acceptatie.
4. Geen wijziging van standaarddispatcher, algemene budgetten, main, merge of publicatie zonder de daarvoor vereiste expliciete toestemming.

## 5. Beslisgrenzen en volgende technische stap

- De bestaande waarden `100000N`, `128N` en `5000000N` blijven ongewijzigd.
- Er is geen reden om de geslaagde runs opnieuw te starten. De oude algemene feasibility-witnessjob werd overgeslagen en de oorspronkelijke generieke test blijft 0/7; dezelfde opt-in-proef zonder nieuwe gegevens herhalen levert geen nieuw bewijs.
- De eerstvolgende technische analyse is een afzonderlijke kostenontbinding van de generieke binnenpositie P520: de beperkte route meet 5218257N, dus 218257N boven het algemene plafond. Zoek eerst naar een aantoonbare algoritmische reductie van die exacte cumulatieve kosten, zonder de grens te verhogen. Pas na een onafhankelijke kostenraming volgt hoogstens één gerichte Native-proef.
- Daarna kunnen P3332 en P2122 afzonderlijk worden beoordeeld; hun gemeten overschrijdingen zijn groter. Geen van deze resultaten mag uit de beperkte whitelist naar de algemene dispatcher worden overgenomen zonder nieuwe algemene-route-aanroep en onafhankelijke differential.
- Als een algemene route de bestaande grens aantoonbaar niet kan halen, leg dan de concrete technische keuze en de numerieke gevolgen voor aan de projecteigenaar. Tot een expliciet besluit blijft de bestaande contractgrens gelden.

Geen productiecode, standaarddispatcher, budget, main-branch, merge of publicatie is door dit document gewijzigd.
