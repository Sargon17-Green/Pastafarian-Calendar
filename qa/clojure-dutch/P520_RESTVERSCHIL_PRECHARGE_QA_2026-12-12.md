# P520 — aanvullende echte grens-minus-een-uitvoering, 2026-12-12

Project-ID: PC-BRANCH-CLOJURE-DUTCH; tak: Clojure+Nederlands. Modelbasis 0b50985883a958509ac0dec73d44a47078d479ea. Tijdens de lokale uitvoering kwam HEAD 5bc5f4c7d434edde908739907caeaa0bced686d4 tot stand; de drie nieuwe QA-bestanden daarvan blijven ongewijzigd. Dit is aanvullend bewijs bij het RESTLEDGER-V3-contract, geen vervanging. De eerdere uitgebreide QA gebruikte voor de canonieke grens-minus-een een groepsreplay; deze proef doorloopt de werkelijke modelselectie tweemaal met afzonderlijk gewiste caches.

## Proef en grenzen

Alleen hypothetische NEW=1-boeking, ACTIVE ongewijzigd; geen productiebeleid. ACTIVE-boeking vóór kindtelling, NEW-boeking vóór selectie van het exact afgeleide restblok. De worteltelling wordt afzonderlijk berekend en blijft onder dezelfde werkgrens; ze wordt niet als groepskosten geboekt. Voor een geweigerde groep is er geen datum- of prefixresultaat. Geen fallback. Het model vereist correcte positieve exacte tellingen; bereikcontrole detecteert niet elke plausibele onjuiste telling. Onafhankelijke orakels blijven noodzakelijk.

Lokaal uitgevoerd: p520_restverschil_precharge_qa.py (blob 27ff6073b2e6560eb3d93c2adb98af55f682736e), import van dezelfde tak p520_restverschil_qa.py (lokaal git-hash geverifieerd e711c7ef39d816a005793decb0526e9a05fe4bd2). RLIMIT_AS 768 MiB, CPU85s, timeout100s, DP-grens5M per modus. Exit0. Geen JVM of Native. Deze proef begon voordat de parallelle v3-commit bekend was; geen dubbele Native-run.

Live archief 15427597263 / run 46521115920: 8686 bytes, SHA256 d20f9b49ab6f1b109a3fbd938a183dacdb54eaaf21a0abeb67d78e5f9f105e7d, CRC3/3; vastgezette invoer- en gap-convolution-oracle-hashes gelijk. Live archief 16554964975 / run 48845088074 poging 1: 19043 bytes, SHA256 674917681be13dbbf8c21835806134ce25898f55f8c65388773bbac29c288db5, CRC11/11, manifest10/10; ingesloten historisch ZIP en oracle bytegelijk. Profiel, totaal en rang in normatieve invoer gelijk aan het historische bewijs. Onafhankelijke eerdere vijfveldenverwachting en uitkomst [5000,7,17,27,18] gelijk. De historische vijf velden worden opnieuw gekoppeld, niet opnieuw alle vijf berekend; alleen maand-ID 10 en dag 18 worden uit de nieuwe prefix afgeleid.

Werkelijke uitvoer:

```json
{"foutinjecties": 9, "gevallen": 16092, "grensparen": 14724, "woorden": 1368}
{"actief": 519, "dag_in_maand": 18, "dp_schrijfacties": 2553576, "historische_vijfvelden": [5000, 7, 17, 27, 18], "kosten": 3455694, "maand_id": 10, "nieuw": 32, "plafond": 3455694, "prefix_sha256": "65c683810ee69f740e38334bbc67969d4ac429bc7d7943646a2a02aa14d8ae0b", "tellingen": 8518, "tijd_s": 8.274}
{"dp_schrijfacties": 2553576, "extra": 1, "geboekt": 3455693, "groep": "ACTIVE", "plafond": 3455693, "positie": 520, "tellingen": 8508, "tijd_s": 8.562, "vereist": 3455694}
EXIT=0
```

De geweigerde laatste groep doet tien actieve teltaken minder (8508 tegenover 8518); de DP-schrijfteller blijft gelijk door reeds geopende maanden. Beide canonieke proeven berekenden het exacte worteltotaal met lege caches; geen volledige weving. De overige kleine QA betreft negen profielen en 1368 legale woorden; geen optelling bij de parallelle QA wegens overlappende gevallen.

## Status

De werkelijke modelgrens-minus-een bevestigt de v3-replay. Hypothetische kosten 3455694N (marge1544306N onder5M); geldende kosten 5218257N. Generieke 100000N-poort blijft onhaalbaar op dit pad (v3-replay: eerste weigering positie2 vereist114177). Geen nieuwe Clojure Native of volledige vijfveldenberekening. Stage2 OPEN/NOT_ACCEPTED, generieke E2E 0/7, beperkte route 7/7. De inhoudelijke keuze van het geldende versiegebonden boekingscontract blijft bij de eigenaar. Onder besluit 11 blijft geïsoleerd technisch onderzoek toegestaan; geen productie- of dispatcherwijziging, verhoging van plafonds, merge/main of publicatie.
