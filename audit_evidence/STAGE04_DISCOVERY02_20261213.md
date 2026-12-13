# Stufe 4 – DISCOVERY02 am 13.12.2026

**Abgenommen (EXPECTED_RED).** Die Tageszahlen für die fünf Tage um den Gründungstag waren im Altweg 4, 2, 0, 2, 4 und in der Referenz 4, 2, 1, 3, 5. Die beiden frühen Kontrollen und alle bisherigen Tests bestanden. Genau die drei Vergleiche ab dem Gründungstag scheiterten wie erwartet.

## Geprüfter Stand

- PC-BRANCH-APL-GERMAN auf APL+Deutsch. Der [Quellkandidat](https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/19b91223ab4ac3508e1e3666660ac6a4b5ac5a67) hat den einzigen Elternstand `38c5e80c316892744b64184a214374d8c87d3337` und den Baum `833b201a2b7bf497875c0f3799d49ae75b2e0d57`.
- [Getrennte QA](https://github.com/Sargon17-Green/Pastafarian-Calendar/blob/9dfc5bdcd03a3c9a06eea7b39064c412c8c3a6aa/qa/nars-interface/STAGE04_DISCOVERY02_20261213.md). Namensprüfungen für [Quelle](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49105027266) und [QA](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49105056410) bestanden.
- [Lauf 49105056465, Job 151051653026](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49105056465/job/151051653026), Versuch 1, erfolgreich. Der Checkout im Protokoll entspricht `9dfc5bdcd03a3c9a06eea7b39064c412c8c3a6aa`. NARS2000 0.5.14.11, vier Laufzeitdateien und Schriftart geprüft. Die Marke erschien vor der Grenze von 600 Sekunden. Der Interpreter wurde anschließend beendet.
- Gegenüber der vorherigen Abnahme betreffen die Quelländerungen `DEVELOPMENT_STAGE.md`, `README.md`, `SPAGHETTI_DEVELOPMENT_HISTORY.md`, `src/day_legacy.apl`, `test/stage04_tests.apl`. Kein Pfad wurde gelöscht.

## Prüfung der Rohdaten

Für die Tage F−2, F−1, F, F+1, F+2 mit F = −15055671 ergeben sich im historischen Tageszähler 4, 2, 0, 2, 4 und in der Referenz 4, 2, 1, 3, 5. Beide frühen Kontrollen müssen bestehen. Die drei übrigen Vergleiche müssen an der fehlenden Eins scheitern. Jede Ziffer entspricht einem tatsächlichen Wert.

[Originalarchiv 16672332820](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49105056465/artifacts/16672332820). Die Prüfung umfasste alle Einträge des Archivs, die Einzeldateien des Manifests, die Git-Blobs, die vollständigen Ladeprogramme und den Schlussausdruck. `RunStage04Tests` steht im selben geschützten Ausdruck vor der Erfassung der Werte und der Endmarke.

```text
Archiv 137684 Byte, SHA-256 9c255382e51775349440b507887b116eceed55c68c3cad2a9cbee3b786bca80d, CRC 44/44, Manifest 43/43
Marke nach 9,8403173 Sekunden
Arbeitsbereich 1422869 Byte, SHA-256 b7b3619c48be39c61174b66444251b67fb206b4f48e26bbcba018ba1ee9340ac, LX 793894 Zeichen, SHA-256 beb25f0fe43b7b70a63d54652b77763de516cd1a321ded99b828e8d075b18fa5
10 Dateien, 105 Definitionen, zwei Helfer und 33 Ladeprogramme mit Rohmarken bestätigt
alt.txt = 42024
referenz.txt = 42135
gleichheit.txt = 11000
Endmarke 127 Byte, SHA-256 ee9597542976857dcaae3bd4642c8d51f1d0a015c7a357a5383700d05219cb78
APL_GERMAN_STAGE04_DISCOVERY02_V1|SOURCE=19b91223ab4ac3508e1e3666660ac6a4b5ac5a67|FILES=10|FX=105|PREVIOUS=PASS|RED=3|CONTROL=2
```

| APL-Datei | Git-Blob |
| --- | --- |
| `src/day_legacy.apl` | `3413dacf805c1a94a4c813744d4743ac0b7e17d9` |
| `src/monster_bootstrap.apl` | `cb94d203116afa32fb55b8ff74b8569d6e03d02c` |
| `src/normative_oracle.apl` | `50bfa5bce85dda8ea9c58b62c684b312fcb57d86` |
| `src/save_legacy.apl` | `c1f3e2a67935b75a705ee2c1e502ce23de897331` |
| `src/source_language_catalog.apl` | `f47575e1c32d915836fb96556b64b58226b90005` |
| `test/stage01_fixtures.apl` | `a6aa84274aa2880b053d5dd221b1654dbbd70a2c` |
| `test/stage01_tests.apl` | `ad59192305fef600b9a6d44ec8351c96a886dab3` |
| `test/stage02_tests.apl` | `8f31b474b0ef22685685886015e38d3389513bbf` |
| `test/stage03_tests.apl` | `ffbabe024eab4b5c6a88dbea8829e88b0c1de201` |
| `test/stage04_tests.apl` | `a170f54c9d812ec3a25a775f20727699f92415e4` |

Nach der unabhängigen Prüfung wurde der getestete Commit unverändert vorwärts übernommen. Alle 10 APL-Dateien wurden am offiziellen Zweig erneut abgeglichen. Der separate Abnahmecommit ändert nur die Dokumentation. Es ist keine manuelle Übernahme nötig.

