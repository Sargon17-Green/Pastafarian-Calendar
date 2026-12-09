# Levensduur- en tijdelijkewerkdekking — Clojure+Nederlands

**Reikwijdte:** uitsluitend QA voor Discovery24. Dit document verleent geen Stage 2-acceptatie en wijzigt geen productiecode.

## Levensduurcontract

Voor het vaste geval (m=33), (doel=520) gelden de afzonderlijke logische reserveringen:

- (gedeeld=52.928) bits: blijvende prefix-, eerste-weigerings- en compacte-metriekgegevens.
- (h=67.584) bits: compacte overdracht, wortel en controlepunten.
- (x=639.414) bits: exacte wortel, zes exacte waarden en twee metriekobjecten.

De piekproef houdt de hoofdresultaten (gedeeld+x) vast terwijl een tweede aanroep (gedeeld+h+x) boekt. De exacte grens is:

[
2cdot gedeeld+h+2cdot x=1.452.268	ext{ bits}
]

De één-onder-grens is 1.452.267 bits. Bij de geïntegreerde proef moet de eerste aanroep slagen en haar (gedeeld+x) behouden. De tweede echte aanroep via `gekoppeldeRatioAanroep` moet de compacte fase uitvoeren en vervolgens bij de boeking van (x) weigeren: besteed 812.854 bits, volgende reservering 639.414 bits. De exacte fase mag niet beginnen; er mag dus geen boeking `een-onder/x` bestaan. De foutafhandeling moet de tweede aanroep volledig opruimen, waarna ook de basisaanroep expliciet wordt vrijgegeven.

Dit is een geïntegreerde **levensduurweigering vóór de exacte fase**, niet een weigering vóór alle uitvoering: de compacte fase heeft al werk uitgevoerd.

## Tijdelijk werk: wat wordt wel en niet gevolgd?

De nieuwe meter `gedeeld/h/x` volgt de levensduur van resultaten die tussen aanroepen blijven bestaan. Hij vervangt de bestaande tijdelijke L-meters niet.

- **Compacte fase:** de bestaande L-meter boekt de gedeelde voorraad en controlepunten, vervolgens rijslots en cacheslots; bij overdracht worden rijen en cache vrijgegeven. `peakL`, `handoffL`, rij- en cacheaantallen worden per aanroep vastgelegd.
- **Exacte fase:** de bestaande L-meter boekt gedeelde voorraad, cache, omgekeerde rijen, vectoren, gewogen vragen/controlepunten en tijdelijke ratio-objecten (`w+64`). Bij een resourceweigering worden actuele en maximale logische L-voorraad plus de fase vastgelegd.
- **Onafhankelijke scalaire oracle:** blijft buiten deze levensduurmeter en buiten de kern-L-meting.
- **Procesmetingen:** V8-steekproeven en cgroup `memory.peak` blijven afzonderlijke procesmetingen; ze worden niet bij de logische bits opgeteld.

De dekking is bewust partieel. De logische meters modelleren de expliciet geboekte algoritmische objecten, niet alle tijdelijke JavaScript-allocaties, object-/Map-/Array-overhead, interne BigInt- en runtime-allocaties, JIT/GC-werk of alle JSON-parserings- en serialisatiebuffers. De bestaande invoer-/parser-/uitvoerenvelop is een aparte conservatieve boeking; zij bewijst geen fysieke heapgrens. V8 wordt slechts op vaste meetpunten bemonsterd en is geen continue heap-piekmeting.

**Conclusie:** de QA kan de expliciete logische levensduur en de geboekte tijdelijke algoritmische voorraad controleren. Zij bewijst geen volledige fysieke geheugenbovengrens. Stage 2 blijft OPEN/NOT_ACCEPTED; geen Native-acceptatie of productie-integratie.

## Volgende gate — Native Stage 2

De gerichte CLI-QA-run 48404166080 is volledig geslaagd: de geïntegreerde levensduurweigering, de zes aanroepcycli, de onafhankelijke journaalherleiding en de tijdelijke L-waarnemingen zijn gevalideerd. De volgende bestaande projectgate is `clojure-native-stage02-discovery24` op deze branch. Dit is uitsluitend een Native-testuitvoering; geen merge, geen wijziging van main, geen productie-integratie. Stage 2 wordt pas aanvaard na afzonderlijke beoordeling van de exacte HEAD, de Native-testuitvoer, de datum-/p81-bewijzen en het geüploade artefact.
