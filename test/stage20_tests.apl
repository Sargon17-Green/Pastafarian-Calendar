⍝ Eine einzelne Runde aus ApplyVisible mit unabhängig bestimmten Mengen, Steinen und Nachbarn.
∇ z←i Stage20ReferenceStir daten;wert;alt;ordnung;mengen;pos;id;links;rechts;art;s
  wert←⊃daten[1]
  alt←⊃daten[3]
  ordnung←BowlOrderFromDrop wert
  mengen←i Stage18ReferencePours daten
  z←6⍴0x
  :For pos :In ⍳6
      id←ordnung[pos]
      links←ordnung[6 Wrap1 (pos-1)]
      rechts←ordnung[6 Wrap1 (pos+1)]
      art←BOWL_STIR_STONE_BY_POSITION[pos]
      s←alt[id]+(2×alt[links])+(3×alt[rechts])+mengen[pos]+wert+STONES[i;art]
      z[id]←Save ((s×s)+(5×alt[links]×alt[rechts])+(i×pos))
  :EndFor
∇

⍝ Unabhängige Vorhersage für das historische Schreiben in denselben Vektor.
⍝ Ab Position zwei ist der linke Inhalt neu. Nur an Position sechs ist auch der rechte bereits neu.
∇ z←i Stage20SequentialStir daten;wert;alt;ordnung;mengen;pos;id;links;rechts;art;s
  wert←⊃daten[1]
  alt←⊃daten[3]
  ordnung←BowlOrderFromDrop wert
  mengen←i Stage18ReferencePours daten
  z←6⍴0x
  :For pos :In ⍳6
      id←ordnung[pos]
      :If pos=1
          links←alt[ordnung[6]]
      :Else
          links←z[ordnung[pos-1]]
      :EndIf
      :If pos=6
          rechts←z[ordnung[1]]
      :Else
          rechts←alt[ordnung[pos+1]]
      :EndIf
      art←BOWL_STIR_STONE_BY_POSITION[pos]
      s←alt[id]+(2×links)+(3×rechts)+mengen[pos]+wert+STONES[i;art]
      z[id]←Save ((s×s)+(5×links×rechts)+(i×pos))
  :EndFor
∇

∇ i Stage20StirRegression daten;ist;soll
  ist←i MonsterStir daten
  soll←i Stage20ReferenceStir daten
  :If ~ist≡soll
      ⎕ERROR 'DISCOVERY10_RUEHREN_DIVERGENZ'
  :EndIf
∇

⍝ Die getrennte historische Prüfung führt weiterhin den alten Rührer aus.
∇ i Stage20LegacyStirRegression daten;ist;soll
  ist←i OldStir daten
  soll←i Stage20ReferenceStir daten
  :If ~ist≡soll
      ⎕ERROR 'DISCOVERY10_RUEHREN_DIVERGENZ'
  :EndIf
∇

⍝ Spalten je Tropfen. Wert, Ordnung, korrekter Vorzustand, Einzelversuch, fortgesetzte Folge, Referenz.
⍝ Jeder Schüsselvektor steht in Kennungsfolge. Die Prüfung der Abweichungen folgt der Rührposition.
∇ z←Stage20StirProbe;grund;werte;steine;ablage;tropfen;ref;folge;start;vor;lauf;i;wert;ordnung;daten;kette;kopie;alt;einzeln;weiter;soll;j;id;ec;gesamt;ziel
  grund←¯15055671x
  werte←grund PatchedCounts grund
  steine←GetStoneTableThroughLegacyBuilder
  ablage←werte BuildHiddenWithBackwardStorage steine
  tropfen←werte MonsterVisible ((⊂steine),(⊂ablage))
  start←InitialBowlsThroughOldFactory werte
  ref←grund WorkCounts grund
  folge←ref BuildVisible (BuildHidden ref)
  AssertEqual (⊂folge) (⊂tropfen) (⊂'Die 46 Tropfen stimmen mit der unabhängigen Folge überein')
  AssertEqual (⊂STONES) (⊂steine) (⊂'Die Steintabelle entspricht der Referenz')
  AssertEqual (⊂InitialBowls ref) (⊂start) (⊂'Beide Versuche beginnen mit der richtigen Füllung')
  vor←start[⍳6]
  lauf←start[⍳6]
  z←46 31⍴0x
  :For i :In ⍳46
      wert←tropfen[i]
      ordnung←MonsterOrderFromValue wert
      AssertEqual (⊂BowlOrderFromDrop folge[i]) (⊂ordnung) (⊂'Die Reihenfolge gehört zum aktuellen Tropfen')
      daten←(⊂wert),(⊂steine),(⊂vor),(⊂ordnung)
      kette←(⊂wert),(⊂steine),(⊂lauf),(⊂ordnung)
      kopie←(⊂wert),(⊂steine[⍳46;]),(⊂vor[⍳6]),(⊂ordnung[⍳6])
      alt←lauf[⍳6]
      AssertEqual (⊂i Stage18ReferencePours daten) (⊂i MonsterPours daten) (⊂'Die Einschenkungen vor dem Einzelversuch stimmen')
      AssertEqual (⊂i Stage18ReferencePours kette) (⊂i MonsterPours kette) (⊂'Auch die fortgesetzte Folge schenkt vor dem Rühren richtig ein')
      einzeln←i OldStir daten
      weiter←i OldStir kette
      soll←i Stage20ReferenceStir daten
      AssertEqual (⊂i Stage20SequentialStir daten) (⊂einzeln) (⊂'Der Einzelversuch liest die bereits erneuerten Nachbarn')
      AssertEqual (⊂i Stage20SequentialStir kette) (⊂weiter) (⊂'Die fortgesetzte Folge liest dieselben Nachbarn aus ihrem jeweiligen Zustand')
      :For j :In ⍳6
          id←ordnung[j]
          AssertEqual (⊂(j=1)) (⊂(einzeln[id]=soll[id])) (⊂'Bei richtigem Vorzustand stimmt genau die zuerst gerührte Schüssel')
          AssertEqual (⊂((i=1)∧(j=1))) (⊂(weiter[id]=soll[id])) (⊂'In der fortgesetzten Folge stimmt nur der allererste Rührschritt')
      :EndFor
      ec←⎕EC 'i Stage20LegacyStirRegression daten'
      AssertEqual (⊂0) (⊂ec[1]) (⊂'Die belegte Abweichung lässt die Gleichheitsprüfung scheitern')
      ⍝ Die ursprüngliche Gleichheitsprüfung läuft im aktiven Weg ohne Fehlerfang.
      i Stage20StirRegression daten
      AssertEqual (⊂,4) (⊂⍴daten) (⊂'Das Paket des Einzelversuchs behält alle vier Felder')
      AssertEqual (⊂,4) (⊂⍴kette) (⊂'Das Paket der fortgesetzten Folge behält alle vier Felder')
      :For j :In ⍳4
          ⍝ Grenzfehler 18090. Genau dasselbe Feld unmittelbar prüfen, ohne erneute Verpackung.
          :If ~(kopie[j]≡daten[j])
              ⎕ERROR 'Jedes Eingabefeld des Einzelversuchs bleibt unverändert'
          :EndIf
          :If j=3
              AssertEqual (⊂alt) (⊂⊃kette[j]) (⊂'Die Eingabeschüsseln der fortgesetzten Folge bleiben erhalten')
          :Else
              ⍝ Grenzfehler 18090. Genau dasselbe Feld unmittelbar prüfen, ohne erneute Verpackung.
              :If ~(kopie[j]≡kette[j])
                  ⎕ERROR 'Die weiteren Felder der fortgesetzten Folge bleiben erhalten'
              :EndIf
          :EndIf
      :EndFor
      z[i;]←wert,ordnung,vor,einzeln,weiter,soll
      vor←soll
      lauf←weiter
  :EndFor
  gesamt←start OldApplyVisible ((⊂tropfen),(⊂steine))
  ziel←(InitialBowls ref) ApplyVisible folge
  AssertEqual (⊂lauf) (⊂⊃gesamt[1]) (⊂'Der historische Gesamtaufruf liefert den fortgesetzten Zustand')
  AssertEqual (⊂vor) (⊂⊃ziel[1]) (⊂'Die einzelnen Referenzschritte erreichen das Ergebnis von ApplyVisible')
  AssertEqual (⊂ordnung) (⊂⊃gesamt[2]) (⊂'Der historische Aufruf liefert die Folge des letzten Tropfens')
  AssertEqual (⊂ordnung) (⊂⊃ziel[2]) (⊂'Auch die Referenz endet mit der Folge des letzten Tropfens')
  AssertEqual (⊂InitialBowls ref) (⊂start) (⊂'Die Anfangsschüsseln blieben unverändert')
  AssertEqual (⊂folge) (⊂tropfen) (⊂'Die Tropfenfolge blieb unverändert')
  AssertEqual (⊂STONES) (⊂steine) (⊂'Die Steine blieben unverändert')
∇

∇ RunStage20Tests;befund
  RunStage19Tests
  befund←Stage20StirProbe
  AssertEqual (⊂46 31) (⊂⍴befund) (⊂'Alle 46 Einzelversuche und beide vollständigen Folgen liegen vor')
  ⎕←'DISCOVERY10: ALTWEG BELEGT UND 46 AKTIVE GLEICHHEITSPRUEFUNGEN BESTANDEN'
∇
