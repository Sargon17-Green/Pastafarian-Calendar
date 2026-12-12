# Stufe 1 – Abschluss der isolierten Besitztests am 12.12.2026

Die Diagnosekopie kehrte nach allen 65 Anweisungen regulär zurück. Der Originaleinstieg blieb in diesem Lauf unberührt. Die Stufe bleibt offen (0/55).

## Befund und Korrektur

Im [Vorlauf](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48977858009/artifacts/16617764566) waren 97 Definitionszeilen vorgesehen. Acht Teile enthielten je zwölf Zeilen. Die letzte Zuweisung von `QAS01OwnershipTracePart08` enthielt nur einen geklammerten Zeichenvektor. Beim Verketten entstanden 96 + 56 = 152 Elemente. Genau 152 weist `trace_def_count.txt` aus. Deshalb reichte die vollständig übertragene Zeichenfolge allein als Beleg für die auszuführende Zeile nicht aus. Der frühere Kandidat wurde lokal bytegenau reproduziert.

Der [QA-Commit](https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/ac8fc34a73b478cff80aa081f4afb57ede231c21) auf `41eb40cc9d591ff36754932c667c3e1e3c935b37` ändert vier QA-Dateien. Der letzte Teil besteht nun aus drei getrennten Zeilen. Ihre nativen Form- und UCS-Belege vor dem Kompilieren stimmen einschließlich Einzug mit `O065S`, der unveränderten [Quellzeile 95](https://github.com/Sargon17-Green/Pastafarian-Calendar/blob/b93ba0b9e4e15ba8fa7903b8bff827763b39507c/test/stage01_tests.apl#L95) und `O065E` überein. Das Entfernen der acht neuen Beleganweisungen und der Rücktausch von Teil 08 ergaben beim selben QA-Kennwert exakt das vorherige Programm. Zwölf synthetische Verfälschungen wurden lokal abgewiesen.

## Native Belege

- [Lauf 48988229104, Job 150676552795](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988229104/job/150676552795) und [Namenssperre 48988229106](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988229106) erfolgreich. Elf von elf Komponententests in 2,516 s. NARS2000 0.5.14.11, keine Fristüberschreitung, Abschlussmarke exakt, Prozess beendet.
- [Archiv 16622657049](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988229104/artifacts/16622657049) mit 211106 Byte, SHA256 `9433954c031b98c41f270537aaaaed36ffefa1a9fbd4e614ebe0d758067edeef`. CRC 124/124, Manifest 123/123. Kandidat 2128022 Byte, SHA256 `6f31116c3478ed2e594d407a34a3a41778e8759f9cac3c56477abfbb4d4e0d18`, bytegleich zum unabhängigen lokalen Nachbau.
- Fünf gesperrte Blobs des Quellstands `b93ba0b9e4e15ba8fa7903b8bff827763b39507c`, alle 23 tatsächlichen Ladeprogramme und alle 95 Definitionen in Reihenfolge geprüft. Zehn Phasen, 116 eindeutige Windows-Pfade, 20 vollständige Hüllen. Höchstwerte 15255/16000 und 48236/65000 Zeichen. Sechs Beschriftungen und alle 66 geschützten Operationen belegt.
- 99 Definitionszeilen, Kompilierung EC 2, ET 0 0. Die Spur enthält alle 130 Marken bis einschließlich O065E. Diagnose EC 3, ET 0 0. Der Nutzwert ist eine leere Matrix der Form 0 0, DR 110. Die Gesamtdarstellung hat Form 1 8. Die Marken belegen die Ausführung und Rückkehr, eine Bildschirmaufnahme liegt nicht vor.

## Verbleibende Abweichungen

Die Kopie verwendet in Zeile 39 den Formvektor und in den Zeilen 59, 60, 73, 74, 79, 80 streng geprüfte Skalarentnahme und explizite Argumentverkettung. Das erfolgreiche Ergebnis isoliert den Einfluss dieser beiden Maßnahmen nicht einzeln. Die Sperre des Originaltests bleibt bestehen.

Die archivierten Vergleiche für [Zeile 39](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/47507877278/artifacts/15927322818) und [Zeilen 315 und 316](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/47441938506/artifacts/15896953317) wurden ohne neuen Lauf verifiziert. Beide ZIP-Prüfsummen und die Manifeste (102/102 und 96/96) stimmen. Der Rang der Form ist jeweils 1. Die skalaren Erwartungen lieferten jeweils Vergleich 0 und EC 0, die Vektoren Vergleich 1 und EC 3. Beide Originalaufrufe endeten mit `RETURNED_ERROR`.

Weiter sind die isolierten Diagnosekopien für Referenzzustand und Jahresauswahl am aktuellen Quellstand zu prüfen. Eine Änderung der gesperrten Tests erfordert eine inhaltliche Entscheidung. Die unveränderte Originalsuite auf dem genehmigten Stand und der exakte 113-Byte-Beleg bleiben Voraussetzung für die Abnahme. Keine Änderung an Quelle oder Hauptzweig, keine Zusammenführung und keine Veröffentlichung.
