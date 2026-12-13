# Stufe 20 – DISCOVERY10

Quellstand `02b07686a87c672e9d7183b6fa4298e0625af3c5`, einziger Elternstand `0a524979ff48451a4215a9d0cdea6cf45632fc41`. Die geprüfte QA-Basis ist `eed3903124fc8d42b33b484575d53c8cfdf4ff7f`. Nur ein einmaliger automatischer Aufruf im eigenen Zweig. Der Aufruf von `RunStage20Tests` schließt die früheren Regressionen ein.

Die Probe beginnt am Gründungstag mit demselben Zieltag. Die beiden Dateien enthalten je 23 Zeilen zu je 31 Feldern. Auf den Tropfenwert und die sechs Kennungen folgen in Kennungsreihenfolge jeweils sechs Werte für den richtigen Vorzustand, das historische Rühren aus diesem Zustand, den auf seinem eigenen Zustand weiterlaufenden Altweg und die Referenz. Bei gleicher Ausgangslage stimmt nur die zuerst gerührte Schüssel. Das ergibt 46 Treffer und 230 Abweichungen. Beim fortgesetzten Altweg stimmen ab dem zweiten Tropfen keine der sechs Schüsseln mehr, insgesamt also ein Treffer und 275 Abweichungen. Beide Vergleichsfolgen werden in fester Kennungsreihenfolge gelesen. Der normierte SHA256 über alle 1426 Werte lautet 6ba41f45ffcf14b1e92c5f2c619ed7538a3ad21c77dc1b692c96f0c552b0fe5f. Die Prüfrechnung verwendet die getrennt berechneten Steine und Tropfen sowie eine vollständige lexikografische Aufzählung der Anordnungen. Der erste separate Wertebeleg liegt unmittelbar nach der Rückkehr aus der Originalsuite. Der zusätzliche Rückkehrbeleg des Arbeitsbereichs kann die Endmarke der Suite nicht ersetzen.

Der Ladeweg umfasst 34 APL-Dateien, 182 eindeutige Definitionen und 110 vollständige Rohmarken. Der unabhängige Prüfer liest die APL-Blobs aus Git, dekodiert die tatsächlich eingetragenen Anweisungen und prüft die Rohdateien. Prozessgrenze 600 Sekunden. Die Endmarke umfasst 149 ASCII-Byte ohne Zeilenende.

- `suite.txt` erwartet `1`
- `zahlen1.txt` enthält 713 Werte mit dem erwarteten SHA256 `c261aa6f545924b5db438536ad5189ecbf4ad4e7cdb5178c5beaaf5f0f3903df`
- `zahlen2.txt` enthält 713 Werte mit dem erwarteten SHA256 `aabb9e481d02369c4bee060c6d5deda9dacf380b0d8679ff28f7f418d667076f`
- `einzel.txt` erwartet `000001010000000001000010000001100000010000000001010000010000100000100000000010000010000010100000000001000100010000000001010000100000000010000001001000000010000010100000010000000100000010000100000100010000000001010000000001000100001000000001000001000010000010001000100000000100`
- `folge.txt` erwartet `000001000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000`

Die formale Abnahme erfolgt erst nach der unabhängigen Prüfung des Archivs.

Ein getrennter letzter Ausdruck schreibt ausschließlich den Rückkehrbeleg `LX_ZURUECK`. Damit kann der begrenzte Prozess bei einer bereits beendeten, fehlgeschlagenen Auswertung sofort geschlossen werden. Die Endmarke des Tests verbleibt im selben geschützten Ausdruck wie der Einstieg und alle Wertedateien. Fehlt nur einer dieser Nachweise oder der getrennte Rückkehrbeleg, scheitert die Prüfung. Die Obergrenze für den Prozess bleibt bei 600 Sekunden.

Nach Prüfung der vollständigen Ladezahl wird nur der Name des unveränderten Stufeneinstiegs in QASpurStart gespeichert. Die Startanweisung des Arbeitsbereichs führt genau einmal QASpurEC←⎕EC QASpurStart aus. Erst danach wird die Fortsetzung mit den strikten Prüfungen, Wertebelegen und der Endmarke dekodiert. Jede Abweichung von 3 0 0 verhindert die Abnahme. Der unabhängige Prüfer verlangt zusätzlich die vollständige dekodierte Rückgabe.


Der kurze Startausdruck verweist in der vorab abgeglichenen Vorlage auf einzelne Vektoren von Codepunkten. Der Prüfer kontrolliert die Reihenfolge, den einzigen Aufruf, alle Längen und Formen, die Namen, die Indizes und den Rückbau zum ursprünglichen Arbeitsbereich. Die so ermittelten Anweisungen durchlaufen danach dieselben Prüfungen gegen die gebundenen Git-Blobs.

In qaort.txt steht vor der Auswertung des Rückgabecodes die erreichte Positionsnummer der Regression von Stufe 19 und der zuletzt bearbeitete Schleifenindex. Nur die Kombination 19082 und 46 mit vollständigem Rückgabebeleg ist zulässig. Die Positionsmarken stehen ausschließlich in Testdateien. Alle alten Anweisungen sind in derselben Reihenfolge enthalten.

Der Prüfer liest die Originaldaten als nichtnegative ganze Dezimalzahlen mit höchstens 39 Ziffern und optionalem Suffix x. Für die Hashprüfung entfernt er ausschließlich das Suffix und vereinheitlicht die Abstände auf jeweils ein Leerzeichen. Die Einzelwerte und die positionsabhängigen Vergleiche werden getrennt geprüft.
