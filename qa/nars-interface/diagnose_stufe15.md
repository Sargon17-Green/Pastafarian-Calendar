# Stufe 15 – getrennte Untersuchung der Änderungen an PATCH07

Der Kandidat d03a0c5498bc381c6b611d59db69deaa002a746d und die 79 Ladeprogramme bleiben unverändert. Die Diagnose ersetzt ausschließlich den Schlussabschnitt im flüchtigen Arbeitsbereich. Sie ruft keine vollständige Stufensuite auf und erteilt keine Abnahme. Der vorherige offizielle Stand bleibt Stufe 14.

Jede Phase schreibt sechs Zahlen. Sie bezeichnen den Ergebnistyp von ⎕EC, beide Einträge des Fehlertyps, die zuletzt betretene Anweisung, den Schleifenindex und den Fall. Typ null zeigt einen Fehler an, auch wenn die beiden folgenden Zahlen null sind. Bei den fünf gesonderten Testkopien bezeichnet die Position die Funktionszeile ohne Kopf. Die Kopien überspringen die bereits geprüften älteren Tests. Originaldefinitionen bleiben erhalten. Namen, Quellzeilen und Ausdrücke stehen im Kandidatenmanifest. Ein Fehler der Vorbedingung kann Folgefehler erzeugen.

Die letzten drei Felder haben bei drei Kontrollen eine eigene Bedeutung. Bei „vergleich“ zeigen sie die Gleichheit des ersten Tropfens, die Zahl gleicher Tropfen und die Gleichheit der gesamten Folge an. Bei „form“ prüfen sie die Tabellenform, die elf Datenzeilen und die Nullzeile. Bei „reihen“ zählen sie die erfolgreichen Tabellenvergleiche und vergleichen die Sicherungen von Paket und Arbeitswerten. Diese Felder gelten nur bei fehlerfreier Ausführung.

Die Abschlussmarke bescheinigt nur das Durchlaufen der Diagnose. Vollständigkeit erfordert alle 79 Ladestände sowie alle getrennten Phasendateien und das Prozessende innerhalb der bisherigen Grenze. Fehlende Daten gelten als unbestätigt.
