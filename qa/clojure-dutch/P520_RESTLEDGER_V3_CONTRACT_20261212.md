# P520 — afzonderlijk hypothetisch restledger-v3-contract en lokale QA

PROJECT_ID=PC-BRANCH-CLOJURE-DUTCH
DATUM=2026-12-12
BASIS_HEAD=0b50985883a958509ac0dec73d44a47078d479ea
BESLUIT_11=TECHNISCHE_QA_ZONDER_AFZONDERLIJKE_GOEDKEURING
FACTURERING_V3=HYPOTHETISCH_NIET_ACTIEF
NATIVE_V3=NOT_RUN
STAGE2=OPEN_NOT_ACCEPTED

## Contractvoorstel (geen productiebeleid)

De legale eerste symbolen partitioneren de suffixfamilie. Het hoogstens ene nieuwe symbool is lexicografisch het laatste. Na overslaan van alle actieve blokken is het NEW-blok exact het ouderblok minus de som van de overgeslagen actieve blokken. Behoud de exacte resterende rang, totaal en prefix. De verplichte eerste maand is ongewijzigd gratis; berekening van het worteltotaal blijft onder de onafhankelijke werk-/resourcegrenzen. Er wordt geen nieuwe DP-telling van het NEW-blok uitgevoerd.

De bestaande ACTIVE-boeking blijft 1+U*R, met U nog niet geopende maanden en R resterende dagen voor de overgang. Onder de oude NEW-regel blijft 1+(U-1)*R gelden. Alleen in de hypothetische afzonderlijke versie v3: één eenheid voor bewezen afleiding van het NEW-blok; precharge vóór afleiding; geen kosteloze of speculatieve afleiding, terugbetaling of fallback. Bij voorgestelde cumulatieve kosten > cap: weigering zonder geblokkeerd groepswerk en zonder datumuitvoer. Gelijkheid wordt toegelaten. Alle oude routes, bestaande facturering, bestaande P520-v2-cap, default 5M, 128N zoekgrens, 100000N generieke proef en resourcegrenzen blijven ongewijzigd. Een nieuwe boekingsregel is niet hetzelfde als een fysieke resourcevermindering; het beleidsbesluit is nog niet genomen.

## Uitgevoerde model-QA

Script `qa/clojure-dutch/p520_restledger_v3_qa.py`, lokaal uitgevoerd met CPU85s, AS768MiB, buitenste timeout95+5s, LRU2048 en DP-grens5M. Exit0, stderr leeg; 13,09s wandtijd, 113936KiB maximale RSS. Script SHA256 8ca426757d6cab76ea3d2910202f823eb0d533131fe7b5a951dc5c1ddd97d3c9, blob 2514e2629cfa8bd19a8c569711d5f7c7d58943c5. Uitvoer `qa/clojure-dutch/P520_RESTLEDGER_V3_RESULT_20261212.json`, SHA256 6d33bc193af7b5f317ae423dc9a6bd204aa1087a4cf31c9c92e66d1421827509.

- 33 kleine profielen (ook abstracte lengtes onder de productiegrens; expliciet geen toelatingsbewijs), 1558 onafhankelijk opgesomde legale woorden, 17592 exacte rang/prefix/bloktotaal/rest-rang-vergelijkingen voor beide boekingsmodi.
- 32049 paren exacte grens/grens-minus-een; werk en teloproepen van de geweigerde laatste groep niet uitgevoerd; geen resultaat bij weigering.
- 118925 foutinjecties op iedere bereikbare groep in de nieuwe modelroute; geen resultaat en geen volgende groep na fout. Vijf ongeldige budgetten geweigerd.
- Historisch ZIP 15427597263 uit run46521115920, 8686 bytes, SHA256 d20f9b49ab6f1b109a3fbd938a183dacdb54eaaf21a0abeb67d78e5f9f105e7d, CRC3/3; alle drie interne bestanden afzonderlijk op vastgelegde SHA256 gecontroleerd. Exacte worteltelling en rang voor 33 maanden/3569 dagen opnieuw berekend via de eerder gecontroleerde invoegidentiteit; onafhankelijke historische gap-convolution-prefixdigest 65c683810ee69f740e38334bbc67969d4ac429bc7d7943646a2a02aa14d8ae0b opnieuw bereikt. 8518 actieve teltaken, 2553576 DP-schrijfacties (model), 519 ACTIVE- en 32 NEW-groepen. De 32 NEW-tellingen vervallen. Exacte v3-kosten 3455694 bij cap3455694; 5218257 volgens de oude regel. Besparing 1762563 geboekte eenheden (33,78%). Afzonderlijke replay uit de exacte prefix: cap3455693 weigert ACTIVE op positie520, vóór3455693, extra1; oude cap5000000 weigert ACTIVE op positie82 vóór4995675 extra6977. Generieke cap100000 weigert ook onder v3 al op positie2, vereist114177. De replay is geen tweede dure DP-uitvoering.
- De historische Native- en normatieve vijf velden [5000,7,17,27,18] zijn gelijk en vastgepind; de opnieuw berekende prefix is identiek. Geen nieuwe volledige datumaanroep, geen nieuwe Clojure- of JVM-resourceproef, geen herbevestiging van de volledige vijfveldenroute op v3. De oude onafhankelijke gap-convolution is hergebruikt als bewijsreferentie; de nieuwe invoegidentiteit is niet een derde onafhankelijke telstelling. De oude default-refusal en versiegebonden zevengevallenroute blijven intact.

## Beslisgrens

A: autoriseer een aparte versiegebonden NEW=1-regel uitsluitend voor exact afgeleide blokken; behoud alle oude boekingen en fysische/analytische limieten. Implementeer en toets de echte Clojure-route afzonderlijk (precharge, fouten, exacte cap/een minder, onafhankelijke vijf velden, alle oude regressies). Geen automatische integratie of generieke PASS. B: behoud de oude groepsboekingssemantiek ook bij afleiding; optimalisatie van de berekening kan de bestaande geboekte kosten dan niet verlagen. Zoek andere algemene selectiemethoden. Beide behouden de datums. Onder besluit 11 blijven technische experimenten toegestaan; invoering van nieuw factureringsbeleid vraagt expliciet eigenaarsbesluit. Geen productiebestand, dispatcher, main, merge of publicatie gewijzigd.
