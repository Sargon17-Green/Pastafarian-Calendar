⍝ Stufe 12: Der Altweg kennt nur den Vektor der sichtbaren Tropfen.
⍝ Das Paar enthält die aktuelle Position und die Anzahl der Schritte zurück.

∇ z←speicher LegacyPrior paar
  z←speicher[paar[1]-paar[2]]
∇

⍝ Stufe 13: Der Altweg kennt nur positive Plätze und bleibt für sie erhalten.
⍝ Links stehen der sichtbare Vektor und die rückwärtige Ablage. Rechts stehen Position und Schrittzahl.
⍝ Platz 0 gehört zur Nähe 1, Platz −6 zur Nähe 7. Die Differenz zur 1 liefert genau diese Nähe.
∇ z←daten PriorPatch paar;platz;sichtbar;ablage;k
  platz←paar[1]-paar[2]
  :If platz≥1
      sichtbar←⊃daten[1]
      z←sichtbar LegacyPrior paar
  :Else
      k←1-platz
      ablage←⊃daten[2]
      z←ablage HiddenByNearness k
  :EndIf
∇

∇ z←daten MonsterPrior paar
  z←daten PriorPatch paar
∇
