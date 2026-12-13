⍝ Stufe 12: Der Altweg kennt nur den Vektor der sichtbaren Tropfen.
⍝ Das Paar enthält die aktuelle Position und die Anzahl der Schritte zurück.

∇ z←speicher LegacyPrior paar
  z←speicher[paar[1]-paar[2]]
∇

∇ z←speicher MonsterPrior paar
  z←speicher LegacyPrior paar
∇
