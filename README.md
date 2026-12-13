# Pastafarianischer Kalender — APL + Deutsch

Dieses Arbeitsverzeichnis ist die unabhängige Entwicklungslinie für die Kombination **APL + Deutsch**. Es wurde ohne Quellcode, Tests, Prüfdatensätze, Hashwerte oder Ausgaben einer anderen Implementierung angelegt.

## Verbindlicher Stand

[Stufe 6 von 55](audit_evidence/STAGE06_DISCOVERY03_20261213.md) ist abgenommen. Bei acht Tagespaaren gab es fünf erwartete Abweichungen und drei Übereinstimmungen. Bei gleichen Tagen lieferte der Altweg 0 und die Referenz 1. Alle vorherigen Regressionen bestanden.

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
- `src/day_legacy.apl` — historische Tageszählung und beide Prüfungen des Flickens.
- `test/stage04_tests.apl` — Vergleich mit der Referenz an fünf aufeinanderfolgenden Tagen.
- `test/stage05_tests.apl` — fünf Paare mit gleichem Abstand zum Gründungstag.
- `src/distance_legacy.apl` — historische Abstandsberechnung aus den Tageszahlen.
- `test/stage06_tests.apl` — Vergleich von acht Tagespaaren mit der unabhängigen Referenz.
- `test/stage01_fixtures.apl` — feste APL-Prüfdatensätze und Erwartungswerte.
- `test/stage01_tests.apl` — APL-Testgerüst und Bootstrap-Regressionen.
- `DEVELOPMENT_STAGE.md` — formaler Entwicklungsstatus.
- `SPAGHETTI_DEVELOPMENT_HISTORY.md` — nur die tatsächlich entstandene Geschichte.
- `docs/ARCHITEKTUR.md` — Zustands- und Verantwortungsregeln des Bootstrap.
- `audit_evidence/` — Prüfberichte und Verweise auf die nativen Laufnachweise.
- `audit_evidence/STAGE01_STATIC_AUDIT.md` — abgeschlossene statische Prüfung von Dialekt, Exaktheit, Zustandsbesitz und Stufenreinheit.

## Testaufruf

In einen leeren NARS2000-Arbeitsbereich zuerst `src/monster_bootstrap.apl`, `src/normative_oracle.apl` und `src/source_language_catalog.apl` laden. Es folgen `test/stage01_fixtures.apl`, `test/stage01_tests.apl`, `src/save_legacy.apl`, `test/stage02_tests.apl` sowie `test/stage03_tests.apl`. Danach `src/day_legacy.apl`, `test/stage04_tests.apl` und `test/stage05_tests.apl` laden. Zuletzt folgen `src/distance_legacy.apl` und `test/stage06_tests.apl`.

Einmal `RunStage06Tests` aufrufen. Alle bisherigen Tests laufen über `RunStage05Tests`. Die acht neuen Vergleiche umfassen gleiche Tage, beide Richtungen und Tage auf verschiedenen Seiten des Gründungstags. Die Fälle 2, 3 und 5 müssen unmittelbar bestehen. In den übrigen fünf Fällen müssen die tatsächlich ermittelten Werte abweichen und die Gleichheitsvergleiche scheitern.
