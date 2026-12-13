⍝ Stufe 8: STONES stammt aus BuildStones der unabhängigen Referenz.

∇ i Stage08StoneRegression zeile
  :If ~STONES[i;]≡zeile
      ⎕ERROR 'DISCOVERY04_STEINZEILE_DIVERGENZ'
  :EndIf
∇

∇ RunStage08Tests;tabelle;anfang;alt;soll;i;zeile;altzeile;kontrollen
  RunStage07Tests
  tabelle←GetStoneTableThroughLegacyBuilder
  anfang←17x 29x 43x 71x 101x
  alt←378x 1434x 3780x 9932x 25047x
  soll←378x 1073x 2375x 6195x 10493x
  AssertEqual (⊂46 5) (⊂⍴tabelle) (⊂'Die Produktion enthält 46 Zeilen zu fünf Steinen')
  AssertEqual (⊂46 5) (⊂⍴STONES) (⊂'Die Referenz enthält 46 Zeilen zu fünf Steinen')
  AssertEqual (⊂anfang) (⊂tabelle[1;]) (⊂'Der Altweg beginnt mit den fünf Ausgangswerten')
  AssertEqual (⊂anfang) (⊂STONES[1;]) (⊂'Die Referenz beginnt mit denselben fünf Werten')
  altzeile←2 MutateStonesWrong anfang
  AssertEqual (⊂alt) (⊂altzeile) (⊂'Die zweite Zeile des Altwegs verwendet bereits ersetzte Werte')
  AssertEqual (⊂soll) (⊂STONES[2;]) (⊂'Die zweite Referenzzeile verwendet ausschließlich die Ausgangswerte')
  AssertEqual (⊂1 0 0 0 0) (⊂(altzeile=STONES[2;])) (⊂'In Zeile zwei stimmt nur der erste Stein überein')
  AssertEqual (⊂soll) (⊂tabelle[2;]) (⊂'Der Flicken liefert alle fünf festen Werte der zweiten Zeile')
  kontrollen←0
  :For i :In ⍳46
      zeile←tabelle[i;]
      i Stage08StoneRegression zeile
      kontrollen←kontrollen+1
  :EndFor
  AssertEqual (⊂46) (⊂kontrollen) (⊂'Alle 46 aktiven Steinzeilen stimmen mit der Referenz überein')
  ⎕←'DISCOVERY04: ALTWEG BESTAETIGT, 46 ZEILEN BESTANDEN'
∇
