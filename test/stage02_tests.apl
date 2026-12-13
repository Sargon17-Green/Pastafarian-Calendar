⍝ Stufe 2: tatsächlicher Vergleich des historischen Produktionswegs mit der unabhängigen APL-Referenz.
⍝ Das neue Gleichheitsregressionsgate muss für drei Vielfache fehlschlagen; die Kontrolle muss bestehen.

∇ Stage02SaveRegression x;erwartet;tatsaechlich
  erwartet←Save x
  tatsaechlich←MonsterSave x
  :If ~erwartet≡tatsaechlich
      ⎕ERROR 'DISCOVERY01_SAVE_DIVERGENZ'
  :EndIf
∇

∇ RunStage02Tests;gross;eingaben;soll;alt;x;i;erwartet;tatsaechlich;ec
  RunStage01Tests
  gross←170141183460469231731687303715884105727x
  eingaben←gross (2×gross) (3×gross) (gross+1)
  soll←gross gross gross 1x
  alt←0x 0x 0x 1x
  :For i :In ⍳4
      x←eingaben[i]
      erwartet←Save x
      tatsaechlich←MonsterSave x
      AssertEqual (⊂soll[i]) (⊂erwartet) (⊂'Der Referenzwert stimmt mit dem vorgeschriebenen SAVE-Fall überein')
      AssertEqual (⊂alt[i]) (⊂tatsaechlich) (⊂'Der tatsächliche Altwert stimmt mit dem gewöhnlichen Rest überein')
      :If i<4
          AssertTrue (⊂~erwartet≡tatsaechlich) (⊂'Ein exaktes Vielfaches unterscheidet sich tatsächlich von SAVE')
          ec←⎕EC 'Stage02SaveRegression x'
          AssertEqual (⊂0) (⊂ec[1]) (⊂'Das neue Gleichheitsregressionsgate scheitert am tatsächlichen Vielfachen')
      :Else
          Stage02SaveRegression x
      :EndIf
      ⎕←'DISCOVERY01_FALL ',⍕i
      ⎕←'Eingabe:' ⋄ ⎕←x
      ⎕←'Referenz:' ⋄ ⎕←erwartet
      ⎕←'Altwert:' ⋄ ⎕←tatsaechlich
  :EndFor
  ⎕←'DISCOVERY01: DREI ERWARTETE ABWEICHUNGEN, EINE GRUENE KONTROLLE'
∇
