⍝ PATCH01: feste Sollwerte links, auf und rechts von sieben Vielfachen einschließlich 0.

∇ RunStage03Tests;gross;alt;soll;k;mitte;eingaben;i;x;faelle
  RunStage02Tests
  gross←170141183460469231731687303715884105727x
  alt←(gross-1) 0x 1x
  soll←(gross-1) gross 1x
  faelle←0
  :For k :In (⍳7)-4
      mitte←k×gross
      eingaben←(mitte-1) mitte (mitte+1)
      :For i :In ⍳3
          x←eingaben[i]
          AssertEqual (⊂alt[i]) (⊂OldRemainder x) (⊂'Der historische Rest bleibt auch an der Grenze erhalten')
          AssertEqual (⊂soll[i]) (⊂Save x) (⊂'Die Referenz erfüllt den festen Grenzwert')
          AssertEqual (⊂soll[i]) (⊂MonsterSave x) (⊂'Der Produktionsweg ersetzt ausschließlich den Nullrest')
          Stage02SaveRegression x
          faelle←faelle+1
      :EndFor
  :EndFor
  AssertEqual (⊂21) (⊂faelle) (⊂'Alle 21 Grenzfälle wurden geprüft')
  ⎕←'PATCH01: 21 GRENZFAELLE BESTANDEN'
∇
