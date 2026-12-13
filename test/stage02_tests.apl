⍝ Stufe 2: tatsächlicher Vergleich des historischen Produktionswegs mit der unabhängigen APL-Referenz.
⍝ Seit PATCH01 muss die ursprüngliche Gleichheitsprüfung für alle vier Eingaben bestehen.

∇ Stage02SaveRegression x;erwartet;tatsaechlich
  erwartet←Save x
  tatsaechlich←MonsterSave x
  :If ~erwartet≡tatsaechlich
      ⎕ERROR 'DISCOVERY01_SAVE_DIVERGENZ'
  :EndIf
∇

∇ RunStage02Tests;gross;eingaben;soll;alt;x;i;erwartet;tatsaechlich
  RunStage01Tests
  gross←170141183460469231731687303715884105727x
  eingaben←gross (2×gross) (3×gross) (gross+1)
  soll←gross gross gross 1x
  alt←0x 0x 0x 1x
  :For i :In ⍳4
      x←eingaben[i]
      erwartet←Save x
      tatsaechlich←OldRemainder x
      AssertEqual (⊂soll[i]) (⊂erwartet) (⊂'Der Referenzwert stimmt mit dem vorgeschriebenen SAVE-Fall überein')
      AssertEqual (⊂alt[i]) (⊂tatsaechlich) (⊂'Der tatsächliche Altwert stimmt mit dem gewöhnlichen Rest überein')
      :If i<4
          AssertTrue (⊂~erwartet≡tatsaechlich) (⊂'Ein exaktes Vielfaches unterscheidet sich tatsächlich von SAVE')
      :Else
          AssertEqual (⊂erwartet) (⊂tatsaechlich) (⊂'Die Kontrolle bleibt bereits im Altweg grün')
      :EndIf
      Stage02SaveRegression x
      ⎕←'DISCOVERY01_FALL ',⍕i
      ⎕←'Eingabe:' ⋄ ⎕←x
      ⎕←'Referenz:' ⋄ ⎕←erwartet
      ⎕←'Altwert:' ⋄ ⎕←tatsaechlich
  :EndFor
  ⎕←'DISCOVERY01: ALTWEG BESTAETIGT, VIER SAVE-VERGLEICHE BESTANDEN'
∇
