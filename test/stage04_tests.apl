⍝ Seit PATCH02 bleibt der Altweg separat prüfbar. Der aktive Weg muss alle fünf Vergleiche bestehen.

∇ Stage04DayRegression tag;erwartet;tatsaechlich
  erwartet←DayCount tag
  tatsaechlich←MonsterDayTag tag
  :If ~erwartet≡tatsaechlich
      ⎕ERROR 'DISCOVERY02_TAGESZAHL_DIVERGENZ'
  :EndIf
∇

∇ RunStage04Tests;grund;eingaben;soll;alt;i;tag;erwartet;tatsaechlich
  RunStage03Tests
  grund←¯15055671x
  eingaben←(grund-2) (grund-1) grund (grund+1) (grund+2)
  soll←4x 2x 1x 3x 5x
  alt←4x 2x 0x 2x 4x
  :For i :In ⍳5
      tag←eingaben[i]
      erwartet←DayCount tag
      tatsaechlich←OldDayTag tag
      AssertEqual (⊂soll[i]) (⊂erwartet) (⊂'Die Referenz liefert die vorgeschriebene Tageszahl')
      AssertEqual (⊂alt[i]) (⊂tatsaechlich) (⊂'Der Altweg liefert den doppelten Abstand zum Gründungstag')
      :If i<3
          AssertEqual (⊂erwartet) (⊂tatsaechlich) (⊂'Vor dem Gründungstag stimmt bereits die alte Tageszahl')
      :Else
          AssertTrue (⊂~erwartet≡tatsaechlich) (⊂'Ab dem Gründungstag weicht die alte Tageszahl tatsächlich ab')
      :EndIf
      Stage04DayRegression tag
      ⎕←'DISCOVERY02_FALL ',⍕i
      ⎕←'Tag:' ⋄ ⎕←tag
      ⎕←'Referenz:' ⋄ ⎕←erwartet
      ⎕←'Altwert:' ⋄ ⎕←tatsaechlich
  :EndFor
  ⎕←'DISCOVERY02: ALTWEG BESTAETIGT, FUENF TAGESVERGLEICHE BESTANDEN'
∇
