⍝ Stufe 6: Der Altweg vergleicht die beiden Tageszahlen des bereits geflickten Zählers.

∇ z←c OldDistance t
  z←|(DayTagWithFoundationScar c)-(DayTagWithFoundationScar t)
∇

∇ z←c MonsterDistance t
  z←c OldDistance t
∇
