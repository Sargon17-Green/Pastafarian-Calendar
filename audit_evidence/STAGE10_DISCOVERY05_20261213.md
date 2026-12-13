# Stufe 10 – DISCOVERY05 am 13.12.2026

**Abgenommen (EXPECTED_RED).** Bei drei Tagespaaren waren alle 21 Speicherplätze korrekt rückwärts belegt. Der Direktzugriff traf jeweils nur die vierte Position. Die 18 übrigen Zugriffe wichen wie erwartet ab. Alle früheren Tests bestanden.

## Geprüfter Stand

- PC-BRANCH-APL-GERMAN auf APL+Deutsch. Der [Quellkandidat](https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/38805692deb002ab9d4a35e0d459720d5481cc35) hat den einzigen Elternstand `7fae567c921aafbff9a4a8ba438e6d2258ae0b0a` und den Baum `ada8414911ce9f018a594f49c74e5ea30e5322fa`.
- [Getrennte QA](https://github.com/Sargon17-Green/Pastafarian-Calendar/blob/67af7a5d3eef4033b8f6a93a5dd791bba838469f/qa/nars-interface/STAGE10_DISCOVERY05_20261213.md). Namensprüfungen für [Quelle](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49107023742) und [QA](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49107050575) bestanden.
- [Lauf 49107050618, Job 151057952401](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49107050618/job/151057952401), Versuch 1, erfolgreich. Der Checkout im Protokoll entspricht `67af7a5d3eef4033b8f6a93a5dd791bba838469f`. NARS2000 0.5.14.11, vier Laufzeitdateien und Schriftart geprüft. Die Marke erschien vor der Grenze von 600 Sekunden. Der Interpreter wurde anschließend beendet.
- Gegenüber der vorherigen Abnahme betreffen die Quelländerungen `DEVELOPMENT_STAGE.md`, `README.md`, `SPAGHETTI_DEVELOPMENT_HISTORY.md`, `src/hidden_legacy.apl`, `test/stage10_tests.apl`. Kein Pfad wurde gelöscht.

## Prüfung der Rohdaten

In den Fällen A (F,F), B (F−1,F+1) und C (F+1,F−1) muss jede der sieben physischen Positionen mit der passenden Referenzposition in der Reihenfolge 7 bis 1 übereinstimmen. Beim direkten Lesen nach Nähe darf hier jeweils nur die Mitte k = 4 stimmen. Die Rohdateien enthalten je einen Wahrheitswert pro Stelle.

[Originalarchiv 16673108190](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49107050618/artifacts/16673108190). Die Prüfung umfasste alle Einträge des Archivs, die Einzeldateien des Manifests, die Git-Blobs, die vollständigen Ladeprogramme und den Schlussausdruck. `RunStage10Tests` steht im selben geschützten Ausdruck vor der Erfassung der Werte und der Endmarke.

```text
Archiv 157702 Byte, SHA-256 c5f84c7982187915ddea3ec74ebab25650a7a1df8af38ea58d9082c0e9b2a277, CRC 69/69, Manifest 68/68
Marke nach 21,1000414 Sekunden
Arbeitsbereich 1593618 Byte, SHA-256 c677d3465bdb7e8e5115e995fb5273a9e4567c09c37dcda80c2bae60298f20a9, LX 964247 Zeichen, SHA-256 abca04658da16d8f0f337674f773bf09506bacf31ef55423a61367797c70fd6d
19 Dateien, 127 Definitionen, zwei Helfer und 55 Ladeprogramme mit Rohmarken bestätigt
ablagea.txt = 1111111
zugriffa.txt = 0001000
ablageb.txt = 1111111
zugriffb.txt = 0001000
ablagec.txt = 1111111
zugriffc.txt = 0001000
Endmarke 135 Byte, SHA-256 d2ace8223355bf9a5895121003c4cd888cab808a2b2caa38f4655a04f945b2c5
APL_GERMAN_STAGE10_DISCOVERY05_V1|SOURCE=38805692deb002ab9d4a35e0d459720d5481cc35|FILES=19|FX=127|PREVIOUS=PASS|PAIRS=3|HIDDEN=7|RED=18
```

| APL-Datei | Git-Blob |
| --- | --- |
| `src/day_legacy.apl` | `40f702f3837fffb99a5a63dbdc3102749c4e4719` |
| `src/distance_legacy.apl` | `7c3f7b14c1d0e8f70cff078723531ba4812d8d85` |
| `src/hidden_legacy.apl` | `392d78874e5c58cd77986c70cbfed86b4f8c608d` |
| `src/monster_bootstrap.apl` | `cb94d203116afa32fb55b8ff74b8569d6e03d02c` |
| `src/normative_oracle.apl` | `50bfa5bce85dda8ea9c58b62c684b312fcb57d86` |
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
| `test/stage10_tests.apl` | `84f320588b4163977c1d41bf6913bb22757a7149` |

Nach der unabhängigen Prüfung wurde der getestete Commit unverändert vorwärts übernommen. Alle 19 APL-Dateien wurden am offiziellen Zweig erneut abgeglichen. Der separate Abnahmecommit ändert nur die Dokumentation. Es ist keine manuelle Übernahme nötig.

