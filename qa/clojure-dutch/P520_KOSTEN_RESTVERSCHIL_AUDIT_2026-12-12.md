# P520 — exacte kostenontbinding en restverschilproef (2026-12-12)

Project-ID: PC-BRANCH-CLOJURE-DUTCH. Tak: Clojure+Nederlands.
Basis d55a0e871e3dda51f2473ddf6f0001034bf7a1bd, boom 55f0463e171027f0366f443571c3ed665389ca4c.
Uitsluitend lokaal Python-model en documentatie; geen nieuwe Native-, CI- of productieacceptatie.

## Bronnen en identiteit

Actuele HEAD en de bestaande acceptatiecriteria zijn gecontroleerd. Run 48854709074 poging 1 op a204d0be2a23b984c68ac3dcb4e330ccb5ea10bb: Native-job 150229218648 en verify-job 150229219066 voltooid/geslaagd; ruwe log 168 tests/272910 beweringen, 0/0 en aanvullende 3/75, 0/0. Generieke feasibility-job overgeslagen. De eerdere beperkte 7/7-route en generieke 0/7 blijven afzonderlijk.

Bronpinnen: src/pastafari/alternatieve_prefix.clj 67d453a73fb6156f77d4d331269b7757d4b7e04e; src/pastafari/maandrang.clj 62f304dc013a9a9f70475bb0d34f186838b27318. Beide boeken een afzonderlijke NEW-groep wanneer alle actieve blokken zijn overgeslagen.

Artefact 15427597263 van run 46521115920 opnieuw gedownload: 8686 bytes; SHA256 d20f9b49ab6f1b109a3fbd938a183dacdb54eaaf21a0abeb67d78e5f9f105e7d; CRC 3/3. Historische SHA 1c9fefa38e6c7cd8dc796fc9d5aadf22d320b59a is invoerbewijs, niet actuele HEAD. Invoer-SHA256 3c23ca964deaf3986f4a00fae711c3cb1281800902456bb132ebc700ad81259a; oracle-SHA256 b34fba84efcd44e5597309cb4ff32f01b0d623142170e2e9eed77df592deab47. Profiel 33 maanden/3569 dagen, rangdigest a5ee76ac92a58289a3c518c7939ff0e50846db4260718778552b34e7f942fcd4. Prefix van 519 uit de minus-een-weigering plus maand 10 uit het succesbewijs geeft de vastgelegde SHA256 65c683810ee69f740e38334bbc67969d4ac429bc7d7943646a2a02aa14d8ae0b; maand-ID 10, dag 18.

## Uitgevoerde lokale QA

Voer eerst p520_kosten_replay.py uit met het ZIP-pad; alleen na exit 0 de proef p520_restverschil_qa.py met hetzelfde ZIP-pad. Beide lokaal uitgevoerd met exit 0. De tweede proef draaide onder RLIMIT_AS 768 MiB, CPU 85 s, buitenste timeout 100 s en DP-teller maximaal 5 miljoen per modus. Geen Clojure, geen nieuwe vijfveldenberekening. De afzonderlijke rij-update is een nieuwe modelimplementatie van dezelfde invoegidentiteit, geen bewijs uit een onafhankelijke wiskundige telstelling. De kleine woordopsomming gebruikt rechtstreeks de eerste-/laatste-voorkomensvoorwaarden.

| Maatstaf | Waarde |
|---|---:|
| Actieve groepen | 519 |
| Kosten actieve groepen | 3455662N |
| Nieuwe groepen | 32 |
| Kosten nieuwe groepen | 1762595N |
| Oude cumulatieve kosten | 5218257N |
| Overschrijding 5000000N | 218257N |
| Eerste oude weigering | positie 82, ACTIVE |
| Voor / extra / vereist | 4995675 / 6977 / 5002652N |
| Volledig geopende maanden | vanaf positie 123 |
| Kleine profielen / legale woorden / rang-prefixgevallen | 9 / 1368 / 16092 |
| Exact gecontroleerde NEW-restblokken canoniek | 32/32 |
| DP-schrijfacties model met afzonderlijke NEW-telling | 3713186 |
| DP-schrijfacties model zonder die telling | 2553576 |
| Reductie model-DP-schrijfacties | 1159610 |
| Lokale tijden, inclusief exacte totale telling | 11,820 / 8,192 s |

Beide canonieke modi herberekenden het exacte totaal en de volledige 520-symbolenprefix; beide stemden overeen met het onafhankelijke historische bewijs. Het model telt DP-schrijfacties, niet Clojure-telemetrie of de contractuele groepskosten. Geen volledig canoniek weefwoord berekend.

## Wiskundige reductie

Voor een legale toestand s met totaal T(s), verdelen de legale eerste symbolen de suffixfamilie in disjuncte uitputtende blokken. Hoogstens één nog niet geopende maand is legaal en staat lexicografisch als laatste. Na het overslaan van alle actieve blokken is daarom T(nieuw) = T(s) - som(T(actieve kinderen)). Bewaar T van het gekozen kind als invariant; na een actieve keuze is het exacte blok al berekend, en na een nieuwe keuze is het restverschil exact. De verplichte eerste maand verandert het worteltotaal niet. Valideer positief restverschil en rang in bereik, geen terugval.

Alle 32 canonieke restverschillen zijn afzonderlijk met de telroutine vergeleken. Daarna opnieuw uitgevoerd zonder die 32 aparte tellingen. Resultaat identiek, minder werk. Indien een nieuw versiegebonden contract 1 eenheid per afgeleid NEW-blok boekt, is de rekenkundige kandidaatkost 3455662+32=3455694N, winst 1762563N, marge 1544306N ten opzichte van 5000000N. Dit is een hypothetische boekingsregel, geen bewezen naleving van de bestaande groepsfacturering of Native-grenzen. Exacte/grens-minus-een uitvoering van die nieuwe boekingsregel is nog niet getest; het model past geen precharge van die nieuwe regel toe.

## Beslisgrens

De vastgelegde bestaande facturering rekent NEW bij selectie van die groep. Zelfs als de aparte DP-telling vervalt, blijft onder die letterlijke regel de kostenboeking 5218257N. De reductie van gemeten DP-werk kan niet stilzwijgend worden afgetrokken van dat bedrag. Een nieuwe factureringssemantiek vereist een expliciet eigenaarsbesluit. Geen verandering van 100000N, 128N of 5000000N, oude routecaps, dispatcher, bron of beleid.

A (aanbevolen): machtig uitsluitend ontwerp en QA van een afzonderlijk, versiegebonden restverschilcontract met 1 geboekte eenheid per bewezen afgeleid NEW-blok, onder behoud van oude facturering/legacyroutes, 5M-plafond en alle resourcegrenzen. Eerst bewijs van precharge, exacte grens en grens-minus-een, foutinjectie, onafhankelijk totaal/rang/prefix en volledige vijfveldenvergelijking; pas dan hoogstens één gerichte Native-proef op nieuwe SHA. Geen dispatcherintegratie.

B: behoud exact de huidige groepsfacturering voor elke route; zoek een andere werkelijk algemene selectiemethode, maar schrijf de gemeten DP-reductie niet als budgetreductie toe. Geen Native-herhaling van de oude route zonder nieuwe gegevens.

Stage 2 OPEN/NOT_ACCEPTED; generieke E2E niet aanvaard.
