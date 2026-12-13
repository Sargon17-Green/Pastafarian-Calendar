# Stufe 2 — DISCOVERY01: isolierter Native-Nachweis

Quellkandidat `e1189177812565f1af07bd58b5c2f8e44a421591`, Eltern `5302ebbf8475976e2502a0591f1721dbc2a4f3a2`. Fünf abgenommene Bootstrap-Dateien unverändert; zwei neue APL-Dateien, drei Dokumente. Kein PATCH01. Die Originaltests laufen einmal im notwendigen Stufe-2-Gesamttest, nicht als Wiederholung der abgeschlossenen Stufe 1.

99 Definitionen, 27 Rohmarken, unveränderte gesperrte Laufzeit, 600 Sekunden Prozessgrenze. RunStage02Tests ruft zuerst RunStage01Tests auf. Drei Gleichheitsregressionen für M, 2M, 3M müssen scheitern; M+1 muss bestehen. Drei zusätzliche native Wertebelege: Altwert 0/1/sonst 2 (0001), Referenz M/1/sonst 2/1/0 (2221), Gleichheit (0001). Der unabhängige Prüfer dekodiert die 99 Definitionen und beide Helfer, prüft Rohmarken, Wertebelege, Abschluss, SHA-Bindung und Prozessgrenze. Keine Abnahme durch den Runner, kein Hauptzweig, keine Zusammenführung oder Veröffentlichung.
