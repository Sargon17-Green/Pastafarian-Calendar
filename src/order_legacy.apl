⍝ Stufe 16: Der alte Entpacker zählt die 720 Anordnungen ab null.
⍝ Bei sechs freien Plätzen gibt es pro erster Kennung 5! Folgen, danach 4!, 3!, 2!, 1! und 0!.
⍝ Der ganzzahlige Quotient wählt den Block. Der Rest bestimmt die Position innerhalb dieses Blocks.
⍝ Nach dem Streichen der gewählten Kennung bleibt die Reihenfolge der übrigen Kennungen erhalten.

∇ z←OldPermutationUnrank0 rang;rest;frei;breiten;i;breite;q
  :If ~MonsterIsExactInteger rang
      ⎕ERROR 'Der alte Permutationsrang muss eine exakte Ganzzahl sein.'
  :EndIf
  :If (rang<0)∨rang>719
      ⎕ERROR 'Der alte Permutationsrang liegt außerhalb von null bis 719.'
  :EndIf
  rest←rang×1x
  frei←1 2 3 4 5 6
  breiten←120x 24x 6x 2x 1x 1x
  z←⍳6
  :For i :In ⍳6
      breite←breiten[i]
      q←⌊rest÷breite
      rest←breite|rest
      z[i]←frei[q+1]
      frei←((⍳(7-i))≠(q+1))/frei
  :EndFor
∇

⍝ Der Aufrufer reicht die einbasierte Ordnungsnummer direkt an den alten Entpacker weiter.
∇ z←OldOrderFromValue wert;einsbasiert
  :If ~MonsterIsExactInteger wert
      ⎕ERROR 'Der Tropfenwert muss eine exakte Ganzzahl sein.'
  :EndIf
  einsbasiert←1x+(720x|(wert-1x))
  z←OldPermutationUnrank0 einsbasiert
∇

⍝ PATCH08 erhält den alten Aufruf als Fehlerbeleg und den Entpacker mit seinen Rängen 0 bis 719.
⍝ Der alte Aufrufer übergibt die Nummer 1 bis 720 ohne Umrechnung. Der Flicken zieht erst
⍝ nach der vollständigen Nummernberechnung eins ab. So hat Folge n genau den alten Rang n−1.
∇ z←OrderPatchFromValue wert;einsbasiert;altrang
  :If ~MonsterIsExactInteger wert
      ⎕ERROR 'Der Tropfenwert muss eine exakte Ganzzahl sein.'
  :EndIf
  einsbasiert←1x+(720x|(wert-1x))
  altrang←einsbasiert-1x
  z←OldPermutationUnrank0 altrang
∇

∇ z←MonsterOrderFromValue wert
  z←OrderPatchFromValue wert
∇
