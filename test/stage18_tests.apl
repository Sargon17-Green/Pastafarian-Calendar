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
  grund←¯15055671x
  werte←grund PatchedCounts grund
  AssertEqual (⊂1x 1x 1x 2x 2x) (⊂werte) (⊂'Die Fabrik erhält die Arbeitswerte des Gründungstags')
  fest←87617x 136163x 289447x 724205x 944789x 1907167x
  schalen←InitialBowlsThroughOldFactory werte
  AssertEqual (⊂fest) (⊂schalen) (⊂'Alle sechs Anfangsschüsseln haben den festen Sollinhalt')
  AssertEqual (⊂InitialBowls (grund WorkCounts grund)) (⊂schalen) (⊂'Die unabhängige Berechnung der Anfangsschüsseln stimmt')
  steine←GetStoneTableThroughLegacyBuilder
  AssertEqual (⊂STONES) (⊂steine) (⊂'Die alte Fabrik erhält die vollständige Steintabelle')
  AssertEqual (⊂17 29 43 71 101) (⊂steine[1;]) (⊂'Die erste Steinzeile ist fest vorgegeben')
  z←720 18⍴0x
  treffer←3⍴0
  fehler←3⍴0
  leer←3⍴0
  ganz←0
  rot←0
  :For d :In ⍳720
      wert←d×1x
      ordnung←MonsterOrderFromValue wert
      AssertEqual (⊂BowlOrderFromDrop wert) (⊂ordnung) (⊂'Die Anordnung stammt aus dem geprüften Produktionsweg')
      daten←(⊂wert),(⊂steine),(⊂schalen),(⊂ordnung)
      kopie←(⊂wert),(⊂steine[⍳46;]),(⊂schalen[⍳6]),(⊂ordnung[⍳6])
      ist←1 LegacyPours daten
      soll←1 Stage18ReferencePours daten
      AssertEqual (⊂,6) (⊂⍴ist) (⊂'Der alte Weg gibt genau sechs Mengen aus')
      AssertEqual (⊂,6) (⊂⍴soll) (⊂'Die Referenz gibt genau sechs Mengen aus')
      ⍝ Alle Summen liegen hier zwischen eins und M. Die feste Rechnung kommt ohne Restbildung aus.
      quadrat←wert×wert
      alt←quadrat+1489492x 3948732x 12446228x
      vorgabe←quadrat+(17x 29x 43x×fest[3↑ordnung])+3x 5x 7x
      AssertEqual (⊂alt) (⊂3↑ist) (⊂'Die alte Küche liest stets dieselben drei Inhalte')
      AssertEqual (⊂vorgabe) (⊂3↑soll) (⊂'Die geforderten Mengen folgen den ersten drei Positionen')
      :For j :In ⍳3
          AssertEqual (⊂(ordnung[j]=j)) (⊂(ist[j]=soll[j])) (⊂'Nur eine unveränderte Kennung lässt die jeweilige Menge gleich')
          :If ist[j]=soll[j]
              treffer[j]←treffer[j]+1
          :Else
              fehler[j]←fehler[j]+1
          :EndIf
          AssertEqual (⊂0) (⊂ist[j+3]) (⊂'Die hinteren Positionen bleiben im alten Weg leer')
          AssertEqual (⊂0) (⊂soll[j+3]) (⊂'Die hinteren Positionen bleiben in der Referenz leer')
          leer[j]←leer[j]+1
      :EndFor
      :If ist≡soll
          1 Stage18LegacyRegression daten
          ganz←ganz+1
      :Else
          ec←⎕EC '1 Stage18LegacyRegression daten'
          AssertEqual (⊂0) (⊂ec[1]) (⊂'Die nachgewiesene Abweichung lässt die Gleichheitsprüfung scheitern')
          rot←rot+1
      :EndIf
      ⍝ Die unveränderte Gleichheitsprüfung läuft jetzt für alle Anordnungen ohne Fehlerfang.
      1 Stage18PourRegression daten
      ⍝ NARS meldete an der verschachtelten Gesamtprüfung LIMIT ERROR. Alle Felder einzeln mitsamt ihrer Form prüfen.
      AssertEqual (⊂,4) (⊂⍴daten) (⊂'Die Eingabe bleibt ein Vektor mit vier Feldern')
      AssertEqual (⊂⍴kopie) (⊂⍴daten) (⊂'Die Form entspricht der Sicherung')
      :For j :In ⍳4
          AssertEqual (⊂kopie[j]) (⊂daten[j]) (⊂'Jedes Feld stimmt vollständig mit der Sicherung überein')
      :EndFor
      z[d;]←ordnung,ist,soll
  :EndFor
  AssertEqual (⊂120 120 120) (⊂treffer) (⊂'Je Position führen 120 gleiche Kennungen zu gleichen Mengen')
  AssertEqual (⊂600 600 600) (⊂fehler) (⊂'Je Position weichen 600 Einschenkungen ab')
  AssertEqual (⊂720 720 720) (⊂leer) (⊂'Alle 2160 hinteren Mengen sind null')
  AssertEqual (⊂6) (⊂ganz) (⊂'Nur die sechs Anordnungen mit unveränderten ersten drei Kennungen stimmen ganz')
  AssertEqual (⊂714) (⊂rot) (⊂'Die übrigen 714 Anordnungen zeigen den historischen Fehler')
  AssertEqual (⊂fest) (⊂schalen) (⊂'Alle sechs Anfangsinhalte blieben erhalten')
  AssertEqual (⊂STONES) (⊂steine) (⊂'Die Steintabelle blieb erhalten')
∇

∇ RunStage18Tests;befund
  RunStage17Tests
  befund←Stage18PourProbe
  AssertEqual (⊂720 18) (⊂⍴befund) (⊂'Alle Anordnungen und beide Mengenfolgen liegen vollständig vor')
  ⎕←'DISCOVERY09: ALTWEG BELEGT UND ALLE 720 AKTIVEN VERGLEICHE BESTANDEN'
∇
