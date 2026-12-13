# Pastafarianischer Kalender — APL + Deutsch

Dieses Arbeitsverzeichnis ist die unabhängige Entwicklungslinie für die Kombination **APL + Deutsch**. Es wurde ohne Quellcode, Tests, Prüfdatensätze, Hashwerte oder Ausgaben einer anderen Implementierung angelegt.

## Verbindlicher Stand

[Stufe 24 von 55](audit_evidence/STAGE24_DISCOVERY12_20261213.md) ist abgenommen. Die feste Kennungsfolge liefert 3456 falsche Nachfolger bei 4320 Abfragen. 576 davon betreffen den Übergang von der letzten zur ersten Schüssel. Am Gründungstag liefert der alte Weg nach Schüssel 1 die Kennung 2 statt 4.

## APL-Dialekt und Ganzzahlarithmetik

Die Referenz ist für **NARS2000 APL** geschrieben. Der Grund ist ausschließlich semantisch: Ganzzahlen beliebiger Genauigkeit des Interpreters und werden durch das Suffix `x` erzeugt. Dadurch bleiben `M = 2^127 - 1`, kombinatorische Zähler, Ränge und Zwischenwerte exakt. Es werden weder eine Anbindung an andere Programmiersprachen noch eine fremde Laufzeitumgebung als Rechenhilfe verwendet.

Normative Rechnungen dürfen niemals über Gleitkommazahlen laufen. `⎕CT` wird für die Tests auf Null gesetzt.

## Quellsprachkatalog

`src/source_language_catalog.apl` enthält 17 Kotelettnamen und 47 Monatsnamen. Die semantische Ordnung ist ausschließlich der feste `canonicalIndex`. Texte werden niemals sortiert oder als Rangschlüssel verwendet.

Für bedeutungstragende Wörter wird die Bedeutung ins Deutsche übersetzt. Für etablierte mesopotamische Ortsnamen werden die üblichen deutschen Formen verwendet (`Lagasch`, `Akkad`, `Eridu`, `Uruk`, `Ninive`, `Babylon`). Für erfundene Lautfolgen ohne lexikalische Bedeutung gilt eine feste deutsche Umschrift: insbesondere der entsprechende Sch-Laut wird dabei mit `sch` wiedergegeben; dadurch werden die beiden Kunstnamen als `Palgurasch` und `Karschumav` gespeichert.

## Verzeichnisstruktur

- `src/source_language_catalog.apl` — eingefrorener Quellsprachkatalog.
- `src/normative_oracle.apl` — saubere, testinterne normative Referenz.
- `src/monster_bootstrap.apl` — neutrale Monster-Grundstruktur ohne spätere Patchlogik.
- `src/save_legacy.apl` — historischer Rest und sein Nullrestflicken im aktiven SAVE-Aufruf.
- `test/stage02_tests.apl` — ursprüngliche Gleichheitsregression und getrennter Altwegvergleich.
- `test/stage03_tests.apl` — 21 Grenzfälle für PATCH 01.
- `src/day_legacy.apl` — historische Tageszählung und beide Prüfungen des Flickens.
- `test/stage04_tests.apl` — Vergleich mit der Referenz an fünf aufeinanderfolgenden Tagen.
- `test/stage05_tests.apl` — fünf Paare mit gleichem Abstand zum Gründungstag.
- `src/distance_legacy.apl` — historischer Abstand und Flicken für die fünf Arbeitswerte.
- `test/stage06_tests.apl` — Vergleich von acht Tagespaaren mit der unabhängigen Referenz.
- `test/stage07_tests.apl` — vollständiger Vergleich der fünf Felder für 49 Tagespaare.
- `src/stones_legacy.apl` — historische Aktualisierung, Flicken und Aufbau der Steintabelle.
- `test/stage08_tests.apl` — Vergleich aller 46 Zeilen und feste Vorgaben für die ersten beiden Zeilen.
- `test/stage09_tests.apl` — 45 Einzelübergänge und getrennte historische Kette.
- `src/hidden_legacy.apl` — Berechnung, rückwärtige Ablage, Direktleser und Zugriff nach Nähe.
- `test/stage10_tests.apl` — Vergleich der physischen Ablage und der sieben gelesenen Werte für drei Tagespaare.
- `test/stage11_tests.apl` — sieben verschiedene Testwerte und vier zusätzliche Tagespaare.
- `src/prior_legacy.apl` — alter Rückgriff und Flicken für die verborgenen Positionen.
- `test/stage12_tests.apl` — unabhängige Zeitachse und Klassifikation aller 138 Zugriffe.
- `test/stage13_tests.apl` — acht Grenzwerte und 276 Zugriffe in beiden Richtungen.
- `src/grind_legacy.apl` — historische Mahltabelle, Nullzeile und Berechnung der 46 sichtbaren Tropfen.
- `test/stage14_tests.apl` — zwölf Tabellenzugriffe und Prüfung des ersten sichtbaren Tropfens.
- `test/stage15_tests.apl` — Prüfung der aktiven Mahltabelle und dreier vollständiger Tropfenfolgen.
- `src/order_legacy.apl` — nullbasierter Entpacker, früherer Aufruf und Flicken für die Rangumrechnung.
- `test/stage16_tests.apl` — historischer Rangvergleich und ursprüngliche Gleichheitsprüfung.
- `test/stage17_tests.apl` — vollständige aktive Ordnung und 18 zusätzliche Grenzfälle.
- `src/pour_legacy.apl` — erste Füllung, alte Einschenkungen und Zuordnung der Schüsseln nach Position.
- `test/stage18_tests.apl` — historische Fehlerprobe und ursprüngliche Gleichheitsprüfung.
- `test/stage19_tests.apl` — aktive Einschenkungen für alle 720 Anordnungen und 46 echte Tropfen.
- `src/stir_legacy.apl` — historischer Rührweg und Flicken mit getrennter Berechnung und Übernahme.
- `test/stage20_tests.apl` — historische Rührfolge und ursprüngliche Gleichheitsprüfung.
- `test/stage21_tests.apl` — 46 Einzelversuche und die vollständige aktive Rührfolge.
- `src/post_stir_legacy.apl` — historischer Rundenschritt, Sicherung der Schlussfolge und Rundendiagnosen.
- `test/stage22_tests.apl` — historische Überschreibung und ursprüngliche Gleichheitsprüfung.
- `test/stage23_tests.apl` — Ausgabe aller zwölf Runden und Prüfung der Trennung verschiedener Aufrufe.
- `src/next_bowl_legacy.apl` — historische Nachfolgerabfrage über die festen Schüsselkennungen.
- `test/stage24_tests.apl` — alle 4320 Nachfolgerabfragen und ein vollständiger Aufruf für den Gründungstag.
- `test/stage01_fixtures.apl` — feste APL-Prüfdatensätze und Erwartungswerte.
- `test/stage01_tests.apl` — APL-Testgerüst und Bootstrap-Regressionen.
- `DEVELOPMENT_STAGE.md` — formaler Entwicklungsstatus.
- `SPAGHETTI_DEVELOPMENT_HISTORY.md` — nur die tatsächlich entstandene Geschichte.
- `docs/ARCHITEKTUR.md` — Zustands- und Verantwortungsregeln des Bootstrap.
- `audit_evidence/` — Prüfberichte und Verweise auf die nativen Laufnachweise.
- `audit_evidence/STAGE01_STATIC_AUDIT.md` — abgeschlossene statische Prüfung von Dialekt, Exaktheit, Zustandsbesitz und Stufenreinheit.

## Testaufruf

In einen leeren NARS2000-Arbeitsbereich zuerst `src/monster_bootstrap.apl`, `src/normative_oracle.apl` und `src/source_language_catalog.apl` laden. Es folgen `test/stage01_fixtures.apl`, `test/stage01_tests.apl`, `src/save_legacy.apl`, `test/stage02_tests.apl` sowie `test/stage03_tests.apl`. Danach `src/day_legacy.apl`, `test/stage04_tests.apl` und `test/stage05_tests.apl` laden. Es folgen `src/distance_legacy.apl`, `test/stage06_tests.apl` und `test/stage07_tests.apl`. Danach `src/stones_legacy.apl`, `test/stage08_tests.apl` und `test/stage09_tests.apl` laden. Es folgen `src/hidden_legacy.apl`, `test/stage10_tests.apl` und `test/stage11_tests.apl`. Danach `src/prior_legacy.apl`, `test/stage12_tests.apl` und `test/stage13_tests.apl` laden. Es folgen `src/grind_legacy.apl`, `test/stage14_tests.apl` und `test/stage15_tests.apl`. Danach `src/order_legacy.apl`, `test/stage16_tests.apl` und `test/stage17_tests.apl` laden. Danach `src/pour_legacy.apl`, `test/stage18_tests.apl` und `test/stage19_tests.apl` laden. Danach `src/stir_legacy.apl`, `test/stage20_tests.apl` und `test/stage21_tests.apl` laden. Danach `src/post_stir_legacy.apl`, `test/stage22_tests.apl` und `test/stage23_tests.apl` laden. Zuletzt `src/next_bowl_legacy.apl` und `test/stage24_tests.apl` laden.

Einmal `RunStage24Tests` aufrufen. Über `RunStage23Tests` laufen alle früheren Tests. Die neue Probe fragt für alle 720 Anordnungen jede der sechs Kennungen ab. Eine zweite Probe verwendet die für den Gründungstag nach 46 Tropfen und zwölf Nachrührrunden tatsächlich ausgegebene Reihenfolge.
