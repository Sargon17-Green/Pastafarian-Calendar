⍝ Stufe 6: Die dritte Komponente der unabhängigen Referenz ist der einschließlich beider Tage gezählte Abstand.

∇ z←c Stage06ReferenceDistance t;werte
  werte←c WorkCounts t
  z←werte[3]
∇

∇ c Stage06DistanceRegression t;erwartet;tatsaechlich
  erwartet←c Stage06ReferenceDistance t
  tatsaechlich←c MonsterDistance t
  :If ~erwartet≡tatsaechlich
      ⎕ERROR 'DISCOVERY03_ABSTAND_DIVERGENZ'
  :EndIf
∇

∇ RunStage06Tests;grund;start;ziel;soll;alt;gleich;i;c;t;werte;erwartet;tatsaechlich;ec
  RunStage05Tests
  grund←¯15055671x
  start←0 0 1 ¯1 ¯2 ¯1 1 0
  ziel←0 1 0 0 ¯1 1 ¯1 2
  soll←1x 2x 2x 2x 2x 3x 3x 3x
  alt←0x 2x 2x 1x 2x 1x 1x 4x
  gleich←0 1 1 0 1 0 0 0
  :For i :In ⍳8
      c←grund+start[i]
      t←grund+ziel[i]
      erwartet←c Stage06ReferenceDistance t
      tatsaechlich←c MonsterDistance t
      AssertEqual (⊂soll[i]) (⊂erwartet) (⊂'Die Referenz umfasst beide Randtage')
      AssertEqual (⊂alt[i]) (⊂tatsaechlich) (⊂'Der Altweg liefert den Betrag der Differenz der Tageszahlen')
      :If i=1
          werte←c WorkCounts t
          AssertEqual (⊂1) (⊂werte[3]) (⊂'Bei gleichem Tag zählt die Referenz genau einen Tag')
          AssertEqual (⊂2) (⊂werte[5]) (⊂'Bei gleichem Tag gilt Richtung zwei')
      :EndIf
      :If gleich[i]
          AssertEqual (⊂erwartet) (⊂tatsaechlich) (⊂'Im Kontrollfall stimmt der Altweg mit der Referenz überein')
          c Stage06DistanceRegression t
      :Else
          AssertTrue (⊂~erwartet≡tatsaechlich) (⊂'Der alte Abstand weicht tatsächlich von der Referenz ab')
          ec←⎕EC 'c Stage06DistanceRegression t'
          AssertEqual (⊂0) (⊂ec[1]) (⊂'Der Vergleich scheitert am abweichenden Abstand')
      :EndIf
      ⎕←'DISCOVERY03_FALL ',⍕i
      ⎕←'Tage:' ⋄ ⎕←c t
      ⎕←'Referenz:' ⋄ ⎕←erwartet
      ⎕←'Altwert:' ⋄ ⎕←tatsaechlich
  :EndFor
  ⎕←'DISCOVERY03: DREI GRUENE KONTROLLEN, FUENF ERWARTETE ABWEICHUNGEN'
∇
