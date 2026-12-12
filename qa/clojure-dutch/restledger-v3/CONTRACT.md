# Restledger-v3 — eigenaar A, afzonderlijke kandidaat

PROJECT_ID=PC-BRANCH-CLOJURE-DUTCH
OWNER_DECISION=APPROVE_VERSIONED_NEW_UNIT_COST_KEEP_RESULTS_AND_RESOURCE_LIMITS
BASE_HEAD=5bc5f4c7d434edde908739907caeaa0bced686d4
BRANCH=qa/clojure-dutch-restledger-v3-20261212
STAGE2=OPEN_NOT_ACCEPTED

2026-12-12: de eigenaar heeft expliciet A gekozen. De afzonderlijke versie rekent NEW=1 uitsluitend voor het exact afgeleide resterende blok, met precharge vóór afleiding. ACTIVE, oude groepsboeking, oude productieroutes, 100000N/128N/5000000N, P520-v2 en fysieke/analytische grenzen blijven behouden. De QA-kandidaat is afgeleid van twee byte-vastgepinde bronbestanden in eigen namespaces, buiten src en buiten de bestaande dispatcher. Niet automatisch integreren. Alleen P520 canonieke datum/positie/profiel/rang toegelaten; geen algemene of Stage2-acceptatie. Eerder modelbewijs blijft intact.

De echte Clojure-proef gebruikt de bestaande normatieve structuurgeneratie, totale telling en rangselectie, streamingframe, admission, watchdog en meter. De nieuwe kern draagt ouderblok totaal/rang mee, betaalt ACTIVE volgens het oude contract, trekt alleen overgeslagen actieve blokken af en betaalt 1 vóór het afleiden van het unieke NEW-blok. Geen nieuwe DP-telling voor NEW. Totaal, rang en vijf velden worden tegen onafhankelijk eerder bewijs en vers berekende normatieve datumcomponenten gecontroleerd. Drie gescheiden jobs (kleine volledige woordopsomming met oude route, exacte grens, grens-minus-een); geen zware herhaling van oude Native. De fysieke limieten blijven 90s hele datumoproep, 256MiB heapdelta, 5M DP-writes, 550000000000 scalar, 65000000000000000000000 bit, 1000000000 payload, JVM512MiB, cgroup768MiB zonder swap, CPU200%, 128 taken, 300s buitenste service. De kleine QA gebruikt abstracte profielen, geen productieadmission. Bewaar ruwe EDN/log, bronpinnen, SHA/CRC/manifest. Native nog NOT_RUN op dit contract.
