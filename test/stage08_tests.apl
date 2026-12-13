⍝ Stufe 8: STONES stammt aus BuildStones der unabhängigen Referenz.

∇ i Stage08StoneRegression zeile
  :If ~STONES[i;]≡zeile
      ⎕ERROR 'DISCOVERY04_STEINZEILE_DIVERGENZ'
  :EndIf
∇

∇ RunStage08Tests;tabelle;anfang;alt;soll;i;zeile;ec;kontrollen;fehler
  RunStage07Tests
  tabelle←GetStoneTableThroughLegacyBuilder
  anfang←17x 29x 43x 71x 101x
  alt←378x 1434x 3780x 9932x 25047x
  soll←378x 1073x 2375x 6195x 10493x
  AssertEqual (⊂46 5) (⊂⍴tabelle) (⊂'Die Produktion enthält 46 Zeilen zu fünf Steinen')
  AssertEqual (⊂46 5) (⊂⍴STONES) (⊂'Die Referenz enthält 46 Zeilen zu fünf Steinen')
  AssertEqual (⊂anfang) (⊂tabelle[1;]) (⊂'Der Altweg beginnt mit den fünf Ausgangswerten')
  AssertEqual (⊂anfang) (⊂STONES[1;]) (⊂'Die Referenz beginnt mit denselben fünf Werten')
  AssertEqual (⊂alt) (⊂tabelle[2;]) (⊂'Die zweite Zeile des Altwegs verwendet bereits ersetzte Werte')
  AssertEqual (⊂soll) (⊂STONES[2;]) (⊂'Die zweite Referenzzeile verwendet ausschließlich die Ausgangswerte')
  AssertEqual (⊂1 0 0 0 0) (⊂(tabelle[2;]=STONES[2;])) (⊂'In Zeile zwei stimmt nur der erste Stein überein')
  kontrollen←0
  fehler←0
  :For i :In ⍳46
      zeile←tabelle[i;]
      :If STONES[i;]≡zeile
          i Stage08StoneRegression zeile
          kontrollen←kontrollen+1
      :Else
          AssertTrue (⊂~STONES[i;]≡zeile) (⊂'Die vollständige Steinzeile weicht tatsächlich ab')
          ec←⎕EC 'i Stage08StoneRegression zeile'
          AssertEqual (⊂0) (⊂ec[1]) (⊂'Der Zeilenvergleich scheitert an den abweichenden Steinen')
          fehler←fehler+1
      :EndIf
  :EndFor
  AssertEqual (⊂46) (⊂(kontrollen+fehler)) (⊂'Alle 46 Zeilen wurden verglichen')
  AssertTrue (⊂kontrollen≥1) (⊂'Mindestens die Ausgangszeile stimmt überein')
  AssertTrue (⊂fehler≥1) (⊂'Mindestens die zweite Zeile weicht ab')
  ⎕←'DISCOVERY04: KONTROLLEN UND ABWEICHUNGEN'
  ⎕←kontrollen fehler
∇
