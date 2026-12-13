⍝ PATCH10. Die 31 Spalten entsprechen der Probe aus Stufe 20.
⍝ Einzelversuch und fortgesetzte Folge benutzen jetzt beide den geflickten Weg.
∇ z←Stage21StirProbe;grund;werte;steine;ablage;tropfen;ref;folge;start;vor;lauf;i;wert;ordnung;daten;kette;kopie;alt;mengen;einzeln;weiter;soll;j;gesamt;ziel
  grund←¯15055671x
  werte←grund PatchedCounts grund
  steine←GetStoneTableThroughLegacyBuilder
  ablage←werte BuildHiddenWithBackwardStorage steine
  tropfen←werte MonsterVisible ((⊂steine),(⊂ablage))
  start←InitialBowlsThroughOldFactory werte
  ref←grund WorkCounts grund
  folge←ref BuildVisible (BuildHidden ref)
  AssertEqual (⊂folge) (⊂tropfen) (⊂'Die sichtbaren Tropfen entsprechen der unabhängigen Folge')
  AssertEqual (⊂STONES) (⊂steine) (⊂'Die Steine entsprechen der Referenz')
  AssertEqual (⊂InitialBowls ref) (⊂start) (⊂'Die Anfangsfüllung stimmt')
  vor←start[⍳6]
  lauf←start[⍳6]
  z←46 31⍴0x
  :For i :In ⍳46
      wert←tropfen[i]
      ordnung←MonsterOrderFromValue wert
      AssertEqual (⊂BowlOrderFromDrop folge[i]) (⊂ordnung) (⊂'Die Kennungen stehen in der richtigen Reihenfolge')
      AssertEqual (⊂vor) (⊂lauf) (⊂'Die fortgesetzte Folge beginnt die Runde im korrekten Zustand')
      daten←(⊂wert),(⊂steine),(⊂vor),(⊂ordnung)
      kette←(⊂wert),(⊂steine),(⊂lauf),(⊂ordnung)
      kopie←(⊂wert),(⊂steine[⍳46;]),(⊂vor[⍳6]),(⊂ordnung[⍳6])
      alt←lauf[⍳6]
      mengen←i MonsterPours daten
      AssertEqual (⊂i Stage18ReferencePours daten) (⊂mengen) (⊂'Die Mengen sind vor dem Rühren richtig bestimmt')
      einzeln←i StirOneDropViaShadow (daten,⊂mengen)
      weiter←i MonsterStir kette
      soll←i Stage20ReferenceStir daten
      AssertEqual (⊂soll) (⊂einzeln) (⊂'Alle sechs einzeln übernommenen Inhalte entsprechen der Referenz')
      AssertEqual (⊂soll) (⊂weiter) (⊂'Alle sechs fortgesetzten Inhalte entsprechen der Referenz')
      i Stage20StirRegression kette
      :If ~(mengen≡i Stage18ReferencePours daten)
          ⎕ERROR 'Die Rührrunde hat die übergebenen Mengen verändert.'
      :EndIf
      :If ~(((,4)≡⍴daten)∧((,4)≡⍴kette))
          ⎕ERROR 'Die beiden Eingaben müssen Vektoren mit je vier Feldern bleiben.'
      :EndIf
      :For j :In ⍳4
          :If ~(kopie[j]≡daten[j])
              ⎕ERROR 'Der Einzelversuch hat ein Eingabefeld verändert.'
          :EndIf
          :If j=3
              :If ~(alt≡⊃kette[j])
                  ⎕ERROR 'Der fortgesetzte Aufruf hat die übergebenen Schüsseln verändert.'
              :EndIf
          :Else
              :If ~(kopie[j]≡kette[j])
                  ⎕ERROR 'Der fortgesetzte Aufruf hat ein weiteres Eingabefeld verändert.'
              :EndIf
          :EndIf
      :EndFor
      z[i;]←wert,ordnung,vor,einzeln,weiter,soll
      vor←soll
      lauf←weiter
  :EndFor
  gesamt←start MonsterApplyVisible ((⊂tropfen),(⊂steine))
  ziel←(InitialBowls ref) ApplyVisible folge
  AssertEqual (⊂lauf) (⊂⊃gesamt[1]) (⊂'Der vollständige Produktionsweg erreicht das Ergebnis der fortgesetzten Folge')
  AssertEqual (⊂vor) (⊂⊃ziel[1]) (⊂'Die unabhängigen Referenzschritte erreichen das Ergebnis von ApplyVisible')
  AssertEqual (⊂ordnung) (⊂⊃gesamt[2]) (⊂'Der Produktionsweg liefert die Reihenfolge des letzten Tropfens')
  AssertEqual (⊂ordnung) (⊂⊃ziel[2]) (⊂'Die Referenz bestätigt diese Reihenfolge')
  AssertEqual (⊂InitialBowls ref) (⊂start) (⊂'Die Anfangsfüllung blieb unverändert')
  AssertEqual (⊂folge) (⊂tropfen) (⊂'Die Tropfenfolge blieb unverändert')
  AssertEqual (⊂STONES) (⊂steine) (⊂'Die Steine blieben unverändert')
∇

∇ RunStage21Tests;befund
  RunStage20Tests
  befund←Stage21StirProbe
  AssertEqual (⊂46 31) (⊂⍴befund) (⊂'Alle 46 Runden enthalten die sechs Kennungen und vier vollständige Zustände')
  ⎕←'PATCH10: 276 EINZELWERTE UND 276 FORTGESETZTE WERTE BESTANDEN'
∇
