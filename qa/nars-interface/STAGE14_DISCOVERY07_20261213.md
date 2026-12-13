# Stufe 14 – DISCOVERY07

Quellstand `a8f6ce8353990ab5404524616acbc6398c002359`, einziger Elternstand `283c93cbb3e6bf52fb53cdd7a1d518d34cc29723`. Die geprüfte QA-Basis ist `d29d06d59eca4595f86b67af1743b74825fae806`. Nur ein einmaliger automatischer Aufruf im eigenen Zweig. Der Aufruf von `RunStage14Tests` schließt die früheren Regressionen ein.

Die elf Datenzeilen stehen an den logischen Positionen 0 bis 10. Der APL-Indexursprung bleibt 1. Die Zeilenprobe muss den ersten Eintrag bei Index 0 finden, zehn verschobene Einträge melden und am Index 11 den Fehler erfassen. Die Tropfenprobe prüft den Startwert, zehn durchlaufene Mahlgänge und das Scheitern der vollständigen Berechnung. Die Grenzprobe vergleicht die fünf Werte der ersten und letzten Datenzeile einzeln und erfasst den Ergebnistyp von ⎕EC für den folgenden Zugriff.

Der Ladeweg umfasst 25 APL-Dateien, 146 eindeutige Definitionen und 74 vollständige Rohmarken. Der unabhängige Prüfer liest die APL-Blobs aus Git, dekodiert die tatsächlich eingetragenen Anweisungen und prüft die Rohdateien. Prozessgrenze 600 Sekunden. Die Endmarke umfasst 140 ASCII-Byte ohne Zeilenende.

- `zeilen.txt` erwartet `122222222220`
- `tropfen.txt` erwartet `111111111110`
- `grenzen.txt` erwartet `11111111110`

Die formale Abnahme erfolgt erst nach der unabhängigen Prüfung des Archivs.
