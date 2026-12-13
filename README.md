# Pastafarianischer Kalender — APL + Deutsch

Dieses Arbeitsverzeichnis ist die unabhängige Entwicklungslinie für die Kombination **APL + Deutsch**. Es wurde ohne Quellcode, Tests, Prüfdatensätze, Hashwerte oder Ausgaben einer anderen Implementierung angelegt.

## Verbindlicher Stand

[Stufe 7 von 55](audit_evidence/STAGE07_PATCH03_20261213.md) ist abgenommen. Die acht Abstände stimmten mit der Referenz überein. Alle 49 Tagespaare bestanden den Vergleich der fünf Felder. Für gleiche Tage ergaben sich Abstand 1 und Richtung 2. Auch die bisherigen Tests bestanden.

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
- `src/distance_legacy.apl` — historischer Abstand und Flicken für die fünf Arbeitswerte.
- `test/stage06_tests.apl` — Vergleich von acht Tagespaaren mit der unabhängigen Referenz.
- `test/stage07_tests.apl` — vollständiger Vergleich der fünf Felder für 49 Tagespaare.
- `test/stage01_fixtures.apl` — feste APL-Prüfdatensätze und Erwartungswerte.
- `test/stage01_tests.apl` — APL-Testgerüst und Bootstrap-Regressionen.
- `DEVELOPMENT_STAGE.md` — formaler Entwicklungsstatus.
- `SPAGHETTI_DEVELOPMENT_HISTORY.md` — nur die tatsächlich entstandene Geschichte.
- `docs/ARCHITEKTUR.md` — Zustands- und Verantwortungsregeln des Bootstrap.
- `audit_evidence/` — Prüfberichte und Verweise auf die nativen Laufnachweise.
- `audit_evidence/STAGE01_STATIC_AUDIT.md` — abgeschlossene statische Prüfung von Dialekt, Exaktheit, Zustandsbesitz und Stufenreinheit.

## Testaufruf

In einen leeren NARS2000-Arbeitsbereich zuerst `src/monster_bootstrap.apl`, `src/normative_oracle.apl` und `src/source_language_catalog.apl` laden. Es folgen `test/stage01_fixtures.apl`, `test/stage01_tests.apl`, `src/save_legacy.apl`, `test/stage02_tests.apl` sowie `test/stage03_tests.apl`. Danach `src/day_legacy.apl`, `test/stage04_tests.apl` und `test/stage05_tests.apl` laden. Zuletzt folgen `src/distance_legacy.apl`, `test/stage06_tests.apl` und `test/stage07_tests.apl`.

Einmal `RunStage07Tests` aufrufen. Über `RunStage06Tests` laufen alle früheren Tests. Die acht Abstandsvergleiche des aktiven Weges müssen ohne Fehlerfang bestehen. Der Altweg wird separat geprüft. Für die 49 geordneten Paare aus fünf Tagen um den Gründungstag und zwei Tagen im Abstand 10³⁰ prüft die neue Suite beide Tageszahlen, den Abstand, die Verbindung und die Richtung.
