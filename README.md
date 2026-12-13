# Pastafarianischer Kalender — APL + Deutsch

Dieses Arbeitsverzeichnis ist die unabhängige Entwicklungslinie für die Kombination **APL + Deutsch**. Es wurde ohne Quellcode, Tests, Prüfdatensätze, Hashwerte oder Ausgaben einer anderen Implementierung angelegt.

## Verbindlicher Stand

[Stufe 3 von 55](audit_evidence/STAGE03_PATCH01_20261213.md) ist abgenommen. Der Altweg liefert für M, 2M, 3M und M+1 weiterhin 0, 0, 0 und 1. Der aktive Weg liefert M, M, M und 1. Alle vier Vergleiche, die 21 Grenzfälle und die ursprüngliche Suite bestanden.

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
- `src/save_legacy.apl` — historischer Rest und sein Nullrestflicken im aktiven SAVE-Aufruf.
- `test/stage02_tests.apl` — ursprüngliche Gleichheitsregression und getrennter Altwegvergleich.
- `test/stage03_tests.apl` — 21 Grenzfälle für PATCH 01.
- `test/stage01_fixtures.apl` — feste APL-Prüfdatensätze und Erwartungswerte.
- `test/stage01_tests.apl` — APL-Testgerüst und Bootstrap-Regressionen.
- `DEVELOPMENT_STAGE.md` — formaler Entwicklungsstatus.
- `SPAGHETTI_DEVELOPMENT_HISTORY.md` — nur die tatsächlich entstandene Geschichte.
- `docs/ARCHITEKTUR.md` — Zustands- und Verantwortungsregeln des Bootstrap.
- `audit_evidence/` — Prüfberichte und Verweise auf die nativen Laufnachweise.
- `audit_evidence/STAGE01_STATIC_AUDIT.md` — abgeschlossene statische Prüfung von Dialekt, Exaktheit, Zustandsbesitz und Stufenreinheit.

## Testaufruf

In einen leeren NARS2000-Arbeitsbereich zuerst `src/monster_bootstrap.apl`, `src/normative_oracle.apl` und `src/source_language_catalog.apl` laden. Es folgen `test/stage01_fixtures.apl`, `test/stage01_tests.apl`, `src/save_legacy.apl`, `test/stage02_tests.apl` und `test/stage03_tests.apl`.

Ein einziger Aufruf von `RunStage03Tests` führt über `RunStage02Tests` zuerst die ursprüngliche Suite einmal aus. Der Altweg muss weiter 0, 0, 0 und 1 liefern. Die unveränderte Gleichheitsprüfung des aktiven Weges muss für M, 2M, 3M und M+1 ohne Fehlerfang bestehen. Anschließend werden sieben Vielfache von −3M bis 3M und jeweils beide Nachbarn geprüft.
