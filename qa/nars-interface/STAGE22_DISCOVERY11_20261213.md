# Stufe 22 – DISCOVERY11

Quellstand `855d9ac5a9b5f26c81e5cfb4fef2084724fb4330`, einziger Elternstand `2a0532b5bec64077e0944c4fbcfd43e0d3b76bfc`. Die geprüfte QA-Basis ist `4fc0493d2a5f62da312664f9a35870d79df2cab4`. Nur ein einmaliger automatischer Aufruf im eigenen Zweig. Der Aufruf von `RunStage22Tests` schließt die früheren Regressionen ein.

Für den Gründungstag als Ausgangs- und Zieltag liefert Tropfen 46 die Kennungen 4, 5, 2, 3, 6, 1. Jede der zwölf Runden verwendet nach A1 für die Ordnung und für den Mischterm denselben gespeicherten Betrag aus der Summe der sechs alten Inhalte zuzüglich 149 mal Rundennummer. Die einbasierten Ränge sind 491, 671, 438, 116, 200, 69, 231, 127, 384, 526, 500 und 116. Der alte Weg ersetzt die Tropfenfolge durch die jeweilige Nachrührordnung. In allen zwölf Runden weicht die vollständige Ordnung ab. Von 72 Einzelpositionen stimmen zehn zufällig. Die 312 Zahlen umfassen je Runde den gespeicherten Betrag, den Rang, sechs Kennungen der Runde, sechs Schüsselinhalte in Kennungsfolge, sechs tatsächlich erhaltene und sechs vorgeschriebene Kennungen. Die letzte Rundensortierung lautet 1, 6, 5, 2, 4, 3. Alle 72 Schüsselinhalte müssen trotz des Verlusts der ursprünglichen Reihenfolge richtig sein. Der erste separate Wertebeleg liegt unmittelbar nach der Rückkehr aus der Originalsuite. Der zusätzliche Rückkehrbeleg des Arbeitsbereichs kann die Endmarke der Suite nicht ersetzen.

Der Ladeweg umfasst 37 APL-Dateien, 195 eindeutige Definitionen und 123 vollständige Rohmarken. Der unabhängige Prüfer liest die APL-Blobs aus Git, dekodiert die tatsächlich eingetragenen Anweisungen und prüft die Rohdateien. Prozessgrenze 600 Sekunden. Die Endmarke umfasst 147 ASCII-Byte ohne Zeilenende.

- `suite.txt` erwartet `1`
- `zahlen1.txt` enthält 312 Werte mit dem erwarteten SHA256 `070d76cb482297932f66c7153933480a2ed74565f8ce834edf165e13c5a526cb`
- `umgestellt.txt` erwartet `513624635412451632165243253164146325264315214356416532526341516243165243`
- `vergleich.txt` erwartet `000000000000110000000000010010000100000100000100100000000101000000000000`
- `tropfen.txt` erwartet `452361`
- `ausgang.txt` erwartet `165243`

Die formale Abnahme erfolgt erst nach der unabhängigen Prüfung des Archivs.

Ein getrennter letzter Ausdruck schreibt ausschließlich den Rückkehrbeleg `LX_ZURUECK`. Damit kann der begrenzte Prozess bei einer bereits beendeten, fehlgeschlagenen Auswertung sofort geschlossen werden. Die Endmarke des Tests verbleibt im selben geschützten Ausdruck wie der Einstieg und alle Wertedateien. Fehlt nur einer dieser Nachweise oder der getrennte Rückkehrbeleg, scheitert die Prüfung. Die Obergrenze für den Prozess bleibt bei 600 Sekunden.

Nach Prüfung der vollständigen Ladezahl wird nur der Name des unveränderten Stufeneinstiegs in QASpurStart gespeichert. Die Startanweisung des Arbeitsbereichs führt genau einmal QASpurEC←⎕EC QASpurStart aus. Erst danach wird die Fortsetzung mit den strikten Prüfungen, Wertebelegen und der Endmarke dekodiert. Jede Abweichung von 3 0 0 verhindert die Abnahme. Der unabhängige Prüfer verlangt zusätzlich die vollständige dekodierte Rückgabe.


Der kurze Startausdruck verweist in der vorab abgeglichenen Vorlage auf einzelne Vektoren von Codepunkten. Der Prüfer kontrolliert die Reihenfolge, den einzigen Aufruf, alle Längen und Formen, die Namen, die Indizes und den Rückbau zum ursprünglichen Arbeitsbereich. Die so ermittelten Anweisungen durchlaufen danach dieselben Prüfungen gegen die gebundenen Git-Blobs.

In qaort.txt steht vor der Auswertung des Rückgabecodes die erreichte Positionsnummer der Regression von Stufe 19 und der zuletzt bearbeitete Schleifenindex. Nur die Kombination 19082 und 46 mit vollständigem Rückgabebeleg ist zulässig. Die Positionsmarken stehen ausschließlich in Testdateien. Alle alten Anweisungen sind in derselben Reihenfolge enthalten.

Der Prüfer liest die Originaldaten als nichtnegative ganze Dezimalzahlen mit höchstens 39 Ziffern und optionalem Suffix x. Für die Hashprüfung entfernt er ausschließlich das Suffix und vereinheitlicht die Abstände auf jeweils ein Leerzeichen. Die Einzelwerte und die positionsabhängigen Vergleiche werden getrennt geprüft.
