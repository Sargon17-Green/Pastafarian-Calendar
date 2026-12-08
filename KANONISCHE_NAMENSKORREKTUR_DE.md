# Korrektur kanonischer Namen — APL + Deutsch

Datum: 13. September 2026

Diese Korrektur gleicht den deutschen Quellsprachkatalog an die verbindliche hebräische Scroll-Semantik an. Sie ändert ausschließlich sprachliche Bezeichnungen; `canonicalIndex`, Reihenfolge, Kalenderarithmetik und Entwicklungsstufe bleiben unverändert.

## Verbindliche Namen an den betroffenen Indizes

### Schnitzel

- `canonicalIndex 6` — `Vier Teile von Neun`
- `canonicalIndex 8` — `Papyrusstaude`
- `canonicalIndex 9` — `Cluster`
- `canonicalIndex 17` — `Das leere Gefäß`

### Monate

- `canonicalIndex 7` — `Drei Teile von Fünf`
- `canonicalIndex 30` — `Pech`
- `canonicalIndex 31` — `Lampe`
- `canonicalIndex 36` — `Susa`

Bewusst unverändert bleiben insbesondere `Karschumav` (`canonicalIndex 8` der Monate), `Leopard` (`canonicalIndex 9`) und `Nebel` (`canonicalIndex 11`).

Die eingebettete Katalogvalidierung sowie die zugehörigen Stage-1-Fixtures und Tests werden gemeinsam aktualisiert. Der Aktualisierungslauf prüft anschließend die Kataloggrößen 17/47, die festen Indexvektoren, die Zielnamen an ihren Indizes, eine Negativsuche nach den ersetzten aktuellen Formen und `git diff --check`.

Ein nativer NARS2000-Lauf wird durch diese Datei nicht vorgetäuscht: Falls keine automatisierbare NARS2000-Testumgebung vorhanden ist, bleibt `RunStage01Tests` als nativer Laufnachweis separat auszuführen.


## Spätere ausdrückliche Festlegung — 27. September 2026

Die ausdrückliche Entscheidung des Projektinhabers vom 27. September 2026 ersetzt für Schnitzel-canonicalIndex 8 die oben dokumentierte damalige Form Papyrusstaude durch Zypergras. Die übrigen in diesem Dokument festgehaltenen Korrekturen bleiben davon unberührt.

Die oben stehende Aussage zur hebräischen Scroll-Semantik wird als historischer Kontext der Korrektur vom 13. September 2026 bewahrt. Die gegenwärtige kanonische Autorität liegt beim endgültigen Korpus.

## Sprachprüfung: zeitweilige Rücknahme zu Prüfzwecken

Die Festlegung vom 27. September bleibt als historische Entscheidung erhalten. Nur in diesem isolierten Rücknahmezustand verweist die wirksame Namensprobe wieder auf die ältere Form im Abschnitt „Schnitzel“. Dies ist kein neuer Beschluss des Projektinhabers und keine Freigabe dieses Zustands.

## Sprachprüfung: erneute Umsetzung der Festlegung

Der vorstehende Rücknahmeverweis bleibt als Spur bestehen. Die erneute Umsetzung nimmt seinen alten Namen als Ausgangswert und wendet die Festlegung vom 27. September wieder an: Der wirksame Name am Index 8 ist Zypergras. Die übrigen Namen und Indizes bleiben unverändert.
