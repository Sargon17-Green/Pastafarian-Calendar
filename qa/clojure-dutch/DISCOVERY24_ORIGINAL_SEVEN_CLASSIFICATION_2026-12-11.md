# DISCOVERY24 — classificatie van de oorspronkelijke zeven gevallen

Datum: 2026-12-11  
Project: PC-BRANCH-CLOJURE-DUTCH  
Branch: Clojure+Nederlands  
Bron-HEAD bij aanvang: d668d77ce23cde1c0b5ad4fa2d9907515439398c

## 1. Identiteit en oorspronkelijke canonieke set

Het oorspronkelijke zevengevallen-archief is opnieuw opgehaald en gecontroleerd:
- Artifact 14697129391, afkomstig uit run 44877197819.
- ZIP: 34.016 bytes; SHA-256 d02e29e5b61286d76b946da75bdb19c7b1af5532978e934b5a6400304f0f0a47; CRC 1/1.
- Het EDN-bestand bevat exact zeven gevallen. Alle zeven registreerden in die oorspronkelijke generieke proef een weigering met budget 100000N en code :weaving-unrank-budget-unproven. Het archief zelf registreerde 0/7 onafhankelijke vijfveldsgelijkheden.

## 2. Classificatie met later, afzonderlijk bewijs

| Geval | Jaar | Berekeningsdag | Doeldag | Positie | Afzonderlijk bewijs |
|---|---:|---:|---:|---:|---|
| base-first | 5000 | -15055671 | -15057702 | 1 | DIAG03; echte eerste-dag-route |
| base-middle | 5000 | -15055671 | -15055581 | 2122 | P2122 v1; begrensde Native-opt-in |
| base-last | 5000 | -15055671 | -15053459 | 4244 | DIAG04; echte laatste-dag-route |
| previous-last | 4999 | -15055671 | -15057703 | 4126 | DIAG04; echte laatste-dag-route |
| next-first | 5001 | -15055671 | -15053458 | 1 | afzonderlijke volgendejaars-P1-opt-in |
| shifted-plus-17 | 5000 | -15055654 | -15055654 | 520 | P520 v2; begrensde Native-opt-in |
| shifted-minus-23 | 5000 | -15055694 | -15055694 | 3332 | P3332 v1; begrensde Native-opt-in |

### 2.1 Eerste en laatste dag

- DIAG03: run 41776373647, SHA 608a1dbbb410cc244c798195aff34c58fe4a6b59. Verify en Native Stage 2-job completed SUCCESS; 112 tests, 42.778 assertions, 0 failures en 0 errors. De log bevat drie echte eerste-dagvergelijkingen met gelijkheid true, waaronder base-first.
- DIAG04: run 41790902114, SHA 7331866caf75736ed9ff1e2a82b02cf2b5ffb279. Verify en Native Stage 2-job completed SUCCESS; 114 tests, 42.837 assertions, 0 failures en 0 errors. De log bevat vijf echte jaar-eindevergelijkingen, waaronder 4999 (previous-last) en 5000 (base-last).
- Deze resultaten bewijzen uitsluitend de betreffende eerste-/laatste-dag-routes; ze bewijzen geen algemene binnenjaarse rangselectie.

### 2.2 Volgendejaars-P1

- Run 44905247464, SHA 8163aca2737ec2ef852b46515aec6cacb6d1f33f; de witness-job en verify completed SUCCESS.
- Artifact 14707254448: 610 bytes; SHA-256 5ccefd2e065dc8a3f3c634129d4fbf6a34fdb732f7d69a9b53f41851834de3d7; CRC 1/1.
- Onafhankelijke vijf velden: [5001, 9, 1, 41, 1]; maandprefix [1]; gemelde prefixcellen 0N. De witness vermeldt uitdrukkelijk stage2-accepted? false en legacy-generic-e2e-proven 0.

### 2.3 P2122 v1 — base-middle

- Run 48500068586, actuele bron-SHA d668d77ce23cde1c0b5ad4fa2d9907515439398c. Verify en P2122 Native-job completed SUCCESS; de P2122-log meldt PASS_CANONICAL_P2122_V1_ONLY.
- Artifact 16382161237: 51.595 bytes; SHA-256 73a88f62c500343516b8adfa01ff29440b3df3f1ec409b13c69d030d2ffc803b; CRC 25/25.
- Onafhankelijke vijf velden: [5000, 14, 90, 30, 68]. Exacte prefixkosten 13.056.276N; prefix-SHA-256 7d6f42ab49adcad39e8c24405d2e5c2ed01bbd03d4dfe5dcd136cd8916b4b243.
- Cap-minus-één 13.056.275N weigert op positie 2122; de bestaande 5.000.000N-grens weigert al op positie 19. Native-telemetrie: 9.820.613 DP-celwrites, 199,304 ms gemeten rekentijd en 92.186.200 bytes heapdelta. De twee onafhankelijke prefixdecomposities stemmen overeen.
- De run rapporteert stage2 :OPEN en stage2-accepted? false.

### 2.4 P520 v2 — shifted-plus-17

- Run 46521115920, SHA 1c9fefa38e6c7cd8dc796fc9d5aadf22d320b59a. Verify, P520 v2 Native en Stage 2-regressiejob completed SUCCESS; de Native-log meldt PASS_CANONICAL_P520_V2_ONLY.
- Artifact 15427597263: 8.686 bytes; SHA-256 d20f9b49ab6f1b109a3fbd938a183dacdb54eaaf21a0abeb67d78e5f9f105e7d; CRC 3/3.
- Onafhankelijke vijf velden: [5000, 7, 17, 27, 18]. Prefixkosten 5.218.257N; cap-minus-één weigert exact; de 5.000.000N-grens weigert bij positie 82. Native-telemetrie: 3.656.684 DP-celwrites, circa 81,8 s en 49.492.144 bytes heapdelta.
- Dit is een historische acceptatie op de genoemde SHA, geen algemene Stage 2-acceptatie.

### 2.5 P3332 v1 — shifted-minus-23

- Run 47277445526, SHA a501820f78731616792ae86554b27b841813af2d. Verify, P3332 v1 Native en Stage 2-regressiejob completed SUCCESS; de Native-log meldt PASS_CANONICAL_P3332_V1_ONLY.
- Artifact 15813418720: 12.537 bytes; SHA-256 b30fef276b45b574126d920ba4a0177b1e77a5adc4f601bb6945fff7bc37b2f4; CRC 3/3.
- Onafhankelijke vijf velden: [5000, 12, 480, 35, 110]. Prefixkosten 8.579.804N; cap-minus-één weigert exact. De oude 5.000.000N-grens weigert op positie 28, waar 5.020.237N vereist is. De onafhankelijke gap-convolution- en insertion-oracles stemmen overeen.
- Native-telemetrie: 5.947.265 DP-celwrites, circa 137,8 s en 188.067.816 bytes heapdelta.
- Dit is een historische acceptatie op de genoemde SHA, geen algemene Stage 2-acceptatie.

## 3. Huidige bron versus historische Native-bronnen

Huidige HEAD bij deze audit: d668d77ce23cde1c0b5ad4fa2d9907515439398c.

| Bestand | Huidige blob | P3332-acceptatie | P520-acceptatie |
|---|---|---|---|
| src/pastafari/alternatieve_prefix.clj | cfa11a3a1144cdcbc7b001b1a2c99bda02558c21 | 31c6473e8a3d0395a19a49a127f02f9c4498ced5 | 8829e08621b7dc12024d2c5817f009bf2f950667 |
| src/pastafari/alternatieve_datumprojectie.clj | 812970b9b03699b52ce87a05e0de666bb62b0513 | 4600c942ca61c1751eb7e33d9075ba3bddc7ee45 | a085bd0b653eef3bb3f341b5bb115b23ea2033de |
| src/pastafari/maandweving.clj | fe96d4e6f1ca350377de41d1dceefc384e77c198 | identiek | identiek |
| src/pastafari/maandrang.clj | 62f304dc013a9a9f70475bb0d34f186838b27318 | identiek | identiek |

De P3332-test en -oracle zijn op de huidige HEAD blob-identiek aan de geaccepteerde P3332-SHA. Hetzelfde geldt voor de P520-test en -oracle ten opzichte van de P520-acceptatie.

De gedeelde productie-prefixbron is echter gewijzigd na beide historische acceptaties:
- P2122 voegde een afzonderlijke suffix-DP, admission-contract en cache toe.
- De gemeenschappelijke binomiale cache-sleutel veranderde van een P3332-specifieke sleutel naar een contractgetagde sleutel. De berekende waarde blijft dezelfde, maar P3332 gebruikt deze helper daadwerkelijk; daarom is een exacte P3332-herbevestiging op de huidige bron gerechtvaardigd.
- De P2122-specifieke tail-factor wordt alleen voor contract :canonical-p2122-v1 gekozen. P3332 en P520 blijven de bestaande tail-factor gebruiken.
- De bestaande P3332- en P520-test-/oraclebestanden zijn niet gewijzigd. De P520-contracttak behoudt zijn cap 5.218.257N; er is in de P2122-wijziging geen P520-specifieke routewijziging gevonden. De historische P520-acceptatie blijft wel aan haar oorspronkelijke SHA gebonden.

## 4. Algemene E2E-acceptatie blijft open

De afzonderlijke zeven bewijzen mogen niet worden samengevoegd tot een algemene PASS. De oorspronkelijke generieke datumroute rapporteerde in de volledige Native Stage 2-run 47277445526 op SHA a501820f78731616792ae86554b27b841813af2d nog steeds 0 bewezen / 7 geweigerd bij 100000N. De run was groen als diagnostische suite, maar niet als DISCOVERY24-acceptatie.

De huidige P2122-run sloeg de algemene Stage 2-job over en rapporteerde expliciet stage2 :OPEN. Er is dus geen huidige-HEAD algemene 7/7-acceptatie.

## 5. Eerstvolgende begrensde gate: P3332-herbevestiging op actuele bron

Reden: de historische P3332-acceptatie gebruikt een oudere blob van de gedeelde productie-prefixbron; de gewijzigde cache-sleutel raakt het P3332-pad. Een herbevestiging op een nieuwe SHA is daarom gerechtvaardigd. P520 wordt niet blind herhaald: de P520-test en -oracle zijn ongewijzigd en de P2122-wijzigingen introduceren geen P520-specifieke route.

Meetbaar contract voor één P3332 v1-proef:
- Invoer: berekeningsdag = doeldag = -15055694N; jaar 5000; open/sluitgrenzen -15059026N en -15055326N; 41 maanden; 3700 jaardagen; positie 3332; zoekbudget 128N; bestaand prefixplafond exact 8.579.804N.
- Vastgelegde input-identiteit: profiel-SHA-256 b290832a92b40ad3233d5c13d7ea73b8e891d22a5a98c7d756d3febe29df35c9; rang-SHA-256 cbae80b00460b3032e1ecb803ed6310750fded100208a6440977cd802c51c819.
- Onafhankelijke oracle: de bestaande Python gap-convolution-oracle plus de onafhankelijke in-place insertion-oracle; daarnaast de normatieve vijfveldencompositie. Geen productie tel-rest/prefix-op-rang in de oracle en geen volledige maandweving.
- Verwachte uitvoer uit de historische normatieve bron: prefix-SHA-256 1ac0ecade1ffc8a722df5307ecf4836bd3a511db60aca4678035c31148d02d37; maand-ID 17; dag-in-maand 110; vijf velden [5000, 12, 480, 35, 110]; kosten exact 8.579.804N.
- Negatieve poort: 8.579.803N moet op positie 3332 weigeren; de bestaande 5.000.000N-grens moet de bekende weigering bij positie 28 behouden. Geen fallback of verruiming.
- Resourcepoorten ongewijzigd: 180 s wandtijd, 256 MiB heapdelta, 11.000.000 DP-celwrites, 5.600.000.000.000 scalaire operaties, 8,2e23 bitwerk en 1.550.000.000 payload-bits.
- Acceptatie uitsluitend bij exacte SHA-identiteit, verify en P3332 Native completed SUCCESS, beide onafhankelijke oracles gelijk, exacte vijfvelden, exacte cap/minus-één-refusal, ruwe telemetrie en een controleerbaar artefact met SHA/CRC. Dit is alleen P3332 LIMITED ACCEPTED op de nieuwe SHA, nooit algemene Stage 2-acceptatie.

De bestaande workflow start bij de marker [p3332-v1-pilot] zowel de P3332-pilot als de algemene Native Stage 2-regressiejob; de laatste is begrensd op 25 minuten en bevat de actuele 0/7-generieke controle. Er wordt één push gebruikt en geen dubbele dispatch uitgevoerd.

Geen budgetverhoging, beleidswijziging, publieke API-wijziging, merge naar main of publicatie. DISCOVERY24 en Stage 2 blijven OPEN totdat hun afzonderlijke volledige acceptatiecriteria zijn aangetoond.
