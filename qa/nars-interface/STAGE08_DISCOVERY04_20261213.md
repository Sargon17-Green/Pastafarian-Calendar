# Stufe 8 – DISCOVERY04

Quellstand `a7b4518ab6ca2d06aede166fb5217529b0a1066f`, einziger Elternstand `5f09631c3a5f1e5211fd04285a7fc938187625af`. Die geprüfte QA-Basis ist `f66d8186e112d65240add2c0b7fd66df0dd1fb51`. Nur ein einmaliger automatischer Aufruf im eigenen Zweig. Der Aufruf von `RunStage08Tests` schließt die früheren Regressionen ein.

Die alte Schleife verwendet die geänderten Werte sofort. Die ersten drei Proben enthalten je fünf Wahrheitswerte für den Startvektor sowie für die zweite Zeile des Altwegs (378, 1434, 3780, 9932, 25047) und der Referenz (378, 1073, 2375, 6195, 10493). Die letzte Probe prüft alle 230 Stellen zeilenweise. Erwartet werden sechs Übereinstimmungen am Anfang und danach 224 Unterschiede. Diese Erwartung wird erst durch den nativen Vergleich bestätigt.

Der Ladeweg umfasst 16 APL-Dateien, 118 eindeutige Definitionen und 46 vollständige Rohmarken. Der unabhängige Prüfer liest die APL-Blobs aus Git, dekodiert die tatsächlich eingetragenen Anweisungen und prüft die Rohdateien. Prozessgrenze 600 Sekunden. Die Endmarke umfasst 140 ASCII-Byte ohne Zeilenende.

- `start.txt` erwartet `11111`
- `alt.txt` erwartet `11111`
- `referenz.txt` erwartet `11111`
- `gleichheit.txt` erwartet `11111100000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000`

Die formale Abnahme erfolgt erst nach der unabhängigen Prüfung des Archivs.
