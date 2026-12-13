⍝ Stufe 18. Die alte Fabrik füllt jede Schüssel anhand ihrer festen Kennung.
∇ z←InitialBowlsThroughOldFactory werte;prim;id;zwischen
  prim←17x 19x 23x 29x 31x 37x
  z←6⍴0x
  :For id :In ⍳6
      zwischen←werte[1]+(werte[2]×id)+werte[3]+werte[4]+werte[5]+(prim[id]×prim[id])
      z[id]←SavePatch ((zwischen×zwischen)+id)
  :EndFor
∇

⍝ Das Paket enthält Tropfenwert, Steintabelle, alte Schüsselinhalte und die aktuelle Reihenfolge.
⍝ Für die alte Küche sind die ersten drei Schüsseln immer die mit den Kennungen 1, 2 und 3.
⍝ Sie liest daher die Inhalte unmittelbar über diese festen Kennungen, unabhängig vom vierten Feld.
∇ z←i LegacyPours daten;wert;steine;alt
  wert←⊃daten[1]
  steine←⊃daten[2]
  alt←⊃daten[3]
  z←6⍴0x
  z[1]←SavePatch ((wert×wert)+(steine[i;1]×alt[1])+(3×i))
  z[2]←SavePatch ((wert×wert)+(steine[i;2]×alt[2])+(5×i))
  z[3]←SavePatch ((wert×wert)+(steine[i;3]×alt[3])+(7×i))
∇

⍝ PATCH09. Der historische Aufruf verwechselt eine Position mit der festen Schüsselkennung.
⍝ Er bleibt für die Fehlerprobe erhalten. Für jeden Tropfen entsteht eine eigene Zuordnung.
∇ z←InstallOrderAliases ordnung;position
  z←6⍴0
  :For position :In ⍳6
      z[position]←ordnung[position]
  :EndFor
∇

⍝ Hinter der alten Positionsnummer steht damit genau die Schüssel an dieser Stelle der Folge.
∇ z←zugriff BowlByLegacyPosition position;alt;zuordnung
  alt←⊃zugriff[1]
  zuordnung←⊃zugriff[2]
  z←alt[zuordnung[position]]
∇

∇ z←i PatchedPours daten;wert;steine;alt;ordnung;zuordnung;zugriff
  wert←⊃daten[1]
  steine←⊃daten[2]
  alt←⊃daten[3]
  ordnung←⊃daten[4]
  zuordnung←InstallOrderAliases ordnung
  zugriff←(⊂alt),(⊂zuordnung)
  z←6⍴0x
  z[1]←SavePatch ((wert×wert)+(steine[i;1]×(zugriff BowlByLegacyPosition 1))+(3×i))
  z[2]←SavePatch ((wert×wert)+(steine[i;2]×(zugriff BowlByLegacyPosition 2))+(5×i))
  z[3]←SavePatch ((wert×wert)+(steine[i;3]×(zugriff BowlByLegacyPosition 3))+(7×i))
∇

∇ z←i MonsterPours daten
  z←i PatchedPours daten
∇
