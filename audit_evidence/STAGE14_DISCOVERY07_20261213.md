# Stufe 14 – DISCOVERY07 am 13.12.2026

**Abgenommen (EXPECTED_RED).** Die erste Datenzeile steht am alten Index 0. Die Mahlgänge 1 bis 10 lasen jeweils die folgende Zeile. Der elfte Zugriff und der vollständige Aufruf scheiterten mit demselben Fehlertyp wie die direkte Indizierung außerhalb der Tabelle. Die früheren Prüfungen bestanden.

## Geprüfter Stand

- PC-BRANCH-APL-GERMAN auf APL+Deutsch. Der [Quellkandidat](https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/a8f6ce8353990ab5404524616acbc6398c002359) hat den einzigen Elternstand `283c93cbb3e6bf52fb53cdd7a1d518d34cc29723` und den Baum `a41730258e27f93fb54261aa9f05684259b10e73`.
- [Getrennte QA](https://github.com/Sargon17-Green/Pastafarian-Calendar/blob/d9a759cd0e2140da77dc3f26d7bf03138a84595d/qa/nars-interface/STAGE14_DISCOVERY07_20261213.md). Namensprüfungen für [Quelle](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49108424565) und [QA](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49108449889) bestanden.
- [Lauf 49108450009, Job 151062427053](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49108450009/job/151062427053), Versuch 1, erfolgreich. Der Checkout im Protokoll entspricht `d9a759cd0e2140da77dc3f26d7bf03138a84595d`. NARS2000 0.5.14.11, vier Laufzeitdateien und Schriftart geprüft. Die Marke erschien vor der Grenze von 600 Sekunden. Der Interpreter wurde anschließend beendet.
- Gegenüber der vorherigen Abnahme betreffen die Quelländerungen `DEVELOPMENT_STAGE.md`, `README.md`, `SPAGHETTI_DEVELOPMENT_HISTORY.md`, `src/grind_legacy.apl`, `test/stage14_tests.apl`. Kein Pfad wurde gelöscht.

## Prüfung der Rohdaten

Die elf Datenzeilen stehen an den logischen Positionen 0 bis 10. Der APL-Indexursprung bleibt 1. Die Zeilenprobe muss den ersten Eintrag bei Index 0 finden, zehn verschobene Einträge melden und am Index 11 den Fehler erfassen. Die Tropfenprobe prüft den Startwert, zehn durchlaufene Mahlgänge und das Scheitern der vollständigen Berechnung. Die Grenzprobe vergleicht die fünf Werte der ersten und letzten Datenzeile einzeln und erfasst den Ergebnistyp von ⎕EC für den folgenden Zugriff.

[Originalarchiv 16672894852](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49108450009/artifacts/16672894852). Die Prüfung umfasste alle Einträge des Archivs, die Einzeldateien des Manifests, die Git-Blobs, die vollständigen Ladeprogramme und den Schlussausdruck. `RunStage14Tests` steht im selben geschützten Ausdruck vor der Erfassung der Werte und der Endmarke.

```text
Archiv 175728 Byte, SHA-256 edecd37b746ac0cbbf0237076a9a360ade0050a4c197149c571ec0251c3ec3b4, CRC 85/85, Manifest 84/84
Marke nach 11,1842199 Sekunden
Arbeitsbereich 1757187 Byte, SHA-256 f1cba19c1fcc12c302a88e24732d113fc3b1c423dea416e86da176ba02c43a7e, LX 1127472 Zeichen, SHA-256 78334a13fee23b23704cf2a1177947cec9048f89a92be7505361464769684dad
25 Dateien, 146 Definitionen, zwei Helfer und 74 Ladeprogramme mit Rohmarken bestätigt
zeilen.txt = 122222222220
tropfen.txt = 111111111110
grenzen.txt = 11111111110
Endmarke 140 Byte, SHA-256 072ee113c41ecebd51e5195394b48cf085e01251574f94b29e9430cdfda13440
APL_GERMAN_STAGE14_DISCOVERY07_V1|SOURCE=a8f6ce8353990ab5404524616acbc6398c002359|FILES=25|FX=146|PREVIOUS=PASS|GRINDS=11|SHIFTED=10|ERROR=1
```

| APL-Datei | Git-Blob |
| --- | --- |
| `src/day_legacy.apl` | `40f702f3837fffb99a5a63dbdc3102749c4e4719` |
| `src/distance_legacy.apl` | `7c3f7b14c1d0e8f70cff078723531ba4812d8d85` |
| `src/grind_legacy.apl` | `9bf008e25903f485cdf8dfcffefba1e77b5b291c` |
| `src/hidden_legacy.apl` | `c8a3fdfdf3550a27cb3c5fc3f867d80c86cf55a5` |
| `src/monster_bootstrap.apl` | `cb94d203116afa32fb55b8ff74b8569d6e03d02c` |
| `src/normative_oracle.apl` | `50bfa5bce85dda8ea9c58b62c684b312fcb57d86` |
| `src/prior_legacy.apl` | `09ade3c4f713d77ac5d6d89031ae750c240ccfa7` |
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
| `test/stage12_tests.apl` | `d10015a4ad7237b6e4367ce5f1a6b1d8e8eead9e` |
| `test/stage13_tests.apl` | `a8e8c7cd68a78048875379298d4ef2e70267bd54` |
| `test/stage14_tests.apl` | `5a60a88477a32098b5547643b04a8fe1a2d92dcd` |

Nach der unabhängigen Prüfung wurde der getestete Commit unverändert vorwärts übernommen. Alle 25 APL-Dateien wurden am offiziellen Zweig erneut abgeglichen. Der separate Abnahmecommit ändert nur die Dokumentation. Es ist keine manuelle Übernahme nötig.

