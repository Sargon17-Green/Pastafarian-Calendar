# Stufe 20 – DISCOVERY10 am 13.12.2026

**Abgenommen (EXPECTED_RED).** Das direkte Überschreiben beim Rühren verfälscht 230 von 276 Schüsselinhalten bei korrektem Vorzustand und 275 von 276 beim Fortsetzen derselben Folge. Alle 46 historischen Gleichheitsprüfungen scheitern wie erwartet.

## Geprüfter Stand

- PC-BRANCH-APL-GERMAN auf APL+Deutsch. Der [Quellkandidat](https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/2788e3e51532995fdb096a354b8cba51650d0fac) hat den einzigen Elternstand `0a524979ff48451a4215a9d0cdea6cf45632fc41` und den Baum `dfaac0ba84127eb824483acddf80010649d2b6f6`.
- [Getrennte QA](https://github.com/Sargon17-Green/Pastafarian-Calendar/blob/a31964dc2939576ff6f7e6ff98aab1e4c1925f87/qa/nars-interface/STAGE20_DISCOVERY10_20261213.md). Namensprüfungen für [Quelle](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49117928851) und [QA](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49117982392) bestanden.
- [Lauf 49117982385, Job 151092549465](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49117982385/job/151092549465), Versuch 1, erfolgreich. Der Checkout im Protokoll entspricht `a31964dc2939576ff6f7e6ff98aab1e4c1925f87`. NARS2000 0.5.14.11, vier Laufzeitdateien und Schriftart geprüft. Die Marke erschien vor der Grenze von 600 Sekunden. Der Interpreter wurde anschließend beendet.
- Gegenüber der vorherigen Abnahme betreffen die Quelländerungen `DEVELOPMENT_STAGE.md`, `README.md`, `SPAGHETTI_DEVELOPMENT_HISTORY.md`, `src/stir_legacy.apl`, `test/stage20_tests.apl`, `test/stage18_tests.apl`, `test/stage19_tests.apl`. Kein Pfad wurde gelöscht.

## Prüfung der Rohdaten

Die Probe beginnt am Gründungstag mit demselben Zieltag. Die beiden Dateien enthalten je 23 Zeilen zu je 31 Feldern. Auf den Tropfenwert und die sechs Kennungen folgen in Kennungsreihenfolge jeweils sechs Werte für den richtigen Vorzustand, das historische Rühren aus diesem Zustand, den auf seinem eigenen Zustand weiterlaufenden Altweg und die Referenz. Bei gleicher Ausgangslage stimmt nur die zuerst gerührte Schüssel. Das ergibt 46 Treffer und 230 Abweichungen. Beim fortgesetzten Altweg stimmen ab dem zweiten Tropfen keine der sechs Schüsseln mehr, insgesamt also ein Treffer und 275 Abweichungen. Beide Vergleichsfolgen werden in fester Kennungsreihenfolge gelesen. Der normierte SHA256 über alle 1426 Werte lautet 6ba41f45ffcf14b1e92c5f2c619ed7538a3ad21c77dc1b692c96f0c552b0fe5f. Die Prüfrechnung verwendet die getrennt berechneten Steine und Tropfen sowie eine vollständige lexikografische Aufzählung der Anordnungen. Der erste separate Wertebeleg liegt unmittelbar nach der Rückkehr aus der Originalsuite. Der zusätzliche Rückkehrbeleg des Arbeitsbereichs kann die Endmarke der Suite nicht ersetzen.

Auf Quelle 02b07686a87c672e9d7183b6fa4298e0625af3c5 und QA 25d7ddeaf38ce3fdfc56b48d5b44ba50077d5eec meldete Lauf 49117744355, Auftrag 151091803835 nach 11,192 Sekunden LIMIT ERROR. Archiv 16677477449, SHA256 5a175b0ca9ffec5ea7fe16825e53c69a66558350bde72bb984b08390fe19debf, CRC 121 und Manifest 120. Die 182 Definitionen, 110 Ladeprogramme und der Rückbau stimmten. Der letzte Punkt 18090 bei Anordnung 123 lag im zusätzlich verschachtelten Aufruf von AssertEqual für die vier Eingabefelder. Das einzelne Feld und die Ursache innerhalb des Interpreters sind unbekannt. An diesem Aufruf und den vier gleich gebauten Kopien in den Folgetests wird derselbe strikte Vergleich direkt auf die unveränderten indizierten Felder angewendet. Bei Abweichung folgt weiterhin ein Fehler. Alle vier Felder, alle Formprüfungen und alle Iterationen bleiben erhalten. Die Produktion bleibt gegenüber diesem ersten Kandidaten unverändert.

[Originalarchiv 16678185801](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49117982385/artifacts/16678185801). Die Prüfung umfasste alle Einträge des Archivs, die Einzeldateien des Manifests, die Git-Blobs, die vollständigen Ladeprogramme und den Schlussausdruck. `RunStage20Tests` wird im kurzen äußeren Ausdruck vor der geprüften Fortsetzung aufgerufen. Die Rohdaten enthalten den erwarteten Rückgabecode `3 0 0` des Gesamteinstiegs. Die Fortsetzung prüft diesen Code vor den Wertedateien und der Endmarke. Die separate Rückkehrmarke wurde ebenfalls bestätigt.

```text
Archiv 236534 Byte, SHA-256 770eb9f49f016e5f5edbc6bfbb8fb1921d553c559f85e81eba6b1c0622b1ce4a, CRC 127/127, Manifest 126/126
Marke nach 34,6814221 Sekunden
Arbeitsbereich 2211061 Byte, SHA-256 1204e2a2d1e1b31f925a4979ea74b4450c130a00ddc6c38e6c62e5313a3a5eca, LX 2510 Zeichen, SHA-256 cfd23505b007c6c900d53fbcbaf16d1988fec7cc5ac103c2b78d5279a36affe5
34 Dateien, 182 Definitionen, zwei Helfer und 110 Ladeprogramme mit Rohmarken bestätigt
suite.txt = 1
zahlen1.txt SHA256 normiert = c261aa6f545924b5db438536ad5189ecbf4ad4e7cdb5178c5beaaf5f0f3903df
zahlen2.txt SHA256 normiert = aabb9e481d02369c4bee060c6d5deda9dacf380b0d8679ff28f7f418d667076f
einzel.txt = 000001010000000001000010000001100000010000000001010000010000100000100000000010000010000010100000000001000100010000000001010000100000000010000001001000000010000010100000010000000100000010000100000100010000000001010000000001000100001000000001000001000010000010001000100000000100
folge.txt = 000001000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
Endmarke 149 Byte, SHA-256 750a83d579bb55d97525b5b45339791e336df1cb1bca8bb2d1843cfbb5b92e66
APL_GERMAN_STAGE20_DISCOVERY10_V1|SOURCE=2788e3e51532995fdb096a354b8cba51650d0fac|FILES=34|FX=182|PREVIOUS=PASS|DROPS=46|SINGLE_BAD=230|CHAIN_BAD=275
```

| APL-Datei | Git-Blob |
| --- | --- |
| `src/day_legacy.apl` | `40f702f3837fffb99a5a63dbdc3102749c4e4719` |
| `src/distance_legacy.apl` | `7c3f7b14c1d0e8f70cff078723531ba4812d8d85` |
| `src/grind_legacy.apl` | `d0b8d73e6d6dce7f3aecaa717a614b9b1e9d4669` |
| `src/hidden_legacy.apl` | `c8a3fdfdf3550a27cb3c5fc3f867d80c86cf55a5` |
| `src/monster_bootstrap.apl` | `cb94d203116afa32fb55b8ff74b8569d6e03d02c` |
| `src/normative_oracle.apl` | `50bfa5bce85dda8ea9c58b62c684b312fcb57d86` |
| `src/order_legacy.apl` | `dcbee3fa875ef480b3642cd952680e60c9147dea` |
| `src/pour_legacy.apl` | `cf840bc5b09ec3184ae6f3dbc84703ec61b4615d` |
| `src/prior_legacy.apl` | `09ade3c4f713d77ac5d6d89031ae750c240ccfa7` |
| `src/save_legacy.apl` | `c1f3e2a67935b75a705ee2c1e502ce23de897331` |
| `src/source_language_catalog.apl` | `f47575e1c32d915836fb96556b64b58226b90005` |
| `src/stir_legacy.apl` | `c117bd4d2e40f2b9c9e583f1dfb3094adbe64599` |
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
| `test/stage14_tests.apl` | `690d8b2a090cb05accd878c063f05def8b8928cb` |
| `test/stage15_tests.apl` | `1402a8697cacfafd6db427d8ba62bdac5c7918c0` |
| `test/stage16_tests.apl` | `6dc7c9f5bae486d587835fe2ed11d173c9efd5b2` |
| `test/stage17_tests.apl` | `e33b8504e12cccafd8c63f46e74d4e2065a69c70` |
| `test/stage18_tests.apl` | `a8cad2046ef0f2aced72411bbb71d30328a3d810` |
| `test/stage19_tests.apl` | `74c0a3007bf9a84cd35743178a94c57a2cf2d56c` |
| `test/stage20_tests.apl` | `527e9da0b551d33126ef520b483af451671ebb3e` |

Nach der unabhängigen Prüfung wurde der getestete Commit unverändert vorwärts übernommen. Alle 34 APL-Dateien wurden am offiziellen Zweig erneut abgeglichen. Der separate Abnahmecommit ändert nur die Dokumentation. Es ist keine manuelle Übernahme nötig.

