⍝ Stufe 14: Die alte Tabelle enthält ausschließlich die elf echten Mahlzeilen.

∇ z←LegacyGrindTable
  z←11 5⍴3 5 7 11 1  5 7 11 13 2  7 11 13 17 3  11 13 17 19 4  13 17 19 23 5  17 19 23 29 1  19 23 29 31 2  23 29 31 37 3  29 31 37 41 4  31 37 41 43 5  37 41 43 47 1
∇

∇ z←tabelle LegacyGrindRow g
  z←tabelle[⎕IO+g;]
∇

⍝ Stufe 15: Der alte Leser zählt ab null und bleibt für den historischen Aufruf erhalten.
⍝ Die dauerhafte Nullzeile verschiebt die Daten genau um einen Platz. Steinart 0 bedeutet keine Steinart.
∇ z←MonsterGrindTable;alt;g
  z←12 5⍴0
  ⍝ Der Sammelzugriff z[1+⍳11;]←LegacyGrindTable scheiterte in NARS. Den alten Block zeilenweise eintragen.
  alt←LegacyGrindTable
  :For g :In ⍳11
      z[g+1;]←alt[g;]
  :EndFor
∇

⍝ Die Eingabe enthält Arbeitswerte, Steintabelle, sichtbaren Speicher und rückwärtige Ablage.
∇ z←i VisibleDropStart daten;werte;steine;vorrat;p1;p3;p7;x
  werte←⊃daten[1]
  steine←⊃daten[2]
  vorrat←daten[3 4]
  p1←vorrat PriorPatch (i 1)
  p3←vorrat PriorPatch (i 3)
  p7←vorrat PriorPatch (i 7)
  x←SavePatch ((steine[i;1]×werte[1])+(steine[i;2]×werte[2])+(steine[i;3]×werte[3])+(steine[i;4]×werte[4])+(steine[i;5]×werte[5])+p1+(3×p3)+(5×p7)+i)
  z←x p1 p3 p7
∇

∇ z←stand ApplyLegacyGrind paket;tabelle;steine;g;zeile;alt
  tabelle←⊃paket[1]
  steine←⊃paket[2]
  g←⊃paket[3]
  zeile←tabelle LegacyGrindRow g
  alt←stand[1]
  z←stand
  z[1]←SavePatch ((alt×alt)+(zeile[1]×alt)+(zeile[2]×stand[2])+(zeile[3]×stand[3])+(zeile[4]×stand[4])+steine[zeile[5]])
∇

∇ z←i OneVisibleDrop daten;stand;tabelle;steine;g;paket
  stand←i VisibleDropStart daten
  tabelle←MonsterGrindTable
  steine←⊃daten[2]
  g←1
  :Repeat
      :If g=12 ⋄ :Leave ⋄ :EndIf
      paket←(⊂tabelle),(⊂steine[i;]),(⊂g)
      stand←stand ApplyLegacyGrind paket
      g←g+1
  :EndRepeat
  z←stand[1]
∇

⍝ Jeder fertige Tropfen steht im lokalen Speicher, bevor die nächste Berechnung beginnt.
∇ z←werte MonsterVisible paket;steine;ablage;sichtbar;daten;i
  steine←⊃paket[1]
  ablage←⊃paket[2]
  sichtbar←46⍴0x
  :For i :In ⍳46
      daten←(⊂werte),(⊂steine),(⊂sichtbar),(⊂ablage)
      sichtbar[i]←i OneVisibleDrop daten
  :EndFor
  z←sichtbar
∇
