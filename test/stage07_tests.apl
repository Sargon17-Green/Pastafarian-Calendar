⍝ PATCH03: Alle geordneten Paare aus fünf nahen und zwei weit entfernten Tagen.

∇ RunStage07Tests;grund;weit;tage;c;t;soll;ist;faelle
  RunStage06Tests
  grund←¯15055671x
  weit←1000000000000000000000000000000x
  tage←(grund-weit) (grund-2) (grund-1) grund (grund+1) (grund+2) (grund+weit)
  ist←grund PatchedCounts grund
  AssertEqual (⊂1x 1x 1x 2x 2x) (⊂ist) (⊂'Am Gründungstag gelten die fünf festen Werte')
  faelle←0
  :For c :In tage
      :For t :In tage
          soll←c WorkCounts t
          ist←c PatchedCounts t
          AssertEqual (⊂soll) (⊂ist) (⊂'Beide Tageszahlen, Abstand, Verbindung und Richtung stimmen überein')
          AssertEqual (⊂soll[3]) (⊂c MonsterDistance t) (⊂'Der Produktionsweg liefert das dritte Feld')
          :If c=t
              AssertEqual (⊂1) (⊂ist[3]) (⊂'Ein einzelner Tag zählt genau einmal')
              AssertEqual (⊂2) (⊂ist[5]) (⊂'Gleiche Tage haben Richtung zwei')
          :EndIf
          faelle←faelle+1
      :EndFor
  :EndFor
  AssertEqual (⊂49) (⊂faelle) (⊂'Alle 49 Tagespaare wurden geprüft')
  ⎕←'PATCH03: 49 TAGESPAARE BESTANDEN'
∇
