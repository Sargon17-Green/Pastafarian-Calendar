⍝ PATCH05: sieben verschiedene Testwerte und vier zusätzliche Tagespaare.

∇ RunStage11Tests;speicher;sicherung;soll;k;grund;weit;links;rechts;start;ziel;steine;i;c;t;werte;faelle
  RunStage10Tests
  speicher←73x 61x 53x 43x 31x 23x 11x
  sicherung←speicher[⍳7]
  soll←11x 23x 31x 43x 53x 61x 73x
  :For k :In ⍳7
      AssertEqual (⊂soll[k]) (⊂speicher MonsterHidden k) (⊂'Jede Nähe liefert genau den zugeordneten Testwert')
      AssertEqual (⊂sicherung) (⊂speicher) (⊂'Der Testvektor bleibt nach jedem Zugriff unverändert')
  :EndFor
  grund←¯15055671x
  weit←1000000000000000000000000000000x
  links←grund-weit
  rechts←grund+weit
  start←0x links rechts links
  ziel←0x rechts links links
  steine←GetStoneTableThroughLegacyBuilder
  faelle←0
  :For i :In ⍳4
      c←start[i]
      t←ziel[i]
      werte←c PatchedCounts t
      speicher←werte BuildHiddenWithBackwardStorage steine
      sicherung←speicher[⍳7]
      soll←BuildHidden (c WorkCounts t)
      AssertEqual (⊂(soll[7 6 5 4 3 2 1])) (⊂speicher) (⊂'Die rückwärtige Ablage bleibt erhalten')
      :For k :In ⍳7
          AssertEqual (⊂soll[k]) (⊂speicher MonsterHidden k) (⊂'Jeder gelesene Tropfen stimmt mit der Referenz überein')
          AssertEqual (⊂sicherung) (⊂speicher) (⊂'Der Speicher bleibt nach jedem Zugriff unverändert')
          faelle←faelle+1
      :EndFor
  :EndFor
  AssertEqual (⊂28) (⊂faelle) (⊂'Alle 28 zusätzlichen Zugriffe wurden geprüft')
  ⎕←'PATCH05: SIEBEN TESTWERTE UND 28 WEITERE ZUGRIFFE BESTANDEN'
∇
