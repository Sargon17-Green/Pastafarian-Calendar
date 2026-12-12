# Stufe 1 — Eigentümerentscheidung 17 und Formflicken (12.12.2026)

PROJECT_ID=PC-BRANCH-APL-GERMAN
QUELLBASIS=b93ba0b9e4e15ba8fa7903b8bff827763b39507c
QUELLKANDIDAT=48dc9ae6d46f2d29c659eea58ddb18fc47f03cdd
QUELLZWEIG=qa/apl-de-stage01-formflicken-quelle-20261212
STAGE01=NOT_ACCEPTED
LAST_COMPLETED_STAGE=0

Die Eigentümerentscheidung beseitigt die vorherige inhaltliche Sperre: nachgewiesene Probleme reparieren und die Arbeit fortsetzen, mit lokalen Altlastenflicken oder Monkey-Patches statt Neuentwurf. Die Regeln der Rolle, ursprüngliche Algorithmen, unabhängige Prüfungen, Ressourcen- und Abnahmeschranken bleiben verbindlich.

Exakt zwei Quellpfade, dreizehn diagnostizierte Stellen. Vier falsche Formvergleiche (39,130,315,316) werden streng als Formvergleich geprüft. Sechs alte Prädikataufrufe (59,60,73,74,79,80) bleiben erhalten; je eine lokale Form-, Rang-, Typ- und Wertschleuse, anschließendes Entpacken und Rückvergleich, danach die ursprüngliche Assertion und Beschriftung. Keine globale Lockerung. Drei Jahresaufrufe (563,603,625) bewahren den alten Einerelementvektor der Zeilenzahl und führen ihn über eine strenge skalare Schleuse zur unveränderten ChooseRank-Funktion. Kein neuer Wahlalgorithmus, kein Weglassen der bisherigen Berechnung, keine Änderung der Sortierung. Fünf Dateien, 95 Namen in gleicher Reihenfolge; Quellkandidat zwei veränderte Blobs, drei unverändert. Historische Quelle und getrennte Diagnosebelege bleiben erhalten. Namenssperre 48997156101 erfolgreich. Bericht der Diagnose: https://github.com/Sargon17-Green/Pastafarian-Calendar/blob/56e7bfb9abd2a2aacd383de7190be51b724bde84/qa/nars-interface/STAGE01_REFERENZ_JAHR_20261212.md

Ein neuer isolierter QA-Transport nutzt den bereits vorhandenen 23-Teil-Importer mit exaktem Quellkandidaten. Der alte Quellenlader prüft zuerst alle bisherigen Bindungen, dann prüft der schmale Adapter die fünf neuen Blobs und das identische Namensinventar. Der originale Einstieg RunStage01Tests, keine Diagnosekopie, wird nach den 95 namensgeprüften FX ausgeführt. Die Abschlussmarke bleibt an den Kandidaten gebunden und wird ausschließlich danach in derselben kontrollierten APL-Anweisung geschrieben. Die unabhängige Prüfung liest die echten 23 Rohmarken und die exakt 113 Bytes; ein grüner Workflow allein ist keine Abnahme. 600 s Native, Windows-VM, keine weiteren Läufe derselben Quelle ohne neuen Grund. Keine Zusammenführung, keine Veröffentlichung, kein Stage2. Die Freigabe des eigentlichen Zweigs erfolgt erst nach bewerteten Nachweisen. Native noch nicht ausgeführt bei Erstellung.
