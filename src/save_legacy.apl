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

⍝ Stufe 3: Der gewöhnliche Rest liefert für Vielfache 0. Der alte Aufruf bleibt zur Nachprüfung erhalten.
⍝ SAVE verlangt den Vertreter in 1 bis M. Genau die Restklasse 0 braucht deshalb den Ersatzwert M.
∇ z←SavePatch x;r
  r←OldRemainder x
  :If r=0
      r←170141183460469231731687303715884105727x
  :EndIf
  z←r
∇

∇ z←MonsterSave x
  z←SavePatch x
∇
