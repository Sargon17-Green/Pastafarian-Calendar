# Stufe 16 – den Grenzfehler im Aufrufstapel lokalisieren

Quelle `7bd8a92f1f068b82d6963ee045a1217a0c032264` und die 84 Ladeprogramme sind unverändert. Die vollständige kontrollierte Rückgabe des Laufs 49112365483 meldete LIMIT ERROR vor der ersten Rückkehr. Die getrennten Prüfschritte der Stufe 16 hatten zuvor alle 720 Ränge erreicht.

Diese Diagnose verwendet zusätzliche Kopien der Stufeneinstiege 2 bis 16 und der Ordnungsprobe. Die Kopien rufen einander einmal in der ursprünglichen Reihenfolge auf. Die unterste Stufe 1 und alle fachlichen Funktionen bleiben im Original erhalten. Die Positionszuweisungen schreiben ausschließlich in drei neue globale Variablen. Die Diagnose ruft den ursprünglichen Gesamteinstieg nicht nochmals auf und kann keine Stufe abnehmen.

Die ersten drei Zahlen der Rückgabe bezeichnen den Ergebnistyp und das Paar des Fehlertyps. Die letzten drei kennzeichnen die betretene Stufe, den zuletzt besuchten Permutationsrang und die letzte Anweisung ohne Funktionskopf. Stufe 17 im Positionsfeld bezeichnet ausschließlich die gesonderte Kopie der Rangschleife in Stufe 16. Das Archiv enthält zusätzlich die als Unicode-Zahlen gespeicherte Rückgabe, sofern der Interpreter sie bereitstellt. Die Rückkehr aus der Diagnose stellt keine bestandene Fachprüfung dar.
