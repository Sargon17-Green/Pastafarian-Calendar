# Restledger-v3 — onafhankelijk gecontroleerd Native-bewijs (definitieve adjudicatie)

PROJECT_ID=PC-BRANCH-CLOJURE-DUTCH
OWNER_DECISION=A
QA_TEST_HEAD=39783ed59f396bb77b370bfea537a7b314b34bd1
QA_RUN=48978584282
QA_ATTEMPT=1
NATIVE_SMALL=PASS_VERIFIED
NATIVE_EXACT=PASS_VERIFIED
NATIVE_MINUS=PASS_VERIFIED
QA_CAMPAIGN=PASS_BOUNDED_P520_V3_ONLY
NAMES_LOCK=PASS
PRODUCTION_INTEGRATION=NOT_PERFORMED
STAGE2=OPEN_NOT_ACCEPTED

De afzonderlijke kandidaat behoudt de resultaten en fysieke/analytische grenzen. Bron-HEAD van de QA-campagne is niet de documentatie-HEAD. Geen oude route, bron of dispatcher gewijzigd.

- Small job150645730037, artifact16618845464, 3113 bytes, SHA256 4f46aefe49ec4d6c5f432636f6444449961c27b85ef8dc2fed20f1b2e13912a7, CRC8/8, manifest7/7. 33 profielen, 1558 woorden, 17592 vergelijkingen, 16015 grensparen, 2 foutinjecties, exit0.
- Exact job150645729786, artifact16618810835, 26716 bytes, SHA256 1431c62a19ce45139568291b88bba6461c2a3158ccd9fbf0820a6c0b6d04a03d, CRC11/11, manifest10/10, identiteit exact, exit0. Names48978584290 success.
- Onafhankelijk opnieuw gecontroleerd: alle vijf velden [5000,7,17,27,18], 520 prefixwaarden, digest 65c683810ee69f740e38334bbc67969d4ac429bc7d7943646a2a02aa14d8ae0b, maand10/dag18, historisch ZIP en drie interne SHA's, onafhankelijk totaal gelijk, rangdigest gelijk. Nieuwe kosten3455694N tegenover5218257N oud. Afzonderlijke telling vanuit de ruwe prefix: 519 ACTIVE, 32 NEW. Geen wijziging van de datum.
- Gehele gemeten datumoproep 56071355077 ns (limiet 90000000000); heapdelta 41869400 bytes (268435456); DP-writes 2497074 (5000000); scalar 121363683 (550000000000); bit-work 7620617912284 (65000000000000000000000); payload-bovengrens 987726308 bits (1000000000). Cgroup-piek157351936 B, limiet805306368 B, swap0, CPU200%, pids128, geen OOM. Totale proceswandtijd59,28s, RSS172812KiB. Geen vergelijking van fysieke snelheid met een oude run geclaimd.
- Minus job150645730022 success, artifact16618811056, 18807 bytes, SHA256 d0a610696ca2b410955f846d2a04ace6b800ac6410f83af43a62000dcca95857. Onafhankelijk gedownload: CRC11/11, manifest10/10, identiteit exact, historisch ZIP en orakel identiek, exit0. Bij budget3455693N: prefix-lengte519 (volgende positie520), ACTIVE-groep, billed-before3455693N, next-charge1N, required-next3455694N; :bounded-prefix-budget-unproven, geen naamselectie, geen datumvelden. De weigering is vóór de laatste groep en voldoet aan de verwachte grens. Gehele gemeten oproep 82485849397 ns, heapdelta41790616 B, DP2497074, scalar121245420, bit-work7619328212952, payload987726308 bits. Cgroup-piek160186368 B, swap0, CPU200%, pids128, geen OOM, proceswandtijd86,61s, RSS175412KiB; alle vastgelegde limieten gerespecteerd.
- Einduitspraak: drie van drie afzonderlijke jobs en de Names Lock geslaagd; alle drie oorspronkelijke archieven, manifesten en ruwe resultaten geadjudiceerd. V3 is bewezen binnen het begrensde P520-contract; 3455694 tegenover 5218257 geboekte eenheden (33,78% minder), vijf datumvelden onveranderd. De vermindering betreft de versiegebonden kostenmaatstaf, niet een gecontroleerde snelheidsbenchmark. De algemene 100000N-gate en andere geometrieën zijn niet opgelost; Stage2 OPEN/NOT_ACCEPTED. Geen wijziging van productie, dispatcher, oude boeking of resourcegrenzen.
- Vervolg volgens besluiten 11 en 13: controleer integratiecontract en de ongewijzigde historische routes; plan uitsluitend een opt-in, afgebakende versie met herleidbare bewijs- en regressiepoorten. Onderzoek verdere algemene reducties met dezelfde caps, zonder de P520-campagne blind te herhalen. Geen automatische integratie, main, merge of publicatie. Geen nieuwe eigenaarstoestemming nodig voor technisch onderzoek.

[Run](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48978584282) | [Exact artefact](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48978584282/artifacts/16618810835).
