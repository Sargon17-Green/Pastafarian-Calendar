# Stufe 1 – Referenzzustand und Jahresauswahl am 12.12.2026

Auf die [vollständige Besitzdiagnose](STAGE01_OWNERSHIP_SCHLUSS_20261212.md) folgen zwei getrennt ausgewertete Testkopien. Alle Läufe in diesem Bericht betreffen den gesperrten Quellstand [b93ba0b9](https://github.com/Sargon17-Green/Pastafarian-Calendar/tree/b93ba0b9e4e15ba8fa7903b8bff827763b39507c). Die Eigentümerentscheidungen 11 und 13 erlauben technische QA bei unveränderten Grenzen. Keiner der Läufe ersetzt die Abnahme.

## Ausgangsversuch mit unveränderten Einzelanweisungen

[QA ef9fff04](https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/ef9fff04b4ef37e0a9b5c4a855734a6a41735b69) mit fünf neuen QA-Dateien und [Namenssperre 48988963083](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988963083). Der [automatische Lauf 48988963126](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988963126/job/150678826465) scheiterte beim Prüfen der Rückgaben. Acht von acht Komponententests bestanden in 16,352 s. Ein NARS2000-Prozess mit getrennten Initialisierungen, Spuren und Rückgaben benötigte 15705 ms bis zur Abschlusskontrolle bei 120000 ms Grenze. Der Prozess wurde beendet. Die Erfassungsmarke war exakt.

- [ZIP 16622553572](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988963126/artifacts/16622553572) mit 145876 Byte, SHA256 `94886e2f9396e90b5cd57c67c01345810bdd951b913b2f2a924c161926a94497`. CRC 77/77 und Manifest 76/76 geprüft. Kandidat 1611171 Byte, SHA256 `521c86d074147c9aa0536d8cfd2672a6b68e9b03f01c95d673eaa0ea34a43913`, lokal bytegenau rekonstruiert.
- Alle fünf Quellblobs, 23 Ladeprogramme, 95 Definitionen, fünf Phasen und 70 Pfade geprüft. Die längste Phase hatte 15789 Zeichen, die längste kodierte Phasenanweisung 48067. Die lokal neu berechnete Auswertung stimmt mit der archivierten Datei überein.
- Referenzzustand mit 116 Definitionszeilen und 53/72 Marken. 26 Anweisungen sind abgeschlossen. In [Zeile 130](https://github.com/Sargon17-Green/Pastafarian-Calendar/blob/b93ba0b9e4e15ba8fa7903b8bff827763b39507c/test/stage01_tests.apl#L130) ist R027S vorhanden, R027E fehlt. EC 0, ET 0 0, DR 1611, Form 3 × 26 und `DOMAIN ERROR`. Beide Aufrufe von `EnsureGate 1` in den Zeilen 108 und 120 kehrten zurück.
- Jahresauswahl mit 66 Definitionszeilen und 3/42 Marken. Nach `GateReset` und Y002S fehlt Y002E. [Zeile 147](https://github.com/Sargon17-Green/Pastafarian-Calendar/blob/b93ba0b9e4e15ba8fa7903b8bff827763b39507c/test/stage01_tests.apl#L147) ruft `Year5000 FOUNDATION_DAY` auf. EC 0, ET 0 0, DR 1611, Form 3 × 24 und `RANK ERROR`. Die Fehlermatrix nennt nur den äußeren Alias.

Die Ursachen sind mit dem ersten Lauf allein nicht bestimmt. Für Zeile 130 ist zu unterscheiden, ob die Form von `sauceB` abweicht oder die Bedingung als Vektor übergeben wird. Für die Jahresauswahl müssen die inneren Anweisungen samt den erreichten Formen getrennt beobachtet werden.

## Formvergleich und innere Jahresdiagnose

[QA d053cc00](https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/d053cc00403b37368b38acfb5a4c7b5588cf43dd) mit drei geänderten QA-Dateien, [Namenssperre 48989377560](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48989377560) erfolgreich. Im [Lauf 48989377373](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48989377373/job/150680138061) bestanden 9/9 Komponententests in 17,937 s. Die Erfassung dauerte 39304 ms. Die Prüfung blieb wegen des Jahrestests rot.

[Archiv 16622961576](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48989377373/artifacts/16622961576) mit 155764 Byte, SHA256 `4cb5b94720323c419779a52ece801ac0ba9ed73d05c7a77faaf02db270370238`. CRC 88/88 und Manifest 87/87. Kandidat 1740621 Byte, SHA256 `e9095d4fc610fafa2586c2a011d7b6cbecc02c3d0e78f4e0b25c881cf10923a0`, bytegleich zum lokalen Nachbau. Sechs Phasen mit 81 Pfaden, Höchstwerte 15991 und 48943 Zeichen. Die Auswertung beider Spuren wurde lokal reproduziert.

Der Rohbeleg `oracle_form = 1 1 2` zeigt, dass die Form von `sauceB` ein Vektor der Länge eins mit Inhalt 2 ist. Die einzige geänderte Assertion in der Kopie vergleicht `(,2)≡⍴sauceB`. Der ursprüngliche Text `2=⍴sauceB` ergibt eine vektorwertige Bedingung. Die Kopie erreichte 36/36 Anweisungen, 72/72 Marken, EC 3 und ET 0 0. Das beweist die Wirkung des Formvergleichs in dieser Kopie.

Die Jahreskopie erreichte erneut Y002S ohne Y002E, EC 0, ET 0 0 und `RANK ERROR`. Die letzte innere Marke war [Zeile 565](https://github.com/Sargon17-Green/Pastafarian-Calendar/blob/b93ba0b9e4e15ba8fa7903b8bff827763b39507c/src/normative_oracle.apl#L565). Die Rohdaten von `year_ort.txt` ergeben folgende Kette.

| Zeile | Messung | Rang | Form |
| --- | --- | ---: | --- |
| 560 | Kandidaten vor der Sortierung | 2 | 43 × 4 |
| 563 | Zeilenzahl aus `1↑⍴candidates` | 1 | 1 |
| 564 | Auswahlindex `rank` | 1 | 1 |
| 565 | `chosen` nach `candidates[rank;]` | 2 | 1 × 4 |

Die folgende Zeile greift mit einem einzelnen Index auf die Matrix zu. Die konkrete Wirkung einer skalaren Zeilenzahl wird deshalb in einer eigenen Jahreskopie mit gleicher Wahlfunktion und unveränderter Reihenfolge geprüft. Die Form der Zeilenzahl betrifft auch die analogen Quellzeilen 603 und 625. Der erste Fehler allein beweist keinen separaten Fehler in diesen beiden Zeilen.

## Eigener Vergleich für die Jahresauswahl

Der [QA-Stand 865fc42b](https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/865fc42bbe3d17e7fc46dab9d1df155023619877) enthält einen getrennten Jahresmodus. Der zuvor belegte Referenzzustand wird nicht erneut ausgeführt. Der unveränderte Quellstand liefert alle 95 Funktionen. Die Testkopie ruft an vier Stellen Diagnosekopien von `Year5000`, `NextYear` und `PreviousYear` auf. Die Sortierfunktionen bleiben unverändert.

In den Zeilen 563, 603 und 625 erhält dieselbe Funktion `ChooseRank` zunächst die ursprüngliche Anzahl `1↑⍴candidates` und dann die skalare Anzahl `↑⍴candidates`. Geprüft werden Rang und Form beider Anzahlen, der jeweilige Auswahlindex, dessen Grenzen und sämtliche ausgewählten Werte einschließlich der Vorzeichen. Der zweite Ankeraufruf nach Erweiterung der Gate-Menge muss dieselbe Auswahl liefern. Die Testkopie arbeitet für die nachfolgenden Anweisungen mit der skalaren Variante weiter. Diese Gegenprobe ändert keine Quellfunktion im gesperrten Zweig.

Der [automatische Lauf 48989864395](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48989864395/job/150681684568) und die [Namenssperre 48989864411](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48989864411) waren erfolgreich. 10/10 Komponententests in 21,642 s. Der NARS-Prozess benötigte bis zur Erfassung 16094 ms. Alle 21 Anweisungen und 42 Marken bis Y021E sind belegt. EC 3 und ET 0 0, leere Ergebnismatrix der Form 0 0. Die letzte innere Marke ist 627.

[Archiv 16623700607](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48989864395/artifacts/16623700607) mit 148561 Byte, SHA256 `2d23d03b8f8f2ab86386580272bd47b6223b23ac6b914bd0cd2fb936f86c432e`. CRC 77/77 und Manifest 76/76. Kandidat 1660851 Byte, SHA256 `19e72420d0a72daaf51ba3ccbf518c97a748be19cb8db909834b992ab416c370`, lokal bytegleich. 23 Ladeprogramme, 95 Funktionen, sechs Phasen und 70 Pfade. Die Höchstwerte waren 15472 und 47089 Zeichen. Die Rohdaten aus `year_ort.txt` wurden zusätzlich unabhängig von der Auswertung des Arbeitsablaufs dekodiert.

| Aufruf | Kandidaten | Index in beiden Varianten | Werte in beiden Varianten | Form vorher → nachher |
| --- | ---: | ---: | --- | --- |
| Ankerjahr | 43 | 15 | −4, 4, 4244, −15057703 | 1 × 4 → Länge 4 |
| Ankerjahr nach Erweiterung | 43 | 15 | −4, 4, 4244, −15057703 | 1 × 4 → Länge 4 |
| Folgejahr | 5 | 5 | 14 | Länge 1 → Skalar |
| Vorjahr | 5 | 3 | −12 | Länge 1 → Skalar |

Alle vier Vergleiche stimmen in Index und Werten überein. Die Form des Auswahlindex wechselt von einem Vektor der Länge eins zu einem Skalar. Die Stichprobe belegt diese vier Aufrufe. Sie liefert keinen allgemeinen Gleichheitsbeweis für beliebige Eingaben.

## Entscheidung zur Quellsperre

Der Zweig `APL+Deutsch` steht unverändert auf `b93ba0b9e4e15ba8fa7903b8bff827763b39507c`. Die bisherigen Änderungen liegen ausschließlich auf dem QA-Zweig. Empfohlen ist eine eng begrenzte Freigabe für die folgenden Stellen.

| Datei und Zeilen | Empfohlene Änderung |
| --- | --- |
| `test/stage01_tests.apl` 39, 315, 316 | Erwartete Form als Vektor der Länge eins schreiben, einmal `,2` und zweimal `,6`. |
| `test/stage01_tests.apl` 59/60, 73/74, 79/80 | Den booleschen Ein-Element-Vektor strikt prüfen und die skalare Bedingung mit der unveränderten Beschriftung explizit an `AssertTrue` übergeben. Keine allgemeine Änderung von `AssertTrue` oder der beiden Prädikate. |
| `test/stage01_tests.apl` 130 | Die vollständige Form mit `(,2)≡⍴sauceB` prüfen. |
| `src/normative_oracle.apl` 563, 603, 625 | Nur das Argument von `ChooseRank` von `1↑⍴candidates` in `↑⍴candidates` ändern. Die Schleifenzähler 514 und 569 bleiben unberührt. |

Eine gemeinsame Endfassung wurde nicht auf der Quelle erprobt. Nach Freigabe zuerst die exakten Unterschiede an den zwei Dateien und alle fünf neuen Bindungen prüfen, anschließend alle 95 Funktionen mit unverändertem Namensinventar und in ihrer Reihenfolge laden. Abnahmekriterium bleibt der reguläre Abschluss des Originaleinstiegs `RunStage01Tests` einschließlich des unabhängig geprüften, zum genehmigten Quellstand passenden 113-Byte-Markers. Keiner der vier neuen Diagnoseversuche rief die Originalsuite auf. Stufe 1 bleibt offen, 0/55, keine Stufe 2, keine Zusammenführung und keine Veröffentlichung.
