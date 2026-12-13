# Spaghetti-Entwicklungsgeschichte

## Stufe 1 — Bootstrap

### Was zu diesem Zeitpunkt existiert

Die Implementierung beginnt in einem leeren Projekt. Es existiert nur die neutrale Grundstruktur: Basiskontext, Dispatcher, Validierung, Fehlerhülle sowie nicht-semantische Metrik- und Protokollfelder. Die normative Referenz wird testintern neu in APL aus dem eingebetteten Regelwerk formuliert.

### Sprachkatalog

Der deutsche `SourceLanguageCatalog` wird mit festen `canonicalIndex`-Werten eingefroren. Bedeutungen werden übersetzt; etablierte Eigennamen erhalten ihre deutsche Form; die erfundenen Lautfolgen werden deterministisch umgeschrieben. Textsortierung darf die normative Reihenfolge nicht beeinflussen.

### Historische Fehler

Noch keiner. Die 26 vorgeschriebenen Fehlannahmen werden nicht vorweggenommen. Ihre Geschichte beginnt erst mit den jeweiligen Entdeckungsstufen.

### Monster-Schicht dieses Schritts

Nur die neutrale Verwaltungsgrundlage. Sie ist semantisch inert und besitzt noch keinen Alt- oder Korrekturpfad.

### Zustandsbesitz

Vor dem nativen Lauf wurde die neutrale Zustandsgrenze vollständig geprüft. Produktionszustand gehört immer genau einem Aufrufskontext und durchläuft `committed` → `pending` → Validierung → Commit beziehungsweise exakte Wiederherstellung. Der testinterne Gate-Cache ist ausschließlich aus dem Gate-Index ableitbar, widersprüchliche Überschreibungen sind verboten, und vollständige Kalenderaufrufe setzen ihn zurück. Die beiden DP-Arbeitsspeicher werden an jedem öffentlichen Familienaufruf neu aufgebaut. Fehler-, Metrik- und Protokollzustand ist nicht semantisch.

## Stufe 2 — DISCOVERY 01: der gewöhnliche Rest

### Was zunächst angenommen wurde

Der erste echte Produktionsweg `MonsterSave` delegiert an `OldRemainder`. Die Altlogik speichert den gewöhnlichen Rest im Bereich 0 bis M−1. Der große Modulwert ist eine eigene exakte APL-Ganzzahl der Produktion; keine Referenzfunktion ist im Aufrufweg beteiligt.

### Was untersucht wird

Der kanonische Plan fordert M, 2M, 3M und M+1. Die unabhängige Testreferenz erwartet M, M, M und 1. Für den Altweg sind 0, 0, 0 und 1 vorhergesagt. `Stage02SaveRegression` prüft echte Gleichheit; `RunStage02Tests` führt vorher die unveränderte ursprüngliche Testsuite aus und verlangt die drei genau erwarteten Abweichungen sowie die grüne Kontrolle. Die tatsächliche native Beobachtung steht noch aus. Die normative Referenz und die akzeptierten Bootstrap-Dateien bleiben unverändert. Der Flicken PATCH01 ist noch nicht vorhanden.

### Was sich tatsächlich zeigte

Am 13.12.2026 bestätigte NARS2000 die Vorhersage. Bei M, 2M und 3M lieferte der Altweg jeweils 0, die Referenz M. Die drei Vergleiche scheiterten erwartungsgemäß. M+1 ergab beiderseits 1. Die unveränderte ursprüngliche Suite bestand. Der beobachtete Fehler liegt in der Darstellung der Restklasse 0. Ein gewöhnlicher Rest genügt der verlangten Spanne 1 bis M an dieser Stelle nicht. [Belege der Stufe 2](audit_evidence/STAGE02_DISCOVERY01_20261213.md).

## Stufe 3 — PATCH 01

### Was der Flicken umgeht

`MonsterSave` ruft jetzt `SavePatch` auf. Der Flicken bezieht seinen Rest für jede Eingabe aus dem unveränderten `OldRemainder`. Nur wenn dieser Rest 0 ist, setzt er die lokale Variable auf M. Dadurch bleibt das alte Verhalten separat prüfbar. Weder die Referenz noch ein veränderlicher globaler Zustand werden im Produktionsweg benötigt.

### Warum der Flicken gleichwertig ist

Für jede ganze Zahl x gilt x = qM + r mit 0 ≤ r < M. Ist r positiv, so hat x−1 den Rest r−1 und SAVE liefert r. Ist r gleich 0, so hat x−1 den Rest M−1 und SAVE liefert M. Das gilt auch für x = 0 und für negative Eingaben. Der Flicken nimmt genau diese Fallunterscheidung vor.

Die bisherige Regression läuft jetzt für alle vier Eingaben ohne Fehlerfang. Der Test ruft den Altweg zusätzlich direkt auf und prüft die drei historischen Abweichungen und die Kontrolle. Die neue Suite prüft für k von −3 bis 3 die Eingaben kM−1, kM und kM+1 gegen feste Werte und die unabhängige Referenz.

### Ergebnis der nativen Prüfung

Der Altweg liefert für M, 2M, 3M und M+1 weiterhin 0, 0, 0 und 1. Der aktive Weg liefert M, M, M und 1. Alle vier Vergleiche, die 21 Grenzfälle und die ursprüngliche Suite bestanden. [Prüfbericht der Stufe 3](audit_evidence/STAGE03_PATCH01_20261213.md).

## Stufe 4 — DISCOVERY 02

### Was zunächst angenommen wurde

Die alte Tageszählung behandelt beide Seiten des Gründungstags F = −15055671 gleich. Der aktive Aufruf `MonsterDayTag` übernimmt von `OldDayTag` den doppelten absoluten Abstand zu F. Das Ergebnis ist stets gerade.

### Was untersucht wird

Für F−2 und F−1 sagt der Altweg die korrekten Werte 4 und 2 voraus. Für F selbst ergibt er 0, für F+1 und F+2 liefert er 2 und 4. Die Referenz verlangt dort 1, 3 und 5. Der Test prüft zunächst beide Werte gegen feste Vorgaben. Die beiden früheren Tage müssen den Gleichheitsvergleich unmittelbar bestehen. Für die übrigen drei Tage muss der Vergleich nach bestätigter Ungleichheit einen Fehler auslösen. Die tatsächliche native Beobachtung steht noch aus.

### Ergebnis der nativen Prüfung

Die Tageszahlen für die fünf Tage um den Gründungstag waren im Altweg 4, 2, 0, 2, 4 und in der Referenz 4, 2, 1, 3, 5. Die beiden frühen Kontrollen und alle bisherigen Tests bestanden. Genau die drei Vergleiche ab dem Gründungstag scheiterten wie erwartet. [Prüfbericht der Stufe 4](audit_evidence/STAGE04_DISCOVERY02_20261213.md).

## Stufe 5 — PATCH 02

### Was der Flicken umgeht

`MonsterDayTag` ruft nun `DayTagWithFoundationScar` auf. Der unveränderte Aufruf von `OldDayTag` liefert weiterhin auf beiden Seiten dieselbe gerade Zahl. Ab dem Gründungstag F erhöht der Flicken diesen Wert um eins. Die zweite historische Prüfung bleibt erhalten und setzt das Ergebnis am Gründungstag auf 1, falls es dort von 1 abweicht. Alle Zwischenwerte sind lokal.

### Warum der Flicken gleichwertig ist

Für einen positiven Abstand d gibt der Altweg vor und nach F jeweils 2d zurück. Vor F stimmt das bereits. Nach F ergibt der Zuschlag die verlangte ungerade Tageszahl 2d+1. Am Gründungstag wird aus 0 durch den ersten Schritt 1, sodass die zweite Prüfung den korrekten Wert behält.

Die fünf Gleichheitsprüfungen der Stufe 4 laufen direkt ohne Fehlerfang. Die Zusatzsuite vergleicht für die fünf Abstände 3, 15055670, 15055671, 15055672 und 10³⁰ jeweils beide Seiten gegen feste Werte und gegen die unabhängige Referenz. Auf der späteren Seite liegen dabei auch die Tage −1, 0 und 1.

### Ergebnis der nativen Prüfung

Der aktive Tageszähler und die Referenz lieferten jeweils 4, 2, 1, 3, 5. Der alte Zähler blieb bei 4, 2, 0, 2, 4. Alle fünf Vergleiche, zehn zusätzliche Tagesfälle bis zum Abstand 10³⁰ und die bisherigen Regressionen bestanden. [Prüfbericht der Stufe 5](audit_evidence/STAGE05_PATCH02_20261213.md).

## Stufe 6 — DISCOVERY 03

### Was zunächst angenommen wurde

Der historische Aufruf `MonsterDistance` überlässt `OldDistance` die gesamte Berechnung. Dieser Weg verwendet für beide Tage den bereits geflickten Tageszähler und bildet den Betrag der Differenz. Dabei wird angenommen, die Tageszahlen seien auf einer durchgehenden Zeitachse angeordnet.

### Was untersucht wird

Die Referenz zählt beide Randtage mit. Bei identischen Tagen verlangt sie Abstand 1 und Richtung 2. Der Altweg ergibt dort 0. Auch an verschiedenen Tagen kann der Betrag der Differenz zu klein oder zu groß sein. Für die acht Fälle gelten folgende feste Erwartungen. Die Tagesangaben sind Abstände vom Gründungstag F = −15055671.

| Fall | Start relativ zu F | Ziel relativ zu F | Altweg | Referenz |
| --- | --- | --- | --- | --- |
| 1 | 0 | 0 | 0 | 1 |
| 2 | 0 | 1 | 2 | 2 |
| 3 | 1 | 0 | 2 | 2 |
| 4 | −1 | 0 | 1 | 2 |
| 5 | −2 | −1 | 2 | 2 |
| 6 | −1 | 1 | 1 | 3 |
| 7 | 1 | −1 | 1 | 3 |
| 8 | 0 | 2 | 4 | 3 |

Der Test prüft beide Werte in jedem Fall unabhängig gegen die Tabelle. Die Kontrollen laufen ohne Fehlerfang. Bei den fünf erwarteten Abweichungen prüft der Test die Ungleichheit noch vor dem abgefangenen Vergleich.

### Ergebnis der nativen Prüfung

Bei acht Tagespaaren gab es fünf erwartete Abweichungen und drei Übereinstimmungen. Bei gleichen Tagen lieferte der Altweg 0 und die Referenz 1. Alle vorherigen Regressionen bestanden. [Prüfbericht der Stufe 6](audit_evidence/STAGE06_DISCOVERY03_20261213.md).

## Stufe 7 — PATCH 03

### Was der Flicken umgeht

`PatchedCounts` ermittelt zuerst beide Tageszahlen über `DayTagWithFoundationScar` und ruft anschließend den unveränderten `OldDistance` auf. Weicht dessen Ergebnis vom Betrag der zeitlichen Differenz ab, ersetzt er es durch diesen Betrag. Erst danach addiert er eins. Die Summe der Tageszahlen liefert die Verbindung. Die Richtung ist zunächst 2 und wird für ein früheres Ziel auf 1, für ein späteres auf 3 gesetzt. `MonsterDistance` entnimmt dem Ergebnis das dritte Feld. Sämtliche Zwischenwerte sind lokal.

### Warum der Flicken gleichwertig ist

Ob der alte Abstand erhalten bleibt oder überschrieben wird, nach der Prüfung entspricht er dem Betrag der Differenz von Zieltag und Ausgangstag. Das anschließende Plus eins zählt beide Randtage mit und ergibt bei gleichen Tagen genau 1. Am Gründungstag selbst liefert das Paar aus zweimal demselben Tag die fünf Felder 1, 1, 1, 2, 2.

Die acht bisherigen Vergleiche laufen ohne Fehlerfang. Die zusätzliche Prüfung vergleicht alle fünf Felder für 49 geordnete Paare mit der unabhängigen Referenz. Die sieben ausgewählten Tage ergeben sich aus den Abständen −10³⁰, −2, −1, 0, 1, 2 und 10³⁰ zum Gründungstag. Das umfasst beide Richtungen und sieben Paare mit gleichen Tagen.

### Ergebnis der nativen Prüfung

Die acht Abstände stimmten mit der Referenz überein. Alle 49 Tagespaare bestanden den Vergleich der fünf Felder. Für gleiche Tage ergaben sich Abstand 1 und Richtung 2. Auch die bisherigen Tests bestanden. [Prüfbericht der Stufe 7](audit_evidence/STAGE07_PATCH03_20261213.md).

## Stufe 8 — DISCOVERY 04

### Was zunächst angenommen wurde

`GetStoneTableThroughLegacyBuilder` beginnt mit den fünf Werten 17, 29, 43, 71 und 101. Für jede weitere Zeile ruft der Produktionsweg `MutateStonesWrong` auf. Die alte Rechnung überschreibt die fünf Werte in derselben lokalen Zeile nacheinander. Dabei wurde angenommen, jeder Schritt könne sofort sein Ergebnis speichern.

### Was untersucht wird

Der erste Stein der zweiten Zeile ergibt sich auf beiden Wegen aus 17² + 3 × 29 + 2 = 378. Beim zweiten Stein verwendet der Altweg diesen neuen Wert und erhält 29² + 5 × 43 + 378 = 1434. Die Referenz liest weiterhin 17 und erhält 1073. Die folgenden Schritte lesen ebenfalls schon ersetzte Werte.

| Zweite Zeile | Weizen | Gerste | Salz | Bitter | Rot |
| --- | --- | --- | --- | --- | --- |
| Erwarteter Altweg | 378 | 1434 | 3780 | 9932 | 25047 |
| Erwartete Referenz | 378 | 1073 | 2375 | 6195 | 10493 |

Die Suite prüft diese beiden Zeilen gegen feste Vorgaben und vergleicht alle 46 Zeilen einzeln. Übereinstimmende Zeilen durchlaufen die Gleichheitsprüfung ohne Fehlerfang. Bei abweichenden Zeilen muss der Vergleich nach festgestellter Ungleichheit einen Fehler auslösen. Die Zahl der Abweichungen in den weiteren Zeilen wird im Lauf ermittelt.

### Ergebnis der nativen Prüfung

Die erste Zeile und der erste Stein der zweiten Zeile stimmten überein. Die übrigen 224 Stellen wichen ab. Damit waren eine vollständige Zeile grün und 45 Zeilen erwartungsgemäß rot. Alle früheren Tests bestanden. [Prüfbericht der Stufe 8](audit_evidence/STAGE08_DISCOVERY04_20261213.md).

## Stufe 9 — PATCH 04

### Was der Flicken umgeht

`GetStoneTableThroughLegacyBuilder` ruft für jeden Übergang `StonePatch` auf. Der Flicken sichert alle fünf Eingabewerte und ruft `MutateStonesWrong` auf einer zweiten Kopie auf. Die alte Funktion bleibt vollständig erhalten. Ihre Rückgabe dient als Arbeitsvektor, in dem der Flicken alle fünf Plätze überschreibt. Erst nach dem letzten Ersatz wird die Zeile zurückgegeben.

### Warum der Flicken gleichwertig ist

Alle fünf Berechnungen lesen ausschließlich die gesicherte Eingabe und gegebenenfalls den Zeilenindex. Deshalb kann ein bereits ersetzter Stein keinen späteren Wert verändern. Bei gleicher Ausgangszeile ergibt jeder Übergang alle fünf Werte der Referenz. Da die erste Zeile feststeht, gilt dies schrittweise für die gesamte Tabelle.

Der Test prüft die 46 aktiven Zeilen ohne Fehlerfang. Für jeden der 45 Übergänge prüft er zusätzlich die Ausgabe und den unveränderten Zustand der Eingabe. Die getrennte historische Kette muss die 224 in Stufe 8 beobachteten Abweichungen reproduzieren.

### Ergebnis der nativen Prüfung

Alle 230 Steine der 46 Zeilen stimmten mit der Referenz überein. Jeder der 45 Einzelübergänge bewahrte die Eingabe. Die separate Altkette zeigte erneut 224 Abweichungen. Alle bisherigen Regressionen bestanden. [Prüfbericht der Stufe 9](audit_evidence/STAGE09_PATCH04_20261213.md).

## Stufe 10 — DISCOVERY 05

### Was zunächst angenommen wurde

`BuildHiddenWithBackwardStorage` liest die rückwärts angeordneten Koeffizienten passend zur jeweiligen Nähe. Er addiert die fünf Steine einzeln, speichert mit `SavePatch` und führt sieben Mahlgänge aus. Die Steinwahl behält den alten Platzhalter vor dem ersten Mahlgang. Der Speicher beginnt mit dem fernsten Tropfen und endet mit dem nächsten.

Der historische Leser `OldHiddenDirect` behandelt die gewünschte Nähe als unmittelbare Platznummer. `MonsterHidden` ruft diesen Leser auf.

### Was untersucht wird

Die Prüfung trennt Berechnung und Ablage vom späteren Zugriff. Für jedes der drei Tagespaare vergleicht sie die vollständige physische Folge mit den Referenzwerten in der Reihenfolge 7, 6, 5, 4, 3, 2, 1. Danach vergleicht sie jeden direkt gelesenen Wert mit der Referenz für die angeforderte Nähe. Nur die Mitte hat in beiden Reihenfolgen dieselbe Platznummer. Erwartet werden pro Paar eine Übereinstimmung und sechs tatsächlich verschiedene Werte.

### Ergebnis der nativen Prüfung

Bei drei Tagespaaren waren alle 21 Speicherplätze korrekt rückwärts belegt. Der Direktzugriff traf jeweils nur die vierte Position. Die 18 übrigen Zugriffe wichen wie erwartet ab. Alle früheren Tests bestanden. [Prüfbericht der Stufe 10](audit_evidence/STAGE10_DISCOVERY05_20261213.md).

## Stufe 11 — PATCH 05

### Was der Flicken umgeht

Der alte Direktleser und die rückwärtige Ablage bleiben erhalten. `MonsterHidden` ruft jetzt `HiddenByNearness` auf. Diese Funktion übersetzt ausschließlich den angeforderten Index. Die sieben gespeicherten Werte bleiben an ihren bisherigen Plätzen.

### Warum der Flicken gleichwertig ist

Der Schreiber legt Wert k auf Platz 8−k. Der Leser greift für dieselbe Nähe k genau auf diesen Platz zu. Die Plätze 7 bis 1 decken alle sieben Werte jeweils einmal ab. Die vierte Position bleibt dabei unverändert.

Die ursprünglichen 21 Vergleiche des aktiven Wegs laufen ohne Fehlerfang. Der alte Direktleser muss weiterhin die 18 Abweichungen zeigen. Die Zusatzsuite prüft alle sieben Plätze mit verschiedenen Testwerten und mit vier weiteren Tagespaaren. Sie umfasst den Tag 0, zwei entgegengesetzte Richtungen zwischen F−10³⁰ und F+10³⁰ sowie den identischen Tag F−10³⁰. Jeder zusätzliche Zugriff wird gegen eine Sicherung des Speichers geprüft.

### Ergebnis der nativen Prüfung

Für die drei Tagespaare stimmten sämtliche 21 aktiven Zugriffe. Der historische Leser zeigte weiterhin 18 Abweichungen. Sieben unterscheidbare Testwerte und 28 weitere reale Zugriffe bestätigten die Zuordnung bei unverändertem Speicher. [Prüfbericht der Stufe 11](audit_evidence/STAGE11_PATCH05_20261213.md).

## Stufe 12 — DISCOVERY 06

### Was zunächst angenommen wurde

`MonsterPrior` reicht die gewünschte Position und Schrittzahl an `LegacyPrior` weiter. Dieser zieht die Schrittzahl von der Position ab und verwendet das Ergebnis unmittelbar als Index im Vektor der 46 sichtbaren Tropfen. Der Indexursprung bleibt eins.

### Was untersucht wird

Die unabhängige Testachse beginnt mit den verborgenen Tropfen 7 bis 1 und setzt sich mit den 46 sichtbaren Werten fort. Für das Tagespaar aus zweimal dem Gründungstag erzeugt die Referenz beide Folgen. Die Produktion erhält allein die sichtbaren Werte als Testeingabe. Bei einem, drei und sieben Schritten zurück liegen 45, 43 und 39 Zugriffe im sichtbaren Bereich. Die übrigen elf Zugriffe betreffen die Positionen 0 bis −6.

Die Probe vergleicht bei diesen elf Fällen den Ergebniscode und den Fehlertyp mit einer unmittelbaren Indizierung desselben Speichers. Liefert der Interpreter einen Wert, wird dieser direkt mit der Referenz verglichen. Die Klassifikation verwendet 0 für den bestätigten Zugriffsfehler, 1 für Gleichheit und 2 für einen abweichenden Wert. Die tatsächliche Verteilung wird nativ ermittelt.

### Ergebnis der nativen Prüfung

Alle 127 positiven Rückgriffe lieferten die Referenzwerte. Die elf Zugriffe auf Positionen 0 bis −6 scheiterten wie die unmittelbare Indizierung. Die Einzelprobe bestätigte alle sieben Grenzen und die gültige Position 1. Die bisherigen Tests bestanden. [Prüfbericht der Stufe 12](audit_evidence/STAGE12_DISCOVERY06_20261213.md).

## Stufe 13 — PATCH 06

### Was der Flicken umgeht

`MonsterPrior` reicht zwei Vektoren und das Paar aus Position und Schrittzahl an `PriorPatch` weiter. Ist die Differenz positiv, bleibt der ursprüngliche Zugriff über `LegacyPrior` erhalten. Für die Positionen 0 bis −6 verwendet der Flicken `HiddenByNearness` und die rückwärtige Produktionsablage. Der Leser verändert keinen der beiden Vektoren.

### Warum der Flicken gleichwertig ist

Für einen verborgenen Tropfen der Nähe k liegt die Position bei 1−k. Der Flicken berechnet daher k als 1 minus Position. So ergibt Position 0 die Nähe 1 und Position −6 die Nähe 7. Die Umrechnung auf den physischen Platz übernimmt der bisherige Leser.

Für das Paar aus zweimal dem Gründungstag werden die 138 Ergebnisse des aktiven Weges und die elf belegten Indexfehler des Altwegs getrennt geprüft. Acht verschiedene Testwerte decken die Positionen −6 bis 1 ab. Für die beiden Richtungen zwischen F−1 und F+1 folgen jeweils 138 zusätzliche Vergleiche. Die sichtbaren Werte stammen aus der Testreferenz. Die verborgene Ablage erzeugt der Produktionsweg.

### Ergebnis der nativen Prüfung

Alle 138 Zugriffe stimmten mit der Referenz überein. Die acht Grenzwerte und 276 weiteren Zugriffe bestanden bei unveränderten Eingaben. Der alte Weg zeigte weiterhin die elf Indexfehler. [Prüfbericht der Stufe 13](audit_evidence/STAGE13_PATCH06_20261213.md).

## Stufe 14 — DISCOVERY 07

### Was zunächst angenommen wurde

Der alte Leser `LegacyGrindRow` interpretiert den übergebenen Index als Abstand zur ersten Datenzeile. Die elf gespeicherten Zeilen sind vollständig. Der Aufrufer `OneVisibleDrop` übergibt die Mahlgangnummern 1 bis 11. Der APL-Indexursprung bleibt eins.

### Was untersucht wird

Index 0 soll die erste Datenzeile ergeben. Für die Mahlgänge 1 bis 10 ist jeweils die Folgezeile zu erwarten. Beim elften Zugriff würde der Leser die fehlende zwölfte Zeile anfordern.

Für das Tagespaar aus zweimal dem Gründungstag prüft die zweite Probe die tatsächlichen Rückgriffe, den Anfangswert und die ersten zehn produktiven Rechenschritte gegen eine unabhängige Rechnung aus den verschobenen Referenzzeilen. Danach vergleicht sie Ergebniscode und Fehlertyp der unmittelbaren Indizierung von Zeile 12 mit dem elften Einzelschritt und dem vollständigen Aufruf von `OneVisibleDrop`.

### Ergebnis der nativen Prüfung

Die erste Datenzeile steht am alten Index 0. Die Mahlgänge 1 bis 10 lasen jeweils die folgende Zeile. Der elfte Zugriff und der vollständige Aufruf scheiterten mit demselben Fehlertyp wie die direkte Indizierung außerhalb der Tabelle. Die früheren Prüfungen bestanden. [Prüfbericht der Stufe 14](audit_evidence/STAGE14_DISCOVERY07_20261213.md).

## Stufe 15 — PATCH 07

### Was der Flicken umgeht

`MonsterGrindTable` stellt den elf ursprünglichen Zeilen eine dauerhafte Nullzeile voran. Der fünfte Nullwert bezeichnet keine Steinart. Die tatsächlichen Steinarten tragen die Nummern 1 bis 5. Der alte Leser und die komplette Schleife von `OneVisibleDrop` bleiben erhalten.

### Warum der Flicken gleichwertig ist

Der Leser greift beim Mahlgang g auf die physische Zeile 1+g zu. Dort liegt jetzt die g-te Datenzeile. Der erste Mahlgang überspringt die Nullzeile und der elfte findet die letzte Datenzeile. `MonsterVisible` schreibt jeden der 46 fertigen Tropfen in den lokalen Speicher, bevor der nächste Tropfen seine drei Rückgriffe ausführt.

Die ursprünglichen Sonden verwenden die alte Tabelle. Eine getrennte Testkopie führt die frühere Schleife mit dieser Tabelle aus. Der aktive Aufruf muss den ersten Tropfen ohne Fehlerfang liefern. Drei vollständige Folgen werden mit der unabhängigen Referenz verglichen. Arbeitswerte, Steintabelle und rückwärtige Ablage müssen unverändert bleiben.

### Ergebnis der nativen Prüfung

Die Nullzeile steht dauerhaft am Index 0. Alle elf Mahlzeilen und 138 sichtbaren Tropfen in drei vollständigen Folgen stimmen mit der Referenz überein. Der alte Zugriff bleibt als Regression belegt. [Prüfbericht der Stufe 15](audit_evidence/STAGE15_PATCH07_20261213.md).

## Stufe 16 — DISCOVERY 08

### Was zunächst angenommen wurde

`OldPermutationUnrank0` ordnet die sechs Schüsselkennungen lexikografisch. Für die erste Kennung gibt es je 120 mögliche Fortsetzungen, danach je 24, 6, 2, 1 und 1. Der Quotient wählt die nächste Kennung aus der verbleibenden geordneten Liste. Mit dem Rest geht es im gewählten Block weiter.

`MonsterOrderFromValue` berechnet aus dem Tropfenwert v die Ordnungsnummer 1 + ((v−1) mod 720) und übergibt sie unmittelbar an den alten Entpacker. Die alte Nummerierung beginnt jedoch bei 0.

### Was untersucht wird

Die Prüfung vergleicht die 720 zulässigen Altränge mit der unabhängigen Referenz. Jede Folge muss genau die sechs Kennungen enthalten und lexikografisch auf die vorherige folgen. Da es genau 6! = 720 Anordnungen gibt, belegt eine streng wachsende Folge von 720 solchen Permutationen die vollständige Ordnung.

Beim Tropfenwert 1 wird die Folge 1, 2, 3, 4, 6, 5 erwartet, während die Referenz 1, 2, 3, 4, 5, 6 verlangt. Die Probe vergleicht für die Werte 1 bis 719 jede tatsächlich gelesene Folge mit der verlangten und der nächsten Folge. Beim Wert 720 erwartet sie denselben Fehler wie beim direkten Aufruf mit dem unzulässigen Altrang 720. Die Werte 721 und 1440 prüfen die Wiederholung nach einem weiteren Umlauf.

### Ergebnis der nativen Prüfung

Alle 720 gültigen Altränge stimmen mit der unabhängigen Referenz überein. Der historische Aufruf liefert bei 1 bis 719 die jeweils nächste Ordnung. Bei 720 und 1440 erreicht er den unzulässigen Rang 720. [Prüfbericht der Stufe 16](audit_evidence/STAGE16_DISCOVERY08_20261213.md).

## Stufe 17 — PATCH 08

### Was umgangen wird

Der alte Aufrufer übergibt die Ordnungsnummer direkt an den Entpacker. Deshalb liefert er bei den Tropfenwerten 1 bis 719 bereits die nächste Anordnung und scheitert bei 720. Derselbe Aufruf bleibt unter `OldOrderFromValue` für die historische Prüfung erhalten. Der Entpacker `OldPermutationUnrank0` behält seinen Bereich 0 bis 719.

`MonsterOrderFromValue` ruft jetzt `OrderPatchFromValue` auf. Der Flicken berechnet zuerst die einbasierte Ordnungsnummer als 1 + ((v−1) mod 720). Erst danach zieht er eins ab und übergibt den so ermittelten Altrang an denselben Entpacker.

### Warum der Umweg gleichwertig ist

Die n-te lexikografische Anordnung hat genau n−1 Vorgänger. Für jede Ordnungsnummer von 1 bis 720 liegt der Altrang daher im zulässigen Bereich. Ein Vielfaches von 720 erhält die Nummer 720 und damit den Altrang 719. Der Folgewert beginnt wieder bei Altrang 0. Beide Rechenschritte bleiben im Quelltext sichtbar.

Die unveränderte Gleichheitsprüfung der Stufe 16 läuft für 1, 719 und 720 ohne Fehlerfang. Die neue Probe vergleicht jede der 720 aktiven Anordnungen mit der unabhängigen Referenz, prüft die sechs Kennungen und die lexikografische Reihenfolge. Weitere 18 Fälle haben feste Sollfolgen. Dazu gehören 0, −1, −720, 721, 1440 und 1441 sowie die Werte unmittelbar vor, auf und nach M, −M, 720M und −720M mit M = 2¹²⁷−1.

### Ergebnis der nativen Prüfung

Der Flicken übergibt den alten Rang erst nach der vollständigen einbasierten Berechnung. Alle 720 lexikografischen Anordnungen und 18 zusätzliche Grenzfälle stimmen in jeder der 4428 Kennungen. Der historische Rangversatz bleibt belegt. [Prüfbericht der Stufe 17](audit_evidence/STAGE17_PATCH08_20261213.md).

## Stufe 18 — DISCOVERY 09

### Was zunächst angenommen wurde

Die alte Küche versteht unter der ersten Schüssel immer die Schüssel mit der Kennung 1. Ebenso liest sie die Kennungen 2 und 3 für die nächsten beiden Einschenkungen. Die Reihenfolge des Tropfens liegt im Aufruf bereits vor. Beim Lesen der Schüsselinhalte lässt `LegacyPours` sie unberücksichtigt.

### Was untersucht wird

Für den Gründungstag als Ausgangs- und Zieltag füllt `InitialBowlsThroughOldFactory` die Schüsseln mit 87617, 136163, 289447, 724205, 944789 und 1907167. Alle Inhalte sind verschieden. Für jede der 720 Anordnungen beginnt die Prüfung erneut mit diesen sechs Werten und der ersten Steinzeile. Die drei Faktoren 17, 29 und 43 sind positiv und alle Summen bleiben kleiner als M. Damit stimmt eine Menge genau dann, wenn an ihrer Position die entsprechende feste Kennung steht.

Beim Tropfenwert 391 lautet die Reihenfolge 4, 2, 3, 1, 5, 6. Die erste Einschenkung verwendet im alten Weg 87617 und ergibt 1642373. An der ersten Position verlangt die Referenz den Inhalt 724205 der vierten Schüssel und damit 12464369. Die nächsten beiden Mengen stimmen. Die Tropfenwerte 55 und 7 isolieren entsprechend die zweite und die dritte Einschenkung.

Je Position halten 5! = 120 Anordnungen eine bestimmte Kennung fest. Über die ersten drei Positionen sind daher 360 Übereinstimmungen und 1800 Abweichungen zu erwarten. Die drei hinteren Positionen bleiben bei allen 720 Anordnungen leer. Nur 3! = 6 Anordnungen belassen die ersten drei Kennungen gleichzeitig auf ihren Positionen. Bei den übrigen 714 erwartet die Probe einen Fehler der Gleichheitsprüfung, nachdem sie die tatsächlichen Mengen einzeln geprüft hat.

### Ergebnis der nativen Prüfung

Der alte Weg trifft bei 360 von 2160 Einschenkungen die richtige Schüssel. Die übrigen 1800 weichen ab. Nur sechs der 720 vollständigen Folgen stimmen. Alle 2160 hinteren Positionen bleiben leer. [Prüfbericht der Stufe 18](audit_evidence/STAGE18_DISCOVERY09_20261213.md).

## Stufe 19 — PATCH 09

### Was umgangen wird

Die alte Küche greift immer auf die Kennungen 1, 2 und 3 zu. Für 714 der 720 Anordnungen weicht deshalb mindestens eine Menge ab. Die historische Probe ruft weiterhin `LegacyPours` auf und vergleicht diese Mengen mit den unabhängigen Vorgaben.

`MonsterPours` führt jetzt über `PatchedPours`. Bei jedem Aufruf legt `InstallOrderAliases` die sechs Kennungen der aktuellen Anordnung in einem lokalen Vektor ab. `BowlByLegacyPosition` liest die Kennung an der gewünschten Position und holt damit den Inhalt der Schüssel. Alle drei Einschenkungen verwenden diesen Zugriff.

### Warum der Umweg gleichwertig ist

An Position j steht genau die Kennung, die der Tropfen für Position j bestimmt. Beim Tropfenwert 391 liest die erste Einschenkung damit die vierte Schüssel und im Beispiel der Stufe 18 den Inhalt 724205. Die Steine, die Zuschläge und die drei leeren Positionen bleiben unverändert. Die Zuordnung gilt nur während dieses Aufrufs.

Die ursprüngliche Gleichheitsprüfung läuft für alle 720 Anordnungen ohne Fehlerfang. Die aktive Probe prüft zusätzlich jeden der sechs Zugriffe und hält die Anordnung sowie beide Mengenfolgen fest. Die zweite Probe verwendet für den Gründungstag als Ausgangs- und Zieltag die echten Tropfen 1 bis 46 mit ihren jeweiligen Steinzeilen. Um ausschließlich das Einschenken zu prüfen, beginnt jeder Einzelversuch mit denselben Anfangsinhalten. Die Prüfungen vergleichen nach jedem Aufruf die vier Eingabefelder einzeln mit der Sicherung.

### Ortsmarken im Test

Drei Gesamtläufe des ersten Kandidaten brachen mit LIMIT ERROR ab. Die getrennte Diagnose mit Positionsmarken erreichte dagegen das Ende der Aufrufkette. Die beiden Testdateien halten jetzt unmittelbar vor den einzelnen Anweisungen die Nummer der Datei mal 1000 zuzüglich der ursprünglichen Zeilennummer und den laufenden Index fest. Die Marken werden ausschließlich von der Prüfung ausgelesen. Kein Ergebnis, keine Schleifengrenze und keine Bedingung werden daraus berechnet. Der Rechenweg und sämtliche Vergleiche bleiben erhalten. Die genaue Ursache der Grenzmeldung ist offen.

Der Aufruf von RunStage17Tests am Punkt 18104 kehrte im Lauf 49116811423 mit LIMIT ERROR zurück. Die Testmarken werden daher auch in den drei vorhergehenden Testdateien gesetzt. Sie erlauben die Zuordnung zur ursprünglichen Anweisung und zur laufenden Schleife. Der Eingriff beschränkt sich auf die Protokollierung.

### Ergebnis der nativen Prüfung

Alle 720 Schüsselreihenfolgen liefern die richtigen Mengen. Die unabhängige Kontrolle bestätigt auch alle 46 Tropfen mit ihren Steinzeilen. Der historische Fehlweg bleibt nachweisbar. [Prüfbericht der Stufe 19](audit_evidence/STAGE19_PATCH09_20261213.md).

## Stufe 20 — DISCOVERY 10

### Was zunächst angenommen wurde

Vor dem Rühren eines Tropfens stehen alle Einschenkungen fest. Der alte Rührer nimmt an, dass er jede Schüssel direkt nach ihrer Berechnung überschreiben kann. In `LegacyStirInPlace` lesen und schreiben die sechs Rechenschritte daher denselben lokalen Schüsselvektor.

### Was untersucht wird

Der erste Schritt liest noch die ursprünglichen Werte. Ab der zweiten Position enthält die linke Nachbarschüssel bereits das neue Ergebnis. Bei der sechsten Position wurde auch die rechte Nachbarschüssel schon verändert, weil sie die erste Position der Runde einnimmt. Beim ersten Tropfen des Gründungstags ist die Reihenfolge 6, 3, 2, 1, 4, 5. Damit liest Schüssel 3 links bereits den neuen Inhalt von Schüssel 6.

Die Probe verwendet den Gründungstag als Ausgangs- und Zieltag. Im Einzelversuch erhält der alte Rührer vor jedem Tropfen den korrekten Vorzustand aus der Referenz. In der fortgesetzten Folge verwendet er jeweils sein eigenes Ergebnis und berechnet daraus auch die nächsten Einschenkungen. Eine getrennte Rechnung wählt für jeden Nachbarn ausdrücklich den alten oder bereits erneuerten Wert und prüft so den vermuteten Fehler für jede Schüssel.

Für diese 46 Tropfen werden bei richtigem Vorzustand 46 Übereinstimmungen und 230 Abweichungen erwartet. In der fortgesetzten Folge wird nur für die zuerst gerührte Schüssel des ersten Tropfens eine Übereinstimmung erwartet. Am Ende stehen die Ergebnisse des vollständigen Produktionsaufrufs und des unveränderten `ApplyVisible` zum Vergleich mit den beiden schrittweise berechneten Folgen bereit.

### Flicken für die Eingabeprüfung

Bei Anordnung 123 hielt der Test am Prüfpunkt 18090 mit LIMIT ERROR. Die zusätzliche Verschachtelung für den Aufruf von AssertEqual entfällt an dieser Stelle und an den vier gleichartigen Stellen der beiden folgenden Tests. Der strikte Vergleich ≡ findet jetzt im Schleifenkörper statt. Die beiden indizierten Felder, die Meldung und der Fehler bei Abweichung bleiben erhalten. Jede Prüfung beginnt weiterhin mit der Form des Pakets. Die tatsächliche Ursache der Interpretergrenze ist offen. An der Produktionsrechnung ändert dieser Flicken nichts.

### Ergebnis der nativen Prüfung

Das direkte Überschreiben beim Rühren verfälscht 230 von 276 Schüsselinhalten bei korrektem Vorzustand und 275 von 276 beim Fortsetzen derselben Folge. Alle 46 historischen Gleichheitsprüfungen scheitern wie erwartet. [Prüfbericht der Stufe 20](audit_evidence/STAGE20_DISCOVERY10_20261213.md).

## Stufe 21 — PATCH 10

### Was umgangen wird

Der historische Rührer überschreibt einen Schüsselinhalt, bevor alle Nachbarn ihn gelesen haben. `OldStir` und `OldApplyVisible` rufen diesen unveränderten Rührer für die Fehlerprobe weiterhin auf. Damit bleiben die historischen Einzelversuche und die fortgesetzte Folge nachprüfbar.

`MonsterStir` bestimmt zuerst die Einschenkungen. Danach legt `StirOneDropViaShadow` zwei getrennte Kopien der sechs Schüsselinhalte an. `vaultOld` dient während der ganzen Runde als einzige Quelle der alten Inhalte. In `pending` steht nach jeder Berechnung das Ergebnis für die gerade gerührte Kennung. Nach dem sechsten Rechenschritt übernimmt eine eigene Schleife die sechs Ergebnisse in der Reihenfolge der Kennungen.

### Warum der Umweg gleichwertig ist

Die Reihenfolge eines Tropfens enthält jede Kennung genau einmal. Deshalb hat die Rechnung nach sechs Schritten alle ursprünglichen Werte in `pending` ersetzt. Die beiden Nachbarwerte in der Summe und im Produkt stammen in jedem Schritt aus demselben Vorzustand. Keine zuvor gerührte Schüssel kann so die Berechnung der nächsten beeinflussen.

Die unveränderte Gleichheitsprüfung der Stufe 20 läuft für alle 46 Tropfen ohne Fehlerfang im aktiven Weg. Die neue Probe prüft je 276 Inhalte aus den Einzelversuchen und der fortgesetzten Folge. Der vollständige Produktionsaufruf und die unabhängige Referenz liefern zusätzliche Vergleiche für die Endzustände und die Reihenfolge des letzten Tropfens.

### Ergebnis der nativen Prüfung

Bei allen 46 Tropfen stimmen sowohl die 276 einzeln geprüften Schüsselinhalte als auch die 276 fortgesetzten Werte mit der Referenz überein. Die historische Folge bleibt vollständig reproduzierbar. [Prüfbericht der Stufe 21](audit_evidence/STAGE21_PATCH10_20261213.md).

## Stufe 22 — DISCOVERY 11

### Was zunächst angenommen wurde

Nach dem letzten Tropfen enthält das Ordnungsfeld die Reihenfolge von Tropfen 46. Die alte Küche verwendet dasselbe Feld für die Rührfolge jeder weiteren Runde. Sie gibt am Schluss die zuletzt eingetragene Reihenfolge zusammen mit den sechs Endinhalten zurück.

### Lesart A1

In Runde r wird zur Summe der sechs alten Schüsselinhalte zuerst 149 × r addiert. Erst danach wird mit `SavePatch` einmal gespeichert. Dieser gespeicherte Wert bestimmt den Rang und geht in jede der sechs Mischungen derselben Runde ein. A1 legt diese Lesart fest, weil vor dem Zuschlag kein eigener Speicherschritt vorgesehen ist. Die Probe vergleicht den Wert in jeder Runde mit `PostStirSavedSum` und mit der ausdrücklich berechneten Summe samt Zuschlag.

### Was untersucht wird

Bei identischem Ausgangs- und Zieltag am Gründungstag gehört zu Tropfen 46 die Reihenfolge 4, 5, 2, 3, 6, 1. Schon die erste Nachrührrunde hat den Rang 491 und die Rührfolge 5, 1, 3, 6, 2, 4. Die zwölfte Runde hat den Rang 116 und die Rührfolge 1, 6, 5, 2, 4, 3.

Für jede Runde prüft die Probe die Rührfolge und die sechs neuen Inhalte. Anschließend vergleicht sie die tatsächlich ausgegebene Reihenfolge mit der von Tropfen 46. Erwartet werden zwölf abweichende Folgen mit zehn passenden und 62 abweichenden Einzelkennungen. Alle 72 Schüsselinhalte sollen stimmen. Der vollständige Aufruf wird außerdem mit der unabhängigen Referenz `Sauce` verglichen.

### Ergebnis der nativen Prüfung

Alle 72 Schüsselinhalte stimmen. Die historische Ausgabe überschreibt die Reihenfolge von Tropfen 46 in allen zwölf Runden. 62 der 72 Kennungen stehen dadurch an der falschen Position. [Prüfbericht der Stufe 22](audit_evidence/STAGE22_DISCOVERY11_20261213.md).

## Stufe 23 — PATCH 11

### Was umgangen wird

Der alte Rundenschritt ersetzt die zuvor eingetragene Reihenfolge durch die neue Rührfolge. `LegacyPostStir12` verwendet weiterhin dieses Feld für die historische Ausgabe. Im aktiven Weg kopiert `PostStirWithOrderLatch` vor der ersten Nachrührrunde die sechs Kennungen von Tropfen 46 in `orderAt46Latch`. Diese lokale Sicherung wird nur einmal beschrieben.

Jede Runde ruft den unveränderten `LegacyPostStirStep` auf. Die Rührfolge bleibt als `postStirOrderDiagnostic` sichtbar. In der Ausgabe stehen die neuen Schüsselinhalte und die gesicherte Reihenfolge. Der Aufruf zeichnet beide Felder zusammen mit den Rechenwerten der Runde auf. `MonsterPostStir12` gibt weiterhin genau die beiden Ergebnisfelder zurück.

### Warum der Umweg gleichwertig ist

Für das Nachrühren bestimmen die bisherigen Inhalte und die Rundennummer den gespeicherten A1-Wert. Aus diesem Wert folgen Rang und Rührfolge. Die Eingangsreihenfolge von Tropfen 46 wird für diese Rechnung nicht gebraucht. Deshalb kann die Ausgabe während aller zwölf Runden auf die unveränderte Sicherung zugreifen.

Die Probe vergleicht alle zwölf Diagnosezeilen der Produktion mit der unabhängigen Referenz. Bei gleichem Ausgangs- und Zieltag am Gründungstag soll jede Runde die Folge 4, 5, 2, 3, 6, 1 ausgeben. Zwei zusätzliche Aufrufe mit denselben Schüsseln und verschiedenen Eingangsfolgen prüfen die Trennung der Ausgaben. Gezielte Änderungen an der Eingabe und an ausgelesenen Ergebnis- und Diagnosewerten prüfen, ob die übrigen Werte erhalten bleiben.

### Ergebnis der nativen Prüfung

Alle zwölf Nachrührrunden bewahren die Reihenfolge von Tropfen 46. Die 72 Schüsselinhalte und alle Rührordnungen bleiben gleich. Sämtliche sechs Kopierprüfungen bestehen. [Prüfbericht der Stufe 23](audit_evidence/STAGE23_PATCH11_20261213.md).

## Stufe 24 — DISCOVERY 12

### Was zunächst angenommen wurde

Die alte Küche zählt die festen Schüsselkennungen der Reihe nach ab. `OldNextBowlFixedName` erhöht die Kennung um eins und springt bei sechs wieder auf eins. `MonsterNextBowl` erhält zwar das Ergebnis des Nachrührens mit der gesicherten Reihenfolge, fragt aber nur den alten Zähler ab.

### Was untersucht wird

Die unabhängige Referenz nimmt die nächste Schüssel in der Reihenfolge von Tropfen 46. Auf die letzte Position folgt die erste. Für den Gründungstag als Ausgangs- und Zieltag wird die Folge 4, 5, 2, 3, 6, 1 erwartet. Kennung 1 steht an letzter Stelle. Die Referenz nennt daher Kennung 4 als Nachfolger, während die alte Küche Kennung 2 nennt.

Die Probe prüft die sechs Kennungen für jede der 720 Anordnungen. Für eine bestimmte Kennung ist der feste Nachfolger an jeder der sechs möglichen Ausgangspositionen in genau 4! Anordnungen der richtige Nachbar. Das ergibt 6 × 24 = 144 Treffer je Kennung und insgesamt 864 Treffer bei 4320 Abfragen. Sämtliche Nachfolger stimmen nur in den sechs Drehungen der aufsteigenden Folge. Für die übrigen 714 Anordnungen erwartet die Probe einen Fehler beim Vergleich der vollständigen Nachfolgerlisten.

Die zweite Probe berechnet die Ausgabe für den Gründungstag mit allen Tropfen und Nachrührrunden. Sie prüft die sechs Inhalte und die gesicherte Reihenfolge gegen die vollständige Referenz. Anschließend vergleicht sie die Nachfolger mit den festen Vorgaben und mit der entsprechenden Zeile der ersten Probe.

### Ergebnis der nativen Prüfung

Die feste Kennungsfolge liefert 3456 falsche Nachfolger bei 4320 Abfragen. 576 davon betreffen den Übergang von der letzten zur ersten Schüssel. Am Gründungstag liefert der alte Weg nach Schüssel 1 die Kennung 2 statt 4. [Prüfbericht der Stufe 24](audit_evidence/STAGE24_DISCOVERY12_20261213.md).
