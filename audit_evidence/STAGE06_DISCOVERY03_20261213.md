# Stufe 6 – DISCOVERY03 am 13.12.2026

**Abgenommen (EXPECTED_RED).** Bei acht Tagespaaren gab es fünf erwartete Abweichungen und drei Übereinstimmungen. Bei gleichen Tagen lieferte der Altweg 0 und die Referenz 1. Alle vorherigen Regressionen bestanden.

## Geprüfter Stand

- PC-BRANCH-APL-GERMAN auf APL+Deutsch. Der [Quellkandidat](https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/e80e02dc5d58a37871c2e61f3beaf8293b871558) hat den einzigen Elternstand `9e5e0d5d2fcc3d49d3a59e715c02594477d64fc2` und den Baum `84142becdc353b4d5ffbd04792cffda73ae934ac`.
- [Getrennte QA](https://github.com/Sargon17-Green/Pastafarian-Calendar/blob/603887660009576738f13dd7855d03eaa0f9e6c9/qa/nars-interface/STAGE06_DISCOVERY03_20261213.md). Namensprüfungen für [Quelle](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49105623506) und [QA](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49105650067) bestanden.
- [Lauf 49105650140, Job 151053533152](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49105650140/job/151053533152), Versuch 1, erfolgreich. Der Checkout im Protokoll entspricht `603887660009576738f13dd7855d03eaa0f9e6c9`. NARS2000 0.5.14.11, vier Laufzeitdateien und Schriftart geprüft. Die Marke erschien vor der Grenze von 600 Sekunden. Der Interpreter wurde anschließend beendet.
- Gegenüber der vorherigen Abnahme betreffen die Quelländerungen `DEVELOPMENT_STAGE.md`, `README.md`, `SPAGHETTI_DEVELOPMENT_HISTORY.md`, `src/distance_legacy.apl`, `test/stage06_tests.apl`. Kein Pfad wurde gelöscht.

## Prüfung der Rohdaten

Für die acht Paare relativ zum Gründungstag stimmen die Positionen 2, 3 und 5 zufällig überein. Position 1 betrifft denselben Tag, Positionen 4, 6, 7 und 8 prüfen weitere Abweichungen. Jedes Zeichen der ersten beiden Dateien gibt den Abstand für das entsprechende Paar wieder. Der Sollwert stammt aus dem dritten Feld der unabhängigen Referenz WorkCounts.

[Originalarchiv 16672413769](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49105650140/artifacts/16672413769). Die Prüfung umfasste alle Einträge des Archivs, die Einzeldateien des Manifests, die Git-Blobs, die vollständigen Ladeprogramme und den Schlussausdruck. `RunStage06Tests` steht im selben geschützten Ausdruck vor der Erfassung der Werte und der Endmarke.

```text
Archiv 143512 Byte, SHA-256 6aaa0e3330da2e3a27505e13786568e6b729ebbe66f938aa479a8db988dd7cbc, CRC 51/51, Manifest 50/50
Marke nach 17,2737213 Sekunden
Arbeitsbereich 1475152 Byte, SHA-256 42e23c14fcf37828d21b422141701469038056a394f2f312b57626e76b6f9083, LX 846051 Zeichen, SHA-256 e3c94af44566fb20ef218596cbefc0591f08fa038110e68bc99021e426368477
13 Dateien, 112 Definitionen, zwei Helfer und 40 Ladeprogramme mit Rohmarken bestätigt
alt.txt = 02212114
referenz.txt = 12222333
gleichheit.txt = 01101000
Endmarke 127 Byte, SHA-256 0842abe8439f6ebd32d135df24319d414473e2a4ce08729488db713fe46f2b12
APL_GERMAN_STAGE06_DISCOVERY03_V1|SOURCE=e80e02dc5d58a37871c2e61f3beaf8293b871558|FILES=13|FX=112|PREVIOUS=PASS|RED=5|CONTROL=3
```

| APL-Datei | Git-Blob |
| --- | --- |
| `src/day_legacy.apl` | `40f702f3837fffb99a5a63dbdc3102749c4e4719` |
| `src/distance_legacy.apl` | `adaa746654a65af590abc5bc94eac2522e9eeaae` |
| `src/monster_bootstrap.apl` | `cb94d203116afa32fb55b8ff74b8569d6e03d02c` |
| `src/normative_oracle.apl` | `50bfa5bce85dda8ea9c58b62c684b312fcb57d86` |
| `src/save_legacy.apl` | `c1f3e2a67935b75a705ee2c1e502ce23de897331` |
| `src/source_language_catalog.apl` | `f47575e1c32d915836fb96556b64b58226b90005` |
| `test/stage01_fixtures.apl` | `a6aa84274aa2880b053d5dd221b1654dbbd70a2c` |
| `test/stage01_tests.apl` | `ad59192305fef600b9a6d44ec8351c96a886dab3` |
| `test/stage02_tests.apl` | `8f31b474b0ef22685685886015e38d3389513bbf` |
| `test/stage03_tests.apl` | `ffbabe024eab4b5c6a88dbea8829e88b0c1de201` |
| `test/stage04_tests.apl` | `168783fad69793c9ca335de268d02363ad4e08b1` |
| `test/stage05_tests.apl` | `b8d94f0f9155ab19cbb5048d94d00c619a0e0143` |
| `test/stage06_tests.apl` | `c014e68287edc751463d21bf0015e1ddd3c0e33e` |

Nach der unabhängigen Prüfung wurde der getestete Commit unverändert vorwärts übernommen. Alle 13 APL-Dateien wurden am offiziellen Zweig erneut abgeglichen. Der separate Abnahmecommit ändert nur die Dokumentation. Es ist keine manuelle Übernahme nötig.

