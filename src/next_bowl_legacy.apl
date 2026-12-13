⍝ Stufe 24. Der historische Nachfolger zählt nach festen Kennungen und beginnt nach sechs wieder bei eins.
∇ z←OldNextBowlFixedName id
  :If id=6
      z←1
  :Else
      z←id+1
  :EndIf
∇

⍝ Die Abfrage erhält das Ergebnis mit Schüsseln und gesicherter Reihenfolge.
⍝ Der alte Aufruf verwendet davon nur die separat übergebene Kennung.
∇ z←sosse MonsterNextBowl id
  z←OldNextBowlFixedName id
∇
