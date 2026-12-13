# Stufe 16 – DISCOVERY08

Quellstand `7bd8a92f1f068b82d6963ee045a1217a0c032264`, einziger Elternstand `c553c5c152e6d28b4bbd51906a49e3c66e24f56a`. Die geprüfte QA-Basis ist `9c1af9e309cfbf8f9ae274f580fcb7813dbf1fc1`. Nur ein einmaliger automatischer Aufruf im eigenen Zweig. Der Aufruf von `RunStage16Tests` schließt die früheren Regressionen ein.

Die 720 gültigen Ränge des Altwegs von 0 bis 719 müssen die 720 lexikografischen Ordnungen liefern. Beim aktiven Aufruf mit den Werten 1 bis 719 wird jeweils die folgende Ordnung erwartet. Bei 720 muss der Aufruf scheitern. Getrennte Kontrollen erfassen die drei Grenzfolgen und die beiden Fehlerrückgaben für 720 und 1440. Der erste separate Wertebeleg liegt unmittelbar nach der Rückkehr aus der Originalsuite. Der zusätzliche Rückkehrbeleg des Arbeitsbereichs kann die Endmarke der Suite nicht ersetzen.

### Getrennte Vorbefunde

[Lauf 49111756784](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49111756784/job/151072906149) auf QA `3c2aa285b8ebb1427a1b3562ccb927b638251249` endete nach 27,275 Sekunden mit Rückkehrbeleg ohne erste Suitequittung und ohne Endmarke. [Archiv 16674204926](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49111756784/artifacts/16674204926), 185294 Byte, SHA256 59ecd8039bbe2a30418aa747285ff59145544fd5d863d3f9eed84a02fa7592af, CRC 92/92, Manifest 91/91. 156 Definitionen und 84 Rohmarken stimmten.

[Diagnose 49112060644](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49112060644/job/151073890711) auf `c9259e587f4ad32ea4a71ec24ca5976e9f47cca9` mit derselben Quelle und identischen Ladeprogrammen. [Archiv 16675581615](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49112060644/artifacts/16675581615), 200235 Byte, SHA256 6cf152b9c785c0cc72e53ed1e390bed644c8b31c530d3fc7838ba66ede06cf6f, CRC 114/114 und Manifest 113/113. Die 22 Phasen lieferten unter anderem `2 0 0 720 719 0`. Die getrennte Schleife erreichte Rang 720 und die Testkopie ihre letzte Anweisung. Die Ursache des ersten Abbruchs ist offen. Der äußere Beobachter prüft deshalb zusätzlich den Rückgabecode der gesamten gemeinsamen Auswertung.

Der Ladeweg umfasst 28 APL-Dateien, 156 eindeutige Definitionen und 84 vollständige Rohmarken. Der unabhängige Prüfer liest die APL-Blobs aus Git, dekodiert die tatsächlich eingetragenen Anweisungen und prüft die Rohdateien. Prozessgrenze 600 Sekunden. Die Endmarke umfasst 139 ASCII-Byte ohne Zeilenende.

- `suite.txt` erwartet `1`
- `alt.txt` erwartet `111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111`
- `aktiv.txt` erwartet `222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222220`
- `folgen.txt` erwartet `123456123465654321`
- `fehler.txt` erwartet `00`

Die formale Abnahme erfolgt erst nach der unabhängigen Prüfung des Archivs.

Ein getrennter letzter Ausdruck schreibt ausschließlich den Rückkehrbeleg `LX_ZURUECK`. Damit kann der begrenzte Prozess bei einer bereits beendeten, fehlgeschlagenen Auswertung sofort geschlossen werden. Die Endmarke des Tests verbleibt im selben geschützten Ausdruck wie der Einstieg und alle Wertedateien. Fehlt nur einer dieser Nachweise oder der getrennte Rückkehrbeleg, scheitert die Prüfung. Die Obergrenze für den Prozess bleibt bei 600 Sekunden.

Ein äußerer Beobachter erfasst den Ergebnistyp des inneren Aufrufs, die beiden Nummern des Fehlertyps und die letzte Position. Position 1 liegt vor der Suite, 2 nach der Rückkehr aus der Suite und 3 nach dem ersten Beleg. Nur ein erfolgreicher Ergebnistyp mit Fehlertyp 0 0 und Position 3 ist zulässig. Alle bisherigen Bedingungen bleiben erhalten.
