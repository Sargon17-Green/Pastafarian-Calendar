⍝ Stufe 6: Der Altweg vergleicht die beiden Tageszahlen des bereits geflickten Zählers.

∇ z←c OldDistance t
  z←|(DayTagWithFoundationScar c)-(DayTagWithFoundationScar t)
∇

⍝ Stufe 7: Der Abstand der Tageszahlen zählt keine Kalendertage. Der Altaufruf bleibt nachprüfbar.
⍝ Nach dem bedingten Ersatz liegt der Zeitabstand vor. Eins zusätzlich zählt beide Randtage mit.
∇ z←c PatchedCounts t;cc;tt;d;chronologisch;verbindung;richtung
  cc←DayTagWithFoundationScar c
  tt←DayTagWithFoundationScar t
  d←c OldDistance t
  chronologisch←|(t×1x)-(c×1x)
  :If d≠chronologisch
      d←chronologisch
  :EndIf
  d←d+1x
  verbindung←cc+tt
  richtung←2
  :If t<c
      richtung←1
  :EndIf
  :If t>c
      richtung←3
  :EndIf
  z←cc tt d verbindung richtung
∇

∇ z←c MonsterDistance t;werte
  werte←c PatchedCounts t
  z←werte[3]
∇
