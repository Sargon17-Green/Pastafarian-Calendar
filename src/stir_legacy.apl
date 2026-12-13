⍝ Stufe 20. Der alte Rührer schreibt jeden neuen Inhalt sofort in seinen lokalen Schüsselvektor.
⍝ Die nächsten Zugriffe auf die Nachbarn lesen denselben Vektor in seinem jeweiligen Zustand.
∇ z←i LegacyStirInPlace daten;wert;steine;schalen;ordnung;mengen;arten;pos;id;links;rechts;s
  wert←⊃daten[1]
  steine←⊃daten[2]
  schalen←⊃daten[3]
  ordnung←⊃daten[4]
  mengen←⊃daten[5]
  arten←1 2 3 4 5 1
  :For pos :In ⍳6
      id←ordnung[pos]
      links←ordnung[1+6|(pos-2)]
      rechts←ordnung[1+6|pos]
      s←schalen[id]+(2×schalen[links])+(3×schalen[rechts])+mengen[pos]+wert+steine[i;arten[pos]]
      schalen[id]←SavePatch ((s×s)+(5×schalen[links]×schalen[rechts])+(i×pos))
  :EndFor
  z←schalen
∇

⍝ Das Paket enthält Tropfenwert, Steine, Schüsseln und Reihenfolge. Alle Mengen stehen vor dem Rühren fest.
∇ z←i OldStir daten;mengen
  mengen←i MonsterPours daten
  z←i LegacyStirInPlace (daten,⊂mengen)
∇

⍝ Jeder Tropfen übernimmt das gesamte Ergebnis der vorherigen Runde.
∇ z←schalen OldApplyVisible paket;tropfen;steine;i;wert;ordnung;daten
  tropfen←⊃paket[1]
  steine←⊃paket[2]
  :For i :In ⍳46
      wert←tropfen[i]
      ordnung←MonsterOrderFromValue wert
      daten←(⊂wert),(⊂steine),(⊂schalen),(⊂ordnung)
      schalen←i OldStir daten
  :EndFor
  z←(⊂schalen),(⊂ordnung)
∇

⍝ PATCH10. Der alte Rührer verändert Nachbarn, die später in derselben Runde noch gelesen werden.
⍝ OldStir und OldApplyVisible bleiben für die historische Probe erhalten.
⍝ Alle Schüsselinhalte für die Rechnung stammen aus derselben Sicherung. Jede Kennung wird
⍝ genau einmal berechnet. Erst nach der sechsten Berechnung beginnt die Übernahme.
∇ z←i StirOneDropViaShadow daten;wert;steine;schalen;ordnung;mengen;vaultOld;pending;arten;pos;id;links;rechts;s
  wert←⊃daten[1]
  steine←⊃daten[2]
  schalen←⊃daten[3]
  ordnung←⊃daten[4]
  mengen←⊃daten[5]
  vaultOld←schalen[⍳6]
  pending←schalen[⍳6]
  arten←1 2 3 4 5 1
  :For pos :In ⍳6
      id←ordnung[pos]
      links←ordnung[1+6|(pos-2)]
      rechts←ordnung[1+6|pos]
      s←vaultOld[id]+(2×vaultOld[links])+(3×vaultOld[rechts])+mengen[pos]+wert+steine[i;arten[pos]]
      pending[id]←SavePatch ((s×s)+(5×vaultOld[links]×vaultOld[rechts])+(i×pos))
  :EndFor
  :For id :In ⍳6
      schalen[id]←pending[id]
  :EndFor
  z←schalen
∇

⍝ Das Paket enthält Tropfenwert, Steine, Schüsseln und Reihenfolge. Alle Mengen stehen vor dem Rühren fest.
∇ z←i MonsterStir daten;mengen
  mengen←i MonsterPours daten
  z←i StirOneDropViaShadow (daten,⊂mengen)
∇

⍝ Jeder Tropfen übernimmt das gesamte Ergebnis der vorherigen Runde.
∇ z←schalen MonsterApplyVisible paket;tropfen;steine;i;wert;ordnung;daten
  tropfen←⊃paket[1]
  steine←⊃paket[2]
  :For i :In ⍳46
      wert←tropfen[i]
      ordnung←MonsterOrderFromValue wert
      daten←(⊂wert),(⊂steine),(⊂schalen),(⊂ordnung)
      schalen←i MonsterStir daten
  :EndFor
  z←(⊂schalen),(⊂ordnung)
∇
