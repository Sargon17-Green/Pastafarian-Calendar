# Discovery 24 — voorraad en levensduur (2026-12-09)

## Bewijs en reikwijdte

Geteste bron: `b5d0e579b7ea9ceb373150e0d0f83ac3d54b9217`. [Uitvoering 48356641727](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48356641727), taak 148491777582 geslaagd; Native overgeslagen. [Artefact 16309258390](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48356641727/artifacts/16309258390), 17.233 bytes, SHA-256 `5ca33896953e9a56d3001d5c6fce6ed67ecded172ee8ecd817fa5edc52ebf7c7`, CRC 12/12. Historische invoer ZIP SHA-256 `6248274e28c22d33d0d97985ab3444e7c541cb12c1580e7878ab21b39617a636`, CRC 3/3. Invoer: 16.993 bytes, m=33, som=3569, doel=520, rang en totaal ieder 5288 decimale cijfers. Node v22.23.5, exit 0, stderr leeg. Canonieke uitvoer SHA-256 `db9402823d002e4438dfd02eeedd9d8bc950292bc41d9c744ad695c308ba19b7` ongewijzigd. Vijftien meetpunten, SHA-256 `377b7fef6a888f8c5669fac3a1c43ce5681021a675223a251214531ade64676c`.

| Grootheid | Bytes |
|---|---:|
| Hoogste gemeten heapUsed | 35962288 |
| Hoogste gemeten heapTotal | 45195264 |
| heap_size_limit | 549453824 |
| Hoogste gemeten external | 1997222 |
| Hoogste gemeten arrayBuffers | 109541 |
| Hoogste gemeten RSS | 148152320 |
| Proces-RSS-piek volgens maxRSS | 150306816 |
| Logisch L (bits / 8) | 79335067 |
| Logische CLI-envelop (bits / 8) | 1376257 |

Cgroup MemoryPeak volgens systemd-log: 113 M (afgerond), swap 0; wandtijd 178,122 s. Geen exacte cgroup-bytes of paginatoerekening vastgelegd. RSS en cgroup-geheugen zijn verschillende boekhoudkundige grootheden; gedeelde pagina's kunnen het verschil verklaren, maar dat is hier niet bewezen. arrayBuffers is onderdeel van external, niet erbij optellen. Geen doorlopende heap-piekmeting. Geen universele fysieke bovengrens afgeleid uit één invoer.

## Toewijzings- en levensduurtabel

Bronblobs: compacte fase `e134e194b48de656454a556c6f8fefbbc66f7bbe`; gekoppelde/exacte fase `0bd0616ab7fb0d1d2b17144f2db171b89b1cce58`; CLI `7442b63f0da0679b3cddf4cf9fba3bab03e355ef`; scalaire oracle `f580fe97d063d7fceb2bbe7be61138c7c92bee60`. Alle reserveringen hieronder in bits, niet V8-objectbytes.

| Eigenaar / bron | Reservering canoniek | Levensduur / beoordeling |
|---|---:|---|
| CLI-invoerbuffer, boekingen[0] | 524296 | Werkelijke Buffer.alloc(65537); logisch gereserveerd tot einde. |
| CLI-parser, boekingen[1] | 8388608 | Vooraf gereserveerd; a, profiel, rang en totaal blijven bereikbaar; tijdelijke UTF-8-string kan eerder onbereikbaar worden. |
| CLI-uitvoer, boekingen[2] | 2097152 | Gereserveerd vóór kern, hoewel serialisatie pas aan het einde plaatsvindt. Conservatieve tijdsoverlap. |
| Koppelingslaag, toeslag.L | 291712 | Profielkopie, besturing en overdracht; formule 65536+64*(4*m+4*doel)+16*d. Geen objectgewijze toewijzing van alle velden aangetoond. |
| Kern shared: bufferterm | 2097152 | 4*65536*8; in beide fasen. Geen vier overeenkomstige buffers toegewezen in deze kernbron. Mogelijke semantische overlap met CLI-invoer/parser/uitvoer; geen bewezen identiteit, dus geen aftrek. |
| Kern shared: cijferterm | 192000 | 8*6000*4; beide fasen verwerken dezelfde rangstring, maar eigen rekenobjecten en conversies; overlap onbeslist. |
| Kern shared: kleine toestanden | 58112 | 64*(4*m+520+256); beide fasen, niet gelijktijdig bij elkaar opgeteld. |
| Kern shared: werkruimte | 10972416 | 128*85722; vaste werkruimte, niet aantoonbaar fysieke objectruimte. |
| Compacte controlepunten / exacte shared | 58560 | 3*(4*4096+64*(33+16)); expliciete ruimte voor maximaal drie compacte controlepunten (posities 81,82,520 of doel); exact herneemt dezelfde formule. |
| Compacte rijen/cache | dynamisch | Slots 2*P+128 en 2*P+256; rows.clear(), cache.clear(), child=null; uitgaande h bevat geen rijen/cache. Onbereikbaarheid is geen gegarandeerde onmiddellijke GC. |
| Exacte rijen/cache/vectoren/ratio's/vragen | dynamisch | Eigen meter; expliciete reservering en vrijgave. Exacte fase gebruikt h gedurende de berekening. |
| Overdracht h | geen afzonderlijke objectlijst | prefix, checks (rest, o, c, rank_i, suffix_i, legacy, skips), root, first, skips, metrics; compacte root en metadata blijven ook bereikbaar. Exacte shared herneemt checkpoint- en prefixtermen, maar de dekking van alle gelijktijdige velden is niet sluitend bewezen. |
| Exact resultaat x in CLI | niet afzonderlijk gereserveerd | prefix, exacte root, maximaal drie paren rank/suffix, legacy, beide metrics-objecten blijven bereikbaar tijdens oracle en vijf volgende gekoppelde aanroepen. |
| Scalaire oracle | buiten kernmeter | Eigen cache (504 unieke vragen in deze invoer), histogrammen, BigInts; geen S/T/DP/L-meter. Proceslimieten blijven van toepassing. |
| Grens- en W-proeven | per aanroep / eigen component | Nieuwe gekoppelde aanroepen terwijl eerste x nog bereikbaar is. Vier weigeringen en W-weigering zijn geen doorlopende CLI-meter. |
| Telemetrie | buiten kernmeter | Vijftien tijdelijke meetobjecten en afzonderlijk bestand; geen wijziging van canonieke stdout. |

Rekencontrole: CLI-envelop=11010056, kern shared zonder controlepunten=13319680, met controlepunten=13378240, vaste toeslag=291712; vaste gezamenlijke reservering bij fase-ingang=24680008. Canonieke maximale gekoppelde L=623670480; inclusief envelop=634680536. De bestaande samenstelling is toeslag + max(compacte piek, exacte piek); dit is alleen gerechtvaardigd als de overdracht volledig binnen de reserveringen van de volgende fase valt. De formule bevat expliciet checkpointdekking, maar geen sluitende uitsplitsing voor root, metadata en alle gelijktijdige objecten. Geen bewezen onderschatting in bits van het huidige abstracte model; wel een onbewezen volledigheidsclaim. De CLI reserveert invoer en uitvoer vooraf, maar meting van een relatief kleine parserstijging bewijst geen dubbele boeking van dezelfde objecten. Geen quotumverlaging.

## Besluit en volgende toets

V8-telemetrie PASS voor de canonieke QA-invoer; geen Native, geen productie, fase 2 OPEN. Behoud S/T/DP/L en bestaande weigeringen.

Volgende implementatie: maak een afzonderlijke QA-levensduurmeter voor de overdracht en het blijvende resultaat, met eigenaarslabels, maximale objectaantallen en expliciete reservering vóór overdracht/volgende aanroep. Voor een controlepunt: twee intervaltriples met maximaal P bits per eindpunt, m restwaarden en vaste velden; voor root een eigen intervalslot; voor exacte root en rang/suffix een slot op basis van W en getoetste breedte. Tel gedeelde referenties slechts eenmaal binnen het nieuwe model, onderscheid blijvend resultaat van fase-eigen werkruimte. Meet de maximum gelijktijdige logische voorraad, weiger vóór boeking met cap exact en één onder, behoud canonieke numerieke uitvoer. Gebruik afzonderlijke QA-resultaten (geen wijziging van de oude stdout-hash). Begrens ook de scalaire oracle afzonderlijk of verklaar die uitdrukkelijk buiten het nieuwe contract. Voeg bij de volgende relevante uitvoering exacte cgroup memory.peak en geheugenstatistiek toe indien beschikbaar. Geen herhaling van deze reeds geslaagde telemetrieproef alleen wegens documentatiewijziging.
