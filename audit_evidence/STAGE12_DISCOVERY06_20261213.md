# Stufe 12 – DISCOVERY06 am 13.12.2026

**Abgenommen (EXPECTED_RED).** Alle 127 positiven Rückgriffe lieferten die Referenzwerte. Die elf Zugriffe auf Positionen 0 bis −6 scheiterten wie die unmittelbare Indizierung. Die Einzelprobe bestätigte alle sieben Grenzen und die gültige Position 1. Die bisherigen Tests bestanden.

## Geprüfter Stand

- PC-BRANCH-APL-GERMAN auf APL+Deutsch. Der [Quellkandidat](https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/73d985d612b8441de375b868d0cfdebf6644ea28) hat den einzigen Elternstand `68190bf23842444f174392c99c826d4a1bb056d3` und den Baum `c2c3fa00cb551c2449ddb1ce4d488040512762fa`.
- [Getrennte QA](https://github.com/Sargon17-Green/Pastafarian-Calendar/blob/5c72be9a3a28ea151156b2b90afd841e1b8c3204/qa/nars-interface/STAGE12_DISCOVERY06_20261213.md). Namensprüfungen für [Quelle](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49107702168) und [QA](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49107727301) bestanden.
- [Lauf 49107727391, Job 151060116440](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49107727391/job/151060116440), Versuch 1, erfolgreich. Der Checkout im Protokoll entspricht `5c72be9a3a28ea151156b2b90afd841e1b8c3204`. NARS2000 0.5.14.11, vier Laufzeitdateien und Schriftart geprüft. Die Marke erschien vor der Grenze von 600 Sekunden. Der Interpreter wurde anschließend beendet.
- Gegenüber der vorherigen Abnahme betreffen die Quelländerungen `DEVELOPMENT_STAGE.md`, `README.md`, `SPAGHETTI_DEVELOPMENT_HISTORY.md`, `src/prior_legacy.apl`, `test/stage12_tests.apl`. Kein Pfad wurde gelöscht.

## Prüfung der Rohdaten

Für das Gründungspaar werden die 46 sichtbaren Positionen mit Rückgriffen 1, 3 und 7 in dieser Reihenfolge geprüft. Eine Eins bezeichnet einen gleichen Wert. Null bezeichnet den erfassten Fehler beim identischen direkten Index. Zwei bezeichnet eine nachgewiesene Wertabweichung. Erwartet werden 127 Übereinstimmungen und 11 Indexfehler. Die zweite Probe zeichnet unabhängig die sieben Rückgabetypen von ⎕EC für Position 0 bis −6 sowie den Wert bei Position 1 im Vektor der Zahlen 1 bis 46 auf.

[Originalarchiv 16673612653](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49107727391/artifacts/16673612653). Die Prüfung umfasste alle Einträge des Archivs, die Einzeldateien des Manifests, die Git-Blobs, die vollständigen Ladeprogramme und den Schlussausdruck. `RunStage12Tests` steht im selben geschützten Ausdruck vor der Erfassung der Werte und der Endmarke.

```text
Archiv 163626 Byte, SHA-256 ae3d3b1eac9c404b6a13c7bbe2e7df383c0dfc0c1ca611388e2f8b02b69dfae6, CRC 72/72, Manifest 71/71
Marke nach 23,8810608 Sekunden
Arbeitsbereich 1651137 Byte, SHA-256 c401df8b988ae8f522999588760e5b1bf0a409e59ac4a4038be79bf5fa22f0bb, LX 1021638 Zeichen, SHA-256 d4ba956e34b619433bfd6311d92b34a8f743947f15b500ab24b4c9b70865dec1
22 Dateien, 134 Definitionen, zwei Helfer und 62 Ladeprogramme mit Rohmarken bestätigt
verlauf.txt = 000100100110110110110111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111
grenzen.txt = 00000001
Endmarke 143 Byte, SHA-256 533385e25f2602da65ec6270fd7ecfbdda97e190ae6719534f8cbbd61e8d6c1a
APL_GERMAN_STAGE12_DISCOVERY06_V1|SOURCE=73d985d612b8441de375b868d0cfdebf6644ea28|FILES=22|FX=134|PREVIOUS=PASS|SLOTS=138|VISIBLE=127|HIDDEN=11
```

| APL-Datei | Git-Blob |
| --- | --- |
| `src/day_legacy.apl` | `40f702f3837fffb99a5a63dbdc3102749c4e4719` |
| `src/distance_legacy.apl` | `7c3f7b14c1d0e8f70cff078723531ba4812d8d85` |
| `src/hidden_legacy.apl` | `c8a3fdfdf3550a27cb3c5fc3f867d80c86cf55a5` |
| `src/monster_bootstrap.apl` | `cb94d203116afa32fb55b8ff74b8569d6e03d02c` |
| `src/normative_oracle.apl` | `50bfa5bce85dda8ea9c58b62c684b312fcb57d86` |
| `src/prior_legacy.apl` | `ff278e5904e6d7033ca3898d3fef7bb9e50da641` |
| `src/save_legacy.apl` | `c1f3e2a67935b75a705ee2c1e502ce23de897331` |
| `src/source_language_catalog.apl` | `f47575e1c32d915836fb96556b64b58226b90005` |
| `src/stones_legacy.apl` | `f66bd1035a1fd56a87923e8498e7ca6284552f78` |
| `test/stage01_fixtures.apl` | `a6aa84274aa2880b053d5dd221b1654dbbd70a2c` |
| `test/stage01_tests.apl` | `ad59192305fef600b9a6d44ec8351c96a886dab3` |
| `test/stage02_tests.apl` | `8f31b474b0ef22685685886015e38d3389513bbf` |
| `test/stage03_tests.apl` | `ffbabe024eab4b5c6a88dbea8829e88b0c1de201` |
| `test/stage04_tests.apl` | `168783fad69793c9ca335de268d02363ad4e08b1` |
| `test/stage05_tests.apl` | `b8d94f0f9155ab19cbb5048d94d00c619a0e0143` |
| `test/stage06_tests.apl` | `f68ec024737e6ae75d8a06f46f72f4400fc7778c` |
| `test/stage07_tests.apl` | `07fe94d6db7a83090eef150a11bb40420819303f` |
| `test/stage08_tests.apl` | `1dac5e844b1e11cdbe7621f00e5a2d0cdbcbadf2` |
| `test/stage09_tests.apl` | `bc8191ef3b455ffb467a81098c16d8f2759e24a6` |
| `test/stage10_tests.apl` | `052141d26225a070a9b4867f09501844e893a609` |
| `test/stage11_tests.apl` | `74996bc23b010759d02d75c7b6d7bb2c1c167bd4` |
| `test/stage12_tests.apl` | `2ab4bc11c2b6f10baa716c69b09314d33ff48835` |

Nach der unabhängigen Prüfung wurde der getestete Commit unverändert vorwärts übernommen. Alle 22 APL-Dateien wurden am offiziellen Zweig erneut abgeglichen. Der separate Abnahmecommit ändert nur die Dokumentation. Es ist keine manuelle Übernahme nötig.

