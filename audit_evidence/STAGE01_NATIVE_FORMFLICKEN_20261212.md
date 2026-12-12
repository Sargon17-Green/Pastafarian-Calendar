# Stufe 1 — Abnahme der Formflicken am 12.12.2026

PROJECT_ID=PC-BRANCH-APL-GERMAN
TESTED_SOURCE=48dc9ae6d46f2d29c659eea58ddb18fc47f03cdd
SOURCE_TREE=52be7e5c32b3f32e0f51cd958a69bb8de6e88f97
LAST_COMPLETED_STAGE=1
STAGE01_CLOSURE=ACCEPTED

## Eigentümerentscheidung und Quellumfang

Entscheidung 17: nachgewiesene Fehler mit historischen Spaghettiflicken reparieren, nicht auf unbestimmte Zeit einfrieren. Der getestete Quellkandidat ist ein direkter Nachfolger von b93ba0b9e4e15ba8fa7903b8bff827763b39507c. Genau 13 Stellen in zwei Dateien; keine neuen Funktionsnamen, kein neuer Auswahlalgorithmus. Die vorherigen Vektoren, Prädikate und Assertions werden durch lokale Formschleusen weiterverwendet. Der Kandidat wurde nach dem Nachweis unverändert und ohne erzwungenen Zweigwechsel auf APL+Deutsch vorwärts übernommen.

## Native und unabhängige Belege

* Quellkandidat-Namenssperre [48997156101](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48997156101), Job 150704978843, erfolgreich.
* Native [48997422435](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48997422435), Job 150705839557, Versuch 1, QA cc5cbad5a9b21a4ce401f56bd8aa3a6f64ea289d. Der eigentliche Native-Schritt erfolgreich: alle 95 FX, 23 vollständige Rohmarken, ursprünglicher RunStage01Tests und exakt 113 Byte. Der Gesamtlauf bleibt FAILURE: der nachgeschaltete Belegprüfer meldete KeyError 'qa_commit' wegen des fehlenden Feldes im alten PowerShell-Bericht. Dieser Fehler ist kein APL-Fehler und wird nicht verschwiegen. QA-Namenssperre 48997422371, Job 150705839394, erfolgreich.
* Original-ZIP [16626047690](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48997422435/artifacts/16626047690), 128258 B, SHA256 4a5299ccff652d7e836e5a12340a28360dc20327363c84ffe7323f45b0693a64; CRC31/31, Manifest30/30 unabhängig geprüft. Kandidat 1357491 B SHA256 6f7371190628fe61fed642af85255d6109138258dd73634617d7e1750df774d5. Alle 24 LX-Abschnitte dekodiert; alle 95 Definitionen gegen die tatsächlichen fünf Git-Quellblobs verglichen, einschließlich des unveränderten abschließenden Aufrufs und der beiden Ladehelfer.
* Unveränderte 113-Byte-Abschlussmarke SHA256 d5d9fdb536d7d8482988d0d08baf80f3e21c3d854c8159efb54be4909036f0fa. Originaltext ohne Zeilenende:

```text
APL_GERMAN_STAGE01_NATIVE_PASS_V1|SOURCE=48dc9ae6d46f2d29c659eea58ddb18fc47f03cdd|FILES=5|FX=95|TEST=STAGE01_PASS
```

* Fehlerkorrektur des Berichts für künftige Läufe und unabhängiger Altbeleg-Commit 836bfd0f5ff72f1c504d0bdcd3487cf315ec49e5. Reine Belegprüfung [48998033356](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48998033356), Job 150707796346, erfolgreich; Names 48998033320 erfolgreich. API-Metadaten, exakter Checkout, Job-Log und Archiv-Digest binden den alten Bericht an den richtigen QA-Commit. Das fehlende Feld wird nicht nachträglich in die Rohdatei geschrieben. Archiv [16626712261](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48998033356/artifacts/16626712261), 143438 B, SHA256 4c0defed61ed88987ced279d0105ab0b468aab323af73eae10703f67a1251492; CRC7/7, Manifest6/6, enthaltenes Original-ZIP bytegleich. Urteil: ALTBELEG_PASS CRC=31/31 MANIFEST=30/30 FX=95/95 CHUNKS=23/23 MARKER=113 QA_COMMIT_EXTERN_GEBUNDEN.

Die Quelle und die Beweise sind unverändert gebunden. Keine zweite Native-Ausführung, kein main, keine Zusammenführung und keine Veröffentlichung. Die Abnahme gilt für Stufe 1 am angegebenen Quell-SHA, nicht für die zukünftige vollständige Kalenderkonvertierung. Nach Entscheidung 13 ist als Nächstes DISCOVERY01 (Stufe 2) nach dem kanonischen Plan vorzubereiten. Keine vorgezogene Korrektur PATCH01 und kein erfundener historischer Fehler.
