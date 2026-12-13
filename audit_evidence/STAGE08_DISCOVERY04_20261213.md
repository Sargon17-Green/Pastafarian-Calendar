# Stufe 8 – DISCOVERY04 am 13.12.2026

**Abgenommen (EXPECTED_RED).** Die erste Zeile und der erste Stein der zweiten Zeile stimmten überein. Die übrigen 224 Stellen wichen ab. Damit waren eine vollständige Zeile grün und 45 Zeilen erwartungsgemäß rot. Alle früheren Tests bestanden.

## Geprüfter Stand

- PC-BRANCH-APL-GERMAN auf APL+Deutsch. Der [Quellkandidat](https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/a7b4518ab6ca2d06aede166fb5217529b0a1066f) hat den einzigen Elternstand `5f09631c3a5f1e5211fd04285a7fc938187625af` und den Baum `4702f810b766d856959a1f36179b6da373f4ec42`.
- [Getrennte QA](https://github.com/Sargon17-Green/Pastafarian-Calendar/blob/466fbfa7bcbbb4aa0799761c614f585927a8fc18/qa/nars-interface/STAGE08_DISCOVERY04_20261213.md). Namensprüfungen für [Quelle](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49106253781) und [QA](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49106275387) bestanden.
- [Lauf 49106275473, Job 151055508165](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49106275473/job/151055508165), Versuch 1, erfolgreich. Der Checkout im Protokoll entspricht `466fbfa7bcbbb4aa0799761c614f585927a8fc18`. NARS2000 0.5.14.11, vier Laufzeitdateien und Schriftart geprüft. Die Marke erschien vor der Grenze von 600 Sekunden. Der Interpreter wurde anschließend beendet.
- Gegenüber der vorherigen Abnahme betreffen die Quelländerungen `DEVELOPMENT_STAGE.md`, `README.md`, `SPAGHETTI_DEVELOPMENT_HISTORY.md`, `src/stones_legacy.apl`, `test/stage08_tests.apl`. Kein Pfad wurde gelöscht.

## Prüfung der Rohdaten

Die alte Schleife verwendet die geänderten Werte sofort. Die ersten drei Proben enthalten je fünf Wahrheitswerte für den Startvektor sowie für die zweite Zeile des Altwegs (378, 1434, 3780, 9932, 25047) und der Referenz (378, 1073, 2375, 6195, 10493). Die letzte Probe prüft alle 230 Stellen zeilenweise. Erwartet werden sechs Übereinstimmungen am Anfang und danach 224 Unterschiede. Diese Erwartung wird erst durch den nativen Vergleich bestätigt.

[Originalarchiv 16673101085](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49106275473/artifacts/16673101085). Die Prüfung umfasste alle Einträge des Archivs, die Einzeldateien des Manifests, die Git-Blobs, die vollständigen Ladeprogramme und den Schlussausdruck. `RunStage08Tests` steht im selben geschützten Ausdruck vor der Erfassung der Werte und der Endmarke.

```text
Archiv 149429 Byte, SHA-256 524649a28d991f40a9c9c12fa4e756a236a0a1fe88524f0b40b75d1aba289f96, CRC 58/58, Manifest 57/57
Marke nach 14,5572475 Sekunden
Arbeitsbereich 1527533 Byte, SHA-256 7f5c1bf3b518c957c6ee221f5a82a96a886ef2f1cdb52662c2da5d51b6025e0f, LX 898324 Zeichen, SHA-256 03ff03e5e90f0e29df3e0096efa2d3a59ac120f23cb567b4b619467034a1a6fe
16 Dateien, 118 Definitionen, zwei Helfer und 46 Ladeprogramme mit Rohmarken bestätigt
start.txt = 11111
alt.txt = 11111
referenz.txt = 11111
gleichheit.txt = 11111100000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
Endmarke 140 Byte, SHA-256 e88d990bd23d49780b5f8325b5dbf4f97ca2cda8d8a8d5eaf3572d2fcbe4fc6a
APL_GERMAN_STAGE08_DISCOVERY04_V1|SOURCE=a7b4518ab6ca2d06aede166fb5217529b0a1066f|FILES=16|FX=118|PREVIOUS=PASS|ROWS=46|WIDTH=5|ELEMENTS=230
```

| APL-Datei | Git-Blob |
| --- | --- |
| `src/day_legacy.apl` | `40f702f3837fffb99a5a63dbdc3102749c4e4719` |
| `src/distance_legacy.apl` | `7c3f7b14c1d0e8f70cff078723531ba4812d8d85` |
| `src/monster_bootstrap.apl` | `cb94d203116afa32fb55b8ff74b8569d6e03d02c` |
| `src/normative_oracle.apl` | `50bfa5bce85dda8ea9c58b62c684b312fcb57d86` |
| `src/save_legacy.apl` | `c1f3e2a67935b75a705ee2c1e502ce23de897331` |
| `src/source_language_catalog.apl` | `f47575e1c32d915836fb96556b64b58226b90005` |
| `src/stones_legacy.apl` | `926ad46d26c85eea5b5c23aa61094c2bd50fb3f6` |
| `test/stage01_fixtures.apl` | `a6aa84274aa2880b053d5dd221b1654dbbd70a2c` |
| `test/stage01_tests.apl` | `ad59192305fef600b9a6d44ec8351c96a886dab3` |
| `test/stage02_tests.apl` | `8f31b474b0ef22685685886015e38d3389513bbf` |
| `test/stage03_tests.apl` | `ffbabe024eab4b5c6a88dbea8829e88b0c1de201` |
| `test/stage04_tests.apl` | `168783fad69793c9ca335de268d02363ad4e08b1` |
| `test/stage05_tests.apl` | `b8d94f0f9155ab19cbb5048d94d00c619a0e0143` |
| `test/stage06_tests.apl` | `f68ec024737e6ae75d8a06f46f72f4400fc7778c` |
| `test/stage07_tests.apl` | `07fe94d6db7a83090eef150a11bb40420819303f` |
| `test/stage08_tests.apl` | `72bd6397b60f6b383a2b3eec26b16ff7062a1a53` |

Nach der unabhängigen Prüfung wurde der getestete Commit unverändert vorwärts übernommen. Alle 16 APL-Dateien wurden am offiziellen Zweig erneut abgeglichen. Der separate Abnahmecommit ändert nur die Dokumentation. Es ist keine manuelle Übernahme nötig.

