⍝ Stufe 2: historischer Produktionspfad für das Speichern. Der gewöhnliche Rest bleibt absichtlich unverändert.
⍝ Der Aufruf setzt den initialisierten Monster-Arbeitsbereich voraus. Keine Referenzfunktion ist beteiligt.

∇ z←OldRemainder x;wert;gross
  :If ~MonsterIsExactInteger x
      ⎕ERROR 'Der alte Rest erwartet eine skalare exakte Ganzzahl.'
  :EndIf
  wert←x×1x
  gross←170141183460469231731687303715884105727x
  z←gross|wert
∇

∇ z←MonsterSave x
  z←OldRemainder x
∇
