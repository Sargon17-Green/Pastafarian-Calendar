# Stufe 12 – DISCOVERY06

Quellstand `73d985d612b8441de375b868d0cfdebf6644ea28`, einziger Elternstand `68190bf23842444f174392c99c826d4a1bb056d3`. Die geprüfte QA-Basis ist `413794a18c56a8796c53a5487c9105ec91ef8003`. Nur ein einmaliger automatischer Aufruf im eigenen Zweig. Der Aufruf von `RunStage12Tests` schließt die früheren Regressionen ein.

Für das Gründungspaar werden die 46 sichtbaren Positionen mit Rückgriffen 1, 3 und 7 in dieser Reihenfolge geprüft. Eine Eins bezeichnet einen gleichen Wert. Null bezeichnet den erfassten Fehler beim identischen direkten Index. Zwei bezeichnet eine nachgewiesene Wertabweichung. Erwartet werden 127 Übereinstimmungen und 11 Indexfehler. Die zweite Probe zeichnet unabhängig die sieben Rückgabetypen von ⎕EC für Position 0 bis −6 sowie den Wert bei Position 1 im Vektor der Zahlen 1 bis 46 auf.

Der Ladeweg umfasst 22 APL-Dateien, 134 eindeutige Definitionen und 62 vollständige Rohmarken. Der unabhängige Prüfer liest die APL-Blobs aus Git, dekodiert die tatsächlich eingetragenen Anweisungen und prüft die Rohdateien. Prozessgrenze 600 Sekunden. Die Endmarke umfasst 143 ASCII-Byte ohne Zeilenende.

- `verlauf.txt` erwartet `000100100110110110110111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111`
- `grenzen.txt` erwartet `00000001`

Die formale Abnahme erfolgt erst nach der unabhängigen Prüfung des Archivs.
