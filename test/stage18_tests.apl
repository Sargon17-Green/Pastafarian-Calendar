⍝ Die drei Ausdrücke aus ApplyVisible werden vor dem Rühren einzeln sichtbar.
⍝ Die Referenz bestimmt die Reihenfolge selbst und verwendet die eigene Steintabelle.
∇ z←i Stage18ReferencePours daten;wert;alt;folge
  wert←⊃daten[1]
  alt←⊃daten[3]
  folge←BowlOrderFromDrop wert
  z←6⍴0x
  z[1]←Save ((wert×wert)+(STONES[i;WHEAT]×alt[folge[1]])+(3×i))
  z[2]←Save ((wert×wert)+(STONES[i;BARLEY]×alt[folge[2]])+(5×i))
  z[3]←Save ((wert×wert)+(STONES[i;SALT]×alt[folge[3]])+(7×i))
∇

∇ i Stage18PourRegression daten;ist;soll
  ist←i MonsterPours daten
  soll←i Stage18ReferencePours daten
  :If ~ist≡soll
      ⎕ERROR 'DISCOVERY09_EINSCHENKEN_DIVERGENZ'
  :EndIf
∇

⍝ Nur die getrennte historische Probe ruft die alte Küche direkt auf.
∇ i Stage18LegacyRegression daten;ist;soll
  ist←i LegacyPours daten
  soll←i Stage18ReferencePours daten
  :If ~ist≡soll
      ⎕ERROR 'DISCOVERY09_EINSCHENKEN_DIVERGENZ'
  :EndIf
∇

⍝ Jede Zeile enthält sechs Kennungen, sechs tatsächlich ausgegebene und sechs geforderte Mengen.
⍝ Jeder Versuch beginnt mit denselben sechs Anfangsschüsseln und der ersten Steinzeile.
∇ z←Stage18PourProbe;grund;werte;fest;schalen;steine;treffer;fehler;leer;ganz;rot;d;wert;ordnung;daten;kopie;ist;soll;quadrat;alt;vorgabe;j;ec
  Testspur19Ort←18033
  grund←¯15055671x
  Testspur19Ort←18034
  werte←grund PatchedCounts grund
  Testspur19Ort←18035
  AssertEqual (⊂1x 1x 1x 2x 2x) (⊂werte) (⊂'Die Fabrik erhält die Arbeitswerte des Gründungstags')
  Testspur19Ort←18036
  fest←87617x 136163x 289447x 724205x 944789x 1907167x
  Testspur19Ort←18037
  schalen←InitialBowlsThroughOldFactory werte
  Testspur19Ort←18038
  AssertEqual (⊂fest) (⊂schalen) (⊂'Alle sechs Anfangsschüsseln haben den festen Sollinhalt')
  Testspur19Ort←18039
  AssertEqual (⊂InitialBowls (grund WorkCounts grund)) (⊂schalen) (⊂'Die unabhängige Berechnung der Anfangsschüsseln stimmt')
  Testspur19Ort←18040
  steine←GetStoneTableThroughLegacyBuilder
  Testspur19Ort←18041
  AssertEqual (⊂STONES) (⊂steine) (⊂'Die alte Fabrik erhält die vollständige Steintabelle')
  Testspur19Ort←18042
  AssertEqual (⊂17 29 43 71 101) (⊂steine[1;]) (⊂'Die erste Steinzeile ist fest vorgegeben')
  Testspur19Ort←18043
  z←720 18⍴0x
  Testspur19Ort←18044
  treffer←3⍴0
  Testspur19Ort←18045
  fehler←3⍴0
  Testspur19Ort←18046
  leer←3⍴0
  Testspur19Ort←18047
  ganz←0
  Testspur19Ort←18048
  rot←0
  :For d :In ⍳720
      Testspur19Index←d
      Testspur19Ort←18050
      wert←d×1x
      Testspur19Ort←18051
      ordnung←MonsterOrderFromValue wert
      Testspur19Ort←18052
      AssertEqual (⊂BowlOrderFromDrop wert) (⊂ordnung) (⊂'Die Anordnung stammt aus dem geprüften Produktionsweg')
      Testspur19Ort←18053
      daten←(⊂wert),(⊂steine),(⊂schalen),(⊂ordnung)
      Testspur19Ort←18054
      kopie←(⊂wert),(⊂steine[⍳46;]),(⊂schalen[⍳6]),(⊂ordnung[⍳6])
      Testspur19Ort←18055
      ist←1 LegacyPours daten
      Testspur19Ort←18056
      soll←1 Stage18ReferencePours daten
      Testspur19Ort←18057
      AssertEqual (⊂,6) (⊂⍴ist) (⊂'Der alte Weg gibt genau sechs Mengen aus')
      Testspur19Ort←18058
      AssertEqual (⊂,6) (⊂⍴soll) (⊂'Die Referenz gibt genau sechs Mengen aus')
      ⍝ Alle Summen liegen hier zwischen eins und M. Die feste Rechnung kommt ohne Restbildung aus.
      Testspur19Ort←18060
      quadrat←wert×wert
      Testspur19Ort←18061
      alt←quadrat+1489492x 3948732x 12446228x
      Testspur19Ort←18062
      vorgabe←quadrat+(17x 29x 43x×fest[3↑ordnung])+3x 5x 7x
      Testspur19Ort←18063
      AssertEqual (⊂alt) (⊂3↑ist) (⊂'Die alte Küche liest stets dieselben drei Inhalte')
      Testspur19Ort←18064
      AssertEqual (⊂vorgabe) (⊂3↑soll) (⊂'Die geforderten Mengen folgen den ersten drei Positionen')
      :For j :In ⍳3
          Testspur19Ort←18066
          AssertEqual (⊂(ordnung[j]=j)) (⊂(ist[j]=soll[j])) (⊂'Nur eine unveränderte Kennung lässt die jeweilige Menge gleich')
          :If ist[j]=soll[j]
              Testspur19Ort←18068
              treffer[j]←treffer[j]+1
          :Else
              Testspur19Ort←18070
              fehler[j]←fehler[j]+1
          :EndIf
          Testspur19Ort←18072
          AssertEqual (⊂0) (⊂ist[j+3]) (⊂'Die hinteren Positionen bleiben im alten Weg leer')
          Testspur19Ort←18073
          AssertEqual (⊂0) (⊂soll[j+3]) (⊂'Die hinteren Positionen bleiben in der Referenz leer')
          Testspur19Ort←18074
          leer[j]←leer[j]+1
      :EndFor
      :If ist≡soll
          Testspur19Ort←18077
          1 Stage18LegacyRegression daten
          Testspur19Ort←18078
          ganz←ganz+1
      :Else
          Testspur19Ort←18080
          ec←⎕EC '1 Stage18LegacyRegression daten'
          Testspur19Ort←18081
          AssertEqual (⊂0) (⊂ec[1]) (⊂'Die nachgewiesene Abweichung lässt die Gleichheitsprüfung scheitern')
          Testspur19Ort←18082
          rot←rot+1
      :EndIf
      ⍝ Die unveränderte Gleichheitsprüfung läuft jetzt für alle Anordnungen ohne Fehlerfang.
      Testspur19Ort←18085
      1 Stage18PourRegression daten
      ⍝ NARS meldete an der verschachtelten Gesamtprüfung LIMIT ERROR. Alle Felder einzeln mitsamt ihrer Form prüfen.
      Testspur19Ort←18087
      AssertEqual (⊂,4) (⊂⍴daten) (⊂'Die Eingabe bleibt ein Vektor mit vier Feldern')
      Testspur19Ort←18088
      AssertEqual (⊂⍴kopie) (⊂⍴daten) (⊂'Die Form entspricht der Sicherung')
      :For j :In ⍳4
          Testspur19Ort←18090
          ⍝ Grenzfehler 18090. Genau dasselbe Feld unmittelbar prüfen, ohne erneute Verpackung.
          :If ~(kopie[j]≡daten[j])
              ⎕ERROR 'Jedes Feld stimmt vollständig mit der Sicherung überein'
          :EndIf
      :EndFor
      Testspur19Ort←18092
      z[d;]←ordnung,ist,soll
  :EndFor
  Testspur19Ort←18094
  AssertEqual (⊂120 120 120) (⊂treffer) (⊂'Je Position führen 120 gleiche Kennungen zu gleichen Mengen')
  Testspur19Ort←18095
  AssertEqual (⊂600 600 600) (⊂fehler) (⊂'Je Position weichen 600 Einschenkungen ab')
  Testspur19Ort←18096
  AssertEqual (⊂720 720 720) (⊂leer) (⊂'Alle 2160 hinteren Mengen sind null')
  Testspur19Ort←18097
  AssertEqual (⊂6) (⊂ganz) (⊂'Nur die sechs Anordnungen mit unveränderten ersten drei Kennungen stimmen ganz')
  Testspur19Ort←18098
  AssertEqual (⊂714) (⊂rot) (⊂'Die übrigen 714 Anordnungen zeigen den historischen Fehler')
  Testspur19Ort←18099
  AssertEqual (⊂fest) (⊂schalen) (⊂'Alle sechs Anfangsinhalte blieben erhalten')
  Testspur19Ort←18100
  AssertEqual (⊂STONES) (⊂steine) (⊂'Die Steintabelle blieb erhalten')
∇

∇ RunStage18Tests;befund
  Testspur19Ort←18104
  RunStage17Tests
  Testspur19Ort←18105
  befund←Stage18PourProbe
  Testspur19Ort←18106
  AssertEqual (⊂720 18) (⊂⍴befund) (⊂'Alle Anordnungen und beide Mengenfolgen liegen vollständig vor')
  Testspur19Ort←18107
  ⎕←'DISCOVERY09: ALTWEG BELEGT UND ALLE 720 AKTIVEN VERGLEICHE BESTANDEN'
∇
