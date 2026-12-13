# Stufe 22 – DISCOVERY11 am 13.12.2026

**Abgenommen (EXPECTED_RED).** Alle 72 Schüsselinhalte stimmen. Die historische Ausgabe überschreibt die Reihenfolge von Tropfen 46 in allen zwölf Runden. 62 der 72 Kennungen stehen dadurch an der falschen Position.

## Geprüfter Stand

- PC-BRANCH-APL-GERMAN auf APL+Deutsch. Der [Quellkandidat](https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/855d9ac5a9b5f26c81e5cfb4fef2084724fb4330) hat den einzigen Elternstand `2a0532b5bec64077e0944c4fbcfd43e0d3b76bfc` und den Baum `c3d9aea41c61b69763c54b70c27e397d7a3c1c2d`.
- [Getrennte QA](https://github.com/Sargon17-Green/Pastafarian-Calendar/blob/d1cda64ff6866759e0a9afb7a2d3b91699b576b8/qa/nars-interface/STAGE22_DISCOVERY11_20261213.md). Namensprüfungen für [Quelle](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49119031292) und [QA](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49119073724) bestanden.
- [Lauf 49119073793, Job 151095969692](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49119073793/job/151095969692), Versuch 1, erfolgreich. Der Checkout im Protokoll entspricht `d1cda64ff6866759e0a9afb7a2d3b91699b576b8`. NARS2000 0.5.14.11, vier Laufzeitdateien und Schriftart geprüft. Die Marke erschien vor der Grenze von 600 Sekunden. Der Interpreter wurde anschließend beendet.
- Gegenüber der vorherigen Abnahme betreffen die Quelländerungen `DEVELOPMENT_STAGE.md`, `README.md`, `SPAGHETTI_DEVELOPMENT_HISTORY.md`, `src/post_stir_legacy.apl`, `test/stage22_tests.apl`. Kein Pfad wurde gelöscht.

## Prüfung der Rohdaten

Für den Gründungstag als Ausgangs- und Zieltag liefert Tropfen 46 die Kennungen 4, 5, 2, 3, 6, 1. Jede der zwölf Runden verwendet nach A1 für die Ordnung und für den Mischterm denselben gespeicherten Betrag aus der Summe der sechs alten Inhalte zuzüglich 149 mal Rundennummer. Die einbasierten Ränge sind 491, 671, 438, 116, 200, 69, 231, 127, 384, 526, 500 und 116. Der alte Weg ersetzt die Tropfenfolge durch die jeweilige Nachrührordnung. In allen zwölf Runden weicht die vollständige Ordnung ab. Von 72 Einzelpositionen stimmen zehn zufällig. Die 312 Zahlen umfassen je Runde den gespeicherten Betrag, den Rang, sechs Kennungen der Runde, sechs Schüsselinhalte in Kennungsfolge, sechs tatsächlich erhaltene und sechs vorgeschriebene Kennungen. Die letzte Rundensortierung lautet 1, 6, 5, 2, 4, 3. Alle 72 Schüsselinhalte müssen trotz des Verlusts der ursprünglichen Reihenfolge richtig sein. Der erste separate Wertebeleg liegt unmittelbar nach der Rückkehr aus der Originalsuite. Der zusätzliche Rückkehrbeleg des Arbeitsbereichs kann die Endmarke der Suite nicht ersetzen.

[Originalarchiv 16678521421](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49119073793/artifacts/16678521421). Die Prüfung umfasste alle Einträge des Archivs, die Einzeldateien des Manifests, die Git-Blobs, die vollständigen Ladeprogramme und den Schlussausdruck. `RunStage22Tests` wird im kurzen äußeren Ausdruck vor der geprüften Fortsetzung aufgerufen. Die Rohdaten enthalten den erwarteten Rückgabecode `3 0 0` des Gesamteinstiegs. Die Fortsetzung prüft diesen Code vor den Wertedateien und der Endmarke. Die separate Rückkehrmarke wurde ebenfalls bestätigt.

```text
Archiv 236832 Byte, SHA-256 cbdac026550099bb550f692512dc7907aff3037b7b42b7d31e5a6cc029a686b5, CRC 141/141, Manifest 140/140
Marke nach 25,2674878 Sekunden
Arbeitsbereich 2358264 Byte, SHA-256 ddabf440b5ba6008b8d64027f4a051ba510d1d25fe5728223739b7aba04ac6cf, LX 2796 Zeichen, SHA-256 9a43f567ced6c41c4363ec088818c16646b716a84fc90d609fbaedfafc982f7f
37 Dateien, 195 Definitionen, zwei Helfer und 123 Ladeprogramme mit Rohmarken bestätigt
suite.txt = 1
zahlen1.txt SHA256 normiert = 070d76cb482297932f66c7153933480a2ed74565f8ce834edf165e13c5a526cb
umgestellt.txt = 513624635412451632165243253164146325264315214356416532526341516243165243
vergleich.txt = 000000000000110000000000010010000100000100000100100000000101000000000000
tropfen.txt = 452361
ausgang.txt = 165243
Endmarke 147 Byte, SHA-256 471515eb7c875ae6e8a42d6b39441ca038c6f3ddf62a61714a7f34532ba3cb9c
APL_GERMAN_STAGE22_DISCOVERY11_V1|SOURCE=855d9ac5a9b5f26c81e5cfb4fef2084724fb4330|FILES=37|FX=195|PREVIOUS=PASS|STIRS=12|ORDER46=452361|LOST=165243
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
| `src/post_stir_legacy.apl` | `9e975db3a1a8553935d9b2d138bb881ece874dbc` |
| `src/pour_legacy.apl` | `cf840bc5b09ec3184ae6f3dbc84703ec61b4615d` |
| `src/prior_legacy.apl` | `09ade3c4f713d77ac5d6d89031ae750c240ccfa7` |
| `src/save_legacy.apl` | `c1f3e2a67935b75a705ee2c1e502ce23de897331` |
| `src/source_language_catalog.apl` | `f47575e1c32d915836fb96556b64b58226b90005` |
| `src/stir_legacy.apl` | `2b8dc9cb53cf63d3498ae8472afda6ef767760a2` |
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
| `test/stage20_tests.apl` | `f462752a7b2c7657ff12031593fb9b206b09da92` |
| `test/stage21_tests.apl` | `1e05b199b2a759aafcadb704612159cd9cdbb077` |
| `test/stage22_tests.apl` | `cefa02d56db7ac795fe11afbc7b76123910162a3` |

Nach der unabhängigen Prüfung wurde der getestete Commit unverändert vorwärts übernommen. Alle 37 APL-Dateien wurden am offiziellen Zweig erneut abgeglichen. Der separate Abnahmecommit ändert nur die Dokumentation. Es ist keine manuelle Übernahme nötig.

