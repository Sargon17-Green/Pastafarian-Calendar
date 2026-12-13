⍝ Acht unterscheidbare Grenzwerte und zwei echte Tagespaare in entgegengesetzten Richtungen.

∇ RunStage13Tests;sichtbar;ablage;daten;sicherung;soll;i;j;paar;grund;start;ziel;steine;fall;c;t;werte;verborgen;achse;schritte;faelle
  RunStage12Tests
  sichtbar←100+⍳46
  ablage←73 61 53 43 31 23 11
  daten←(⊂sichtbar),(⊂ablage)
  sicherung←(⊂sichtbar[⍳46]),(⊂ablage[⍳7])
  soll←73 61 53 43 31 23 11 101
  :For i :In ⍳8
      paar←i 7
      AssertEqual (⊂soll[i]) (⊂daten MonsterPrior paar) (⊂'Die sieben verborgenen Plätze und Platz eins sind richtig zugeordnet')
      AssertEqual (⊂sicherung) (⊂daten) (⊂'Beide Eingabevektoren bleiben am Übergang unverändert')
  :EndFor
  grund←¯15055671x
  start←¯1 1
  ziel←1 ¯1
  steine←GetStoneTableThroughLegacyBuilder
  schritte←1 3 7
  faelle←0
  :For fall :In ⍳2
      c←grund+start[fall]
      t←grund+ziel[fall]
      werte←c WorkCounts t
      verborgen←BuildHidden werte
      sichtbar←werte BuildVisible verborgen
      achse←sichtbar Stage12Timeline verborgen
      ablage←(c PatchedCounts t) BuildHiddenWithBackwardStorage steine
      daten←(⊂sichtbar),(⊂ablage)
      sicherung←(⊂sichtbar[⍳46]),(⊂ablage[⍳7])
      :For i :In ⍳46
          :For j :In schritte
              paar←i j
              AssertEqual (⊂achse[7+i-j]) (⊂daten MonsterPrior paar) (⊂'Der Rückgriff trifft den Wert der Referenzachse')
              AssertEqual (⊂sicherung) (⊂daten) (⊂'Die beiden Eingabevektoren bleiben unverändert')
              faelle←faelle+1
          :EndFor
      :EndFor
  :EndFor
  AssertEqual (⊂276) (⊂faelle) (⊂'Beide Richtungen umfassen jeweils 138 geprüfte Zugriffe')
  ⎕←'PATCH06: ACHT GRENZEN UND 276 WEITERE ZUGRIFFE BESTANDEN'
∇
