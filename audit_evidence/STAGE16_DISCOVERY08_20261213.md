# Stufe 16 – DISCOVERY08 am 13.12.2026

**Abgenommen (EXPECTED_RED).** Alle 720 gültigen Altränge stimmen mit der unabhängigen Referenz überein. Der historische Aufruf liefert bei 1 bis 719 die jeweils nächste Ordnung. Bei 720 und 1440 erreicht er den unzulässigen Rang 720.

## Geprüfter Stand

- PC-BRANCH-APL-GERMAN auf APL+Deutsch. Der [Quellkandidat](https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/7bd8a92f1f068b82d6963ee045a1217a0c032264) hat den einzigen Elternstand `c553c5c152e6d28b4bbd51906a49e3c66e24f56a` und den Baum `0471e5c300ef0a06ae7f0c5eefb166978f5f919c`.
- [Getrennte QA](https://github.com/Sargon17-Green/Pastafarian-Calendar/blob/a0adbad5bf46251552aecb18115e236cb10748be/qa/nars-interface/STAGE16_DISCOVERY08_20261213.md). Namensprüfungen für [Quelle](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49111729940) und [QA](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49113331448) bestanden.
- [Lauf 49113331469, Job 151077898518](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49113331469/job/151077898518), Versuch 1, erfolgreich. Der Checkout im Protokoll entspricht `a0adbad5bf46251552aecb18115e236cb10748be`. NARS2000 0.5.14.11, vier Laufzeitdateien und Schriftart geprüft. Die Marke erschien vor der Grenze von 600 Sekunden. Der Interpreter wurde anschließend beendet.
- Gegenüber der vorherigen Abnahme betreffen die Quelländerungen `DEVELOPMENT_STAGE.md`, `README.md`, `SPAGHETTI_DEVELOPMENT_HISTORY.md`, `src/order_legacy.apl`, `test/stage16_tests.apl`. Kein Pfad wurde gelöscht.

## Prüfung der Rohdaten

Die 720 gültigen Ränge des Altwegs von 0 bis 719 müssen die 720 lexikografischen Ordnungen liefern. Beim aktiven Aufruf mit den Werten 1 bis 719 wird jeweils die folgende Ordnung erwartet. Bei 720 muss der Aufruf scheitern. Getrennte Kontrollen erfassen die drei Grenzfolgen und die beiden Fehlerrückgaben für 720 und 1440. Der erste separate Wertebeleg liegt unmittelbar nach der Rückkehr aus der Originalsuite. Der zusätzliche Rückkehrbeleg des Arbeitsbereichs kann die Endmarke der Suite nicht ersetzen.

### Getrennte Vorbefunde

[Lauf 49111756784](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49111756784/job/151072906149) auf QA `3c2aa285b8ebb1427a1b3562ccb927b638251249` endete nach 27,275 Sekunden mit Rückkehrbeleg ohne erste Suitequittung und ohne Endmarke. [Archiv 16674204926](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49111756784/artifacts/16674204926), 185294 Byte, SHA256 59ecd8039bbe2a30418aa747285ff59145544fd5d863d3f9eed84a02fa7592af, CRC 92/92, Manifest 91/91. 156 Definitionen und 84 Rohmarken stimmten.

[Diagnose 49112060644](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49112060644/job/151073890711) auf `c9259e587f4ad32ea4a71ec24ca5976e9f47cca9` mit derselben Quelle und identischen Ladeprogrammen. [Archiv 16675581615](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49112060644/artifacts/16675581615), 200235 Byte, SHA256 6cf152b9c785c0cc72e53ed1e390bed644c8b31c530d3fc7838ba66ede06cf6f, CRC 114/114 und Manifest 113/113. Die 22 Phasen lieferten unter anderem `2 0 0 720 719 0`. Die getrennte Schleife erreichte Rang 720 und die Testkopie ihre letzte Anweisung. Die Ursache des ersten Abbruchs ist offen. Der äußere Beobachter prüft deshalb zusätzlich den Rückgabecode der gesamten gemeinsamen Auswertung.

[Lauf 49112365483](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49112365483/job/151074868705), QA `c39e17d576c804f7789e8ea55718264a8e229ee0` auf derselben Quelle. [Archiv 16675511736](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49112365483/artifacts/16675511736), 187177 Byte, SHA256 020ca8a32d46e0310bb9ec463f14aee069fbd4b613adb79fc9f33a7034ac27aa, CRC 94/94, Manifest 93/93. Die 156 Definitionen und 84 Ladeprogramme samt Marken stimmten. Die Rückgabe `0 0 0 1` und der vollständige dekodierte Text belegen LIMIT ERROR vor der Rückkehr aus der Suite nach 26,434 Sekunden. Die 600-Sekunden-Grenze wurde nicht erreicht.

Die [Kettendiagnose 49112721223](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49112721223/job/151075975590) auf `2e742ed6fdc621742187fb65b594152141fbc451` meldete `3 0 0 16 720 20`. Die Kopien erreichten unter denselben 156 Originaldefinitionen Stufe 16, Rang 720, Zeile 20. [Archiv 16674799620](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49112721223/artifacts/16674799620), 224054 Byte, SHA256 4f5eb46715f11294672105e1b358ea8fe059dccb48996a085588e7d1ad3d6d53, CRC 111/111 und Manifest 110/110. Dies allein belegt keine Abnahme. Die tatsächliche interne Grenze ist ungeklärt. Die QA erfasst deshalb die Rückgabe des ursprünglichen Gesamteinstiegs als einzelnen Ausdruck. Der Ergebnistyp 3 und das Fehlerpaar 0 0 sind vor allen nachfolgenden Belegen zwingend.

Der [Einzelaufruf 49113001266](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49113001266/job/151076858866) auf QA `aedd902a2c00a3de74f99963bb775174962fad86` lieferte nach 22,657 Sekunden erneut LIMIT ERROR im Aufruf von RunStage16Tests. [Archiv 16675642987](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49113001266/artifacts/16675642987), 186011 Byte, SHA256 415342b7492c690d75c63e53fd3043f80565df7c1fc595ab20318f7b6e88504d, CRC 94/94 und Manifest 93/93. Alle Ladebelege stimmten. Die Länge des inneren Ausdrucks allein erklärt das Verhalten nicht. Die neue QA hält deshalb auch den umgebenden Aufruf kurz und vergleicht die zuvor abgelegte Fortsetzung vollständig mit allen erwarteten Anweisungen. Sie fordert weiterhin einen fehlerfreien Gesamteinstieg, jede Rohdatei und die genaue Endmarke.

[Originalarchiv 16675877843](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49113331469/artifacts/16675877843). Die Prüfung umfasste alle Einträge des Archivs, die Einzeldateien des Manifests, die Git-Blobs, die vollständigen Ladeprogramme und den Schlussausdruck. `RunStage16Tests` wird im kurzen äußeren Ausdruck vor der geprüften Fortsetzung aufgerufen. Die Rohdaten enthalten den erwarteten Rückgabecode `3 0 0` des Gesamteinstiegs. Die Fortsetzung prüft diesen Code vor den Wertedateien und der Endmarke. Die separate Rückkehrmarke wurde ebenfalls bestätigt.

```text
Archiv 187849 Byte, SHA-256 2c312730ebd184558dca3723408244fea948430e1286902bb4cabb56f6e3ce8b, CRC 100/100, Manifest 99/99
Marke nach 24,922208 Sekunden
Arbeitsbereich 1884701 Byte, SHA-256 eb31087e3055064ef7cb0503b6ad2a9361af2d08532479ae0ff4b0777417d477, LX 1254770 Zeichen, SHA-256 685560b917544adddc109574d578ccb10317f6042d169e20d508a8ede7b02b5e
28 Dateien, 156 Definitionen, zwei Helfer und 84 Ladeprogramme mit Rohmarken bestätigt
suite.txt = 1
alt.txt = 111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111
aktiv.txt = 222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222220
folgen.txt = 123456123465654321
fehler.txt = 00
Endmarke 139 Byte, SHA-256 2aba3bbaee1dbac30608d17d4d2f9fef5dc336dd443823f7de69326e11d1cc5b
APL_GERMAN_STAGE16_DISCOVERY08_V1|SOURCE=7bd8a92f1f068b82d6963ee045a1217a0c032264|FILES=28|FX=156|PREVIOUS=PASS|OLD=720|SHIFT=719|ERROR=720
```

| APL-Datei | Git-Blob |
| --- | --- |
| `src/day_legacy.apl` | `40f702f3837fffb99a5a63dbdc3102749c4e4719` |
| `src/distance_legacy.apl` | `7c3f7b14c1d0e8f70cff078723531ba4812d8d85` |
| `src/grind_legacy.apl` | `d0b8d73e6d6dce7f3aecaa717a614b9b1e9d4669` |
| `src/hidden_legacy.apl` | `c8a3fdfdf3550a27cb3c5fc3f867d80c86cf55a5` |
| `src/monster_bootstrap.apl` | `cb94d203116afa32fb55b8ff74b8569d6e03d02c` |
| `src/normative_oracle.apl` | `50bfa5bce85dda8ea9c58b62c684b312fcb57d86` |
| `src/order_legacy.apl` | `1ddc1bea22ae431d754c4620f0c5406a29bd91e1` |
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
| `test/stage14_tests.apl` | `690d8b2a090cb05accd878c063f05def8b8928cb` |
| `test/stage15_tests.apl` | `0d543db6916dfac0ed98fc8ec67bd77e8692e3fb` |
| `test/stage16_tests.apl` | `7635965935ecd7da02f4b240a92d9470f8a30493` |

Nach der unabhängigen Prüfung wurde der getestete Commit unverändert vorwärts übernommen. Alle 28 APL-Dateien wurden am offiziellen Zweig erneut abgeglichen. Der separate Abnahmecommit ändert nur die Dokumentation. Es ist keine manuelle Übernahme nötig.

