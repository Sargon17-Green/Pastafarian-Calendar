⍝ Stufe 10: Die Vergleichswerte entstehen auf getrennten Wegen. Der Test prüft auch die physische Ablage.

∇ erwartet Stage10HiddenRegression tatsaechlich
  :If ~erwartet≡tatsaechlich
      ⎕ERROR 'DISCOVERY05_VERBORGENE_POSITION_DIVERGENZ'
  :EndIf
∇

∇ RunStage10Tests;grund;start;ziel;steine;i;c;t;werte;soll;speicher;k;erwartet;tatsaechlich;kontrollen;fehler
  RunStage09Tests
  grund←¯15055671x
  start←0 ¯1 1
  ziel←0 1 ¯1
  steine←GetStoneTableThroughLegacyBuilder
  AssertEqual (⊂STONES) (⊂steine) (⊂'Die Steine für den Produktionsweg stimmen mit der Referenz überein')
  :For i :In ⍳3
      c←grund+start[i]
      t←grund+ziel[i]
      werte←c PatchedCounts t
      AssertEqual (⊂(c WorkCounts t)) (⊂werte) (⊂'Alle fünf Arbeitswerte stimmen vor der Berechnung überein')
      soll←BuildHidden (c WorkCounts t)
      speicher←werte BuildHiddenWithBackwardStorage steine
      AssertEqual (⊂(soll[7 6 5 4 3 2 1])) (⊂speicher) (⊂'Die sieben Werte stehen physisch von der fernsten bis zur nächsten Position')
      kontrollen←0
      fehler←0
      :For k :In ⍳7
          erwartet←soll[k]
          tatsaechlich←speicher OldHiddenDirect k
          AssertEqual (⊂speicher[k]) (⊂tatsaechlich) (⊂'Der alte Leser greift direkt auf den physischen Platz zu')
          :If k=4
              erwartet Stage10HiddenRegression tatsaechlich
              kontrollen←kontrollen+1
          :Else
              AssertTrue (⊂~erwartet≡tatsaechlich) (⊂'Der direkte Zugriff liefert außerhalb der Mitte einen anderen Wert')
              fehler←fehler+1
          :EndIf
          tatsaechlich←speicher MonsterHidden k
          erwartet Stage10HiddenRegression tatsaechlich
      :EndFor
      AssertEqual (⊂1) (⊂kontrollen) (⊂'Nur die vierte Position stimmt überein')
      AssertEqual (⊂6) (⊂fehler) (⊂'Die übrigen sechs Positionen weichen ab')
  :EndFor
  ⎕←'DISCOVERY05: ALTWEG BESTAETIGT, 21 AKTIVE VERGLEICHE BESTANDEN'
∇
