# Pastafarianischer Kalender — APL + Deutsch

Dieses Arbeitsverzeichnis ist die unabhängige Entwicklungslinie für die Kombination **APL + Deutsch**. Es wurde ohne Quellcode, Tests, Prüfdatensätze, Hashwerte oder Ausgaben einer anderen Implementierung angelegt.

## Verbindlicher Stand

Stufe 1 von 55 ist abgenommen. Der Kandidat für Stufe 2 (DISCOVERY 01) führt erstmals den historischen Produktionsrest ein. Die drei vorgesehenen Abweichungen und die grüne Kontrolle sind noch nativ nachzuweisen. PATCH01 ist nicht Bestandteil dieses Standes.

## APL-Dialekt und Ganzzahlarithmetik

Die Referenz ist für **NARS2000 APL** geschrieben. Der Grund ist ausschließlich semantisch: rationale Ganzzahlen des Interpreters besitzen beliebige Genauigkeit und werden durch das Suffix `x` erzeugt. Dadurch bleiben `M = 2^127 - 1`, kombinatorische Zähler, Ränge und Zwischenwerte exakt. Es wird kein Fremdsprachen-Anbindung und keine Fremdlaufzeit als Rechenhilfe verwendet.

Normative Rechnungen dürfen niemals über Gleitkommazahlen laufen. `⎕CT` wird für die Tests auf Null gesetzt.

## Quellsprachkatalog

`src/source_language_catalog.apl` enthält 17 Schnitzel-Namen und 47 Monatsnamen. Die semantische Ordnung ist ausschließlich der feste `canonicalIndex`. Texte werden niemals sortiert oder als Rangschlüssel verwendet.

Für bedeutungstragende Wörter wird die Bedeutung ins Deutsche übersetzt. Für etablierte mesopotamische Ortsnamen werden die üblichen deutschen Formen verwendet (`Lagasch`, `Akkad`, `Eridu`, `Uruk`, `Ninive`, `Babylon`). Für erfundene Lautfolgen ohne lexikalische Bedeutung gilt eine feste deutsche Umschrift: insbesondere der entsprechende Sch-Laut wird dabei mit `sch` wiedergegeben; dadurch werden die beiden Kunstnamen als `Palgurasch` und `Karschumav` gespeichert.

## Verzeichnisstruktur

- `src/source_language_catalog.apl` — eingefrorener Quellsprachkatalog.
- `src/normative_oracle.apl` — saubere, testinterne normative Referenz.
- `src/monster_bootstrap.apl` — neutrale Monster-Grundstruktur ohne spätere Patchlogik.
- `src/save_legacy.apl` — historischer Produktionsweg für SAVE (gewöhnlicher Rest, noch ohne Flicken).
- `test/stage02_tests.apl` — neue Gleichheitsregression und Entdeckungsprüfungen.
- `test/stage01_fixtures.apl` — feste APL-Prüfdatensätze und Erwartungswerte.
- `test/stage01_tests.apl` — APL-Testgerüst und Bootstrap-Regressionen.
- `DEVELOPMENT_STAGE.md` — formaler Entwicklungsstatus.
- `SPAGHETTI_DEVELOPMENT_HISTORY.md` — nur die tatsächlich entstandene Geschichte.
- `docs/ARCHITEKTUR.md` — Zustands- und Verantwortungsregeln des Bootstrap.
- `audit_evidence/` — lokale Laufnachweise, sobald eine NARS2000-Laufzeit verfügbar ist.
- `audit_evidence/STAGE01_STATIC_AUDIT.md` — abgeschlossene statische Prüfung von Dialekt, Exaktheit, Zustandsbesitz und Stufenreinheit.

## Testaufruf

Die drei ursprünglichen Quelldateien und die neue Datei `src/save_legacy.apl` werden in einen leeren NARS2000-Arbeitsbereich eingelesen; danach folgen `test/stage01_fixtures.apl`, `test/stage01_tests.apl` und `test/stage02_tests.apl`. `RunStage02Tests` ruft die ursprüngliche Testsuite einmal auf, prüft die vier vorgeschriebenen Fälle und erfasst die erwarteten roten Gleichheitsregressionen getrennt. Ein bestandener Entdeckungsnachweis bedeutet nicht, dass der Produktionsrest bereits richtig ist. Stufe 2 bleibt bis zum tatsächlichen Native-Nachweis offen. Die Stufe-1-Abnahme ist in `audit_evidence/STAGE01_NATIVE_FORMFLICKEN_20261212.md` dokumentiert.
