# Stufe 2 – DISCOVERY 01 am 13.12.2026

**Abgenommen mit dem erwarteten Fehlerbild (EXPECTED_RED).** Die vorherige Suite ist grün. Die Korrektur gehört in den nächsten, getrennten Schritt.

## Bindung

- PC-BRANCH-APL-GERMAN, APL+Deutsch. Der [Quellkandidat](https://github.com/Sargon17-Green/Pastafarian-Calendar/commit/e1189177812565f1af07bd58b5c2f8e44a421591) mit Baum `89215d467c498d714686c75ebf450739b22269cf` hat als einzigen Elternstand `5302ebbf8475976e2502a0591f1721dbc2a4f3a2`. Die fünf bisherigen APL-Dateien sind bytegleich. Hinzu kamen `src/save_legacy.apl` und `test/stage02_tests.apl`. Aktualisiert wurden Entwicklungsstand, README und Entwicklungsgeschichte. Keine Löschung.
- [QA abf46e10](https://github.com/Sargon17-Green/Pastafarian-Calendar/blob/abf46e10d723d0829cdf457030a701bf9fe22dbd/qa/nars-interface/STAGE02_DISCOVERY01_20261213.md) mit getrenntem Arbeitsablauf. Namenssperren [Quelle](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49098450105) und [QA](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49099001836) erfolgreich.
- [Lauf 49099001989, Job 151032566858](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49099001989/job/151032566858), Versuch 1, erfolgreich. Checkout und Bericht stimmen mit der QA-Bindung überein. NARS2000 0.5.14.11, vier Laufzeitdateien und Schriftart geprüft. Prozess 5024, Marke nach 12,7236578 s innerhalb von 600 s. Der noch laufende Prozess wurde anschließend beendet. Keine Wiederholung.

## Unabhängige Prüfung

[Archiv 16669529042](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49099001989/artifacts/16669529042), 133162 Byte, SHA-256 `7caba8fe66eff9705631903869bc2769377c3f8583a85b8a708ab69bdd64bf29`. 38 eindeutige Einträge mit gültiger CRC, alle 37 Nutzdateien vollständig und einzeln gegen das Manifest geprüft. Arbeitsbereich 1385873 Byte, SHA-256 `092f327bdb7464956285f5207f7f73bab7c57cd9f98f513cc4f0758cfcbd5cca`.

Alle sieben Git-Blobs samt Dateihashes und Reihenfolge geprüft. Die 27 dekodierten Ladeprogramme stimmen vollständig mit der unabhängigen Rekonstruktion der beiden Helfer und aller 99 Definitionen überein. Die 27 Rohmarken decken 5 bis 90 in Fünferschritten und 91 bis 99 einzeln ab. In Abschnitt 28 folgt auf die Zählprüfung der Aufruf `RunStage02Tests`, der zuerst `RunStage01Tests` aufruft. Im selben geschützten Ausdruck folgen die dynamischen Auswertungen und zuletzt die Marke.

| Eingabe | Altweg | Referenz | Gleichheit |
| --- | --- | --- | --- |
| M | 0 | M | nein |
| 2M | 0 | M | nein |
| 3M | 0 | M | nein |
| M+1 | 1 | 1 | ja |

M = 2¹²⁷ − 1. Rohdateien in dieser Reihenfolge der Fälle ergeben `legacy=0001`, `reference=2221` (2 bezeichnet M) und `equality=0001`. Die Suite prüft vor dem abgefangenen Vergleich jeweils beide Werte und die Ungleichheit. Sie prüft den Fehlerstatus, zeichnet aber keine drei separaten Fehlertexte auf. Die Kontrolle läuft ohne Fehlerfang. Die Endmarke umfasst genau 125 ASCII-Byte ohne Zeilenende, SHA-256 `90052f19ade40a4b6edfd3b360d64ef75271166011fc9e8726b345206d0af828`.

```text
APL_GERMAN_STAGE02_DISCOVERY01_V1|SOURCE=e1189177812565f1af07bd58b5c2f8e44a421591|FILES=7|FX=99|PREVIOUS=PASS|RED=3|CONTROL=1
```

Der Runner überlässt die formale Abnahme der Nachprüfung. Der geprüfte Quellstand wurde ohne Zwang auf APL+Deutsch vorwärts übernommen und alle sieben Blob-IDs wurden erneut gelesen. Der Abnahmecommit ändert ausschließlich Dokumentation. Es ist keine manuelle Übernahme nötig.
