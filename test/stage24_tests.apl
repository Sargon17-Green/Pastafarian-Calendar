⍝ Die Gleichheitsprüfung fragt alle sechs Kennungen ab, bevor sie die ganze Folge vergleicht.
∇ Stage24NextBowlRegression daten;ist;soll;id
  ist←6⍴0
  soll←6⍴0
  :For id :In ⍳6
      ist[id]←daten MonsterNextBowl id
      soll[id]←daten NextBowlInDrop46Order id
  :EndFor
  :If ~ist≡soll
      ⎕ERROR 'DISCOVERY12_NACHFOLGER_DIVERGENZ'
  :EndIf
∇

⍝ Jede Zeile enthält eine Anordnung und dann die beiden Nachfolgerlisten für die Kennungen 1 bis 6.
∇ z←Stage24NextBowlProbe;schalen;fest;treffer;anzahl;verteilung;gruen;rot;d;ordnung;daten;kopie;ist;soll;id;pos;ec
  schalen←InitialBowlsThroughOldFactory (1x 1x 1x 2x 2x)
  fest←2 3 4 5 6 1
  treffer←6⍴0
  verteilung←7⍴0
  gruen←0
  rot←0
  z←720 18⍴0
  :For d :In ⍳720
      ordnung←MonsterOrderFromValue d
      AssertEqual (⊂BowlOrderFromDrop d) (⊂ordnung) (⊂'Die Anordnung entspricht dem geprüften Rang')
      daten←(⊂schalen),(⊂ordnung)
      kopie←(⊂schalen[⍳6]),(⊂ordnung[⍳6])
      ist←6⍴0
      soll←6⍴0
      :For id :In ⍳6
          ist[id]←daten MonsterNextBowl id
          soll[id]←daten NextBowlInDrop46Order id
          AssertEqual (⊂fest[id]) (⊂ist[id]) (⊂'Der alte Aufruf folgt der festen Kennung')
      :EndFor
      ⍝ Die ersten fünf Nachbarn stehen unmittelbar rechts. Die letzte Schüssel führt zur ersten.
      :For pos :In ⍳5
          AssertEqual (⊂ordnung[pos+1]) (⊂soll[ordnung[pos]]) (⊂'Die Referenz folgt der nächsten Position')
      :EndFor
      AssertEqual (⊂ordnung[1]) (⊂soll[ordnung[6]]) (⊂'Nach der letzten Position folgt die erste')
      treffer←treffer+(ist=soll)
      anzahl←+/ist=soll
      verteilung[anzahl+1]←verteilung[anzahl+1]+1
      :If anzahl=6
          Stage24NextBowlRegression daten
          gruen←gruen+1
      :Else
          ec←⎕EC 'Stage24NextBowlRegression daten'
          AssertEqual (⊂0) (⊂ec[1]) (⊂'Die einzeln belegte Abweichung lässt den Gesamtvergleich scheitern')
          rot←rot+1
      :EndIf
      :If ~((daten[1]≡kopie[1])∧(daten[2]≡kopie[2]))
          ⎕ERROR 'Die Abfragen haben die Schüsseln oder die Reihenfolge verändert.'
      :EndIf
      z[d;]←ordnung,ist,soll
  :EndFor
  AssertEqual (⊂144 144 144 144 144 144) (⊂treffer) (⊂'Bei jeder Kennung stimmen 144 der 720 Nachfolger')
  AssertEqual (⊂864) (⊂+/treffer) (⊂'Insgesamt treffen 864 Abfragen die richtige Schüssel')
  AssertEqual (⊂216 288 90 120 0 0 6) (⊂verteilung) (⊂'Die Anzahlen für null bis sechs Treffer stimmen')
  AssertEqual (⊂6) (⊂gruen) (⊂'Sechs Anordnungen stimmen in allen Nachfolgern')
  AssertEqual (⊂714) (⊂rot) (⊂'Bei den übrigen 714 Anordnungen ist der Fehler belegt')
∇

⍝ Am Gründungstag entsteht die Abfragefolge aus dem vollständigen Weg über Tropfen 46 und zwölf Nachrührrunden.
∇ z←Stage24FoundationProbe;grund;werte;steine;ablage;tropfen;start;anfang;daten;ziel;ordnung;ist;soll;id;ec
  grund←¯15055671x
  werte←grund PatchedCounts grund
  steine←GetStoneTableThroughLegacyBuilder
  ablage←werte BuildHiddenWithBackwardStorage steine
  tropfen←werte MonsterVisible ((⊂steine),(⊂ablage))
  start←InitialBowlsThroughOldFactory werte
  anfang←start MonsterApplyVisible ((⊂tropfen),(⊂steine))
  daten←MonsterPostStir12 anfang
  ziel←grund Sauce grund
  ordnung←⊃daten[2]
  AssertEqual (⊂⊃ziel[1]) (⊂⊃daten[1]) (⊂'Alle sechs Endinhalte entsprechen der vollständigen Referenz')
  AssertEqual (⊂⊃ziel[2]) (⊂ordnung) (⊂'Die gesicherte Folge entspricht der vollständigen Referenz')
  AssertEqual (⊂BowlOrderFromDrop tropfen[46]) (⊂ordnung) (⊂'Die Abfrage erhält die Folge von Tropfen 46')
  AssertEqual (⊂4 5 2 3 6 1) (⊂ordnung) (⊂'Die Schüssel mit Kennung eins steht am Ende der Folge')
  ist←6⍴0
  soll←6⍴0
  :For id :In ⍳6
      ist[id]←daten MonsterNextBowl id
      soll[id]←ziel NextBowlInDrop46Order id
  :EndFor
  AssertEqual (⊂2 3 4 5 6 1) (⊂ist) (⊂'Der historische Aufruf springt von Kennung eins zu zwei')
  AssertEqual (⊂4 3 6 5 2 1) (⊂soll) (⊂'Die gesicherte Reihenfolge verlangt nach Kennung eins die vier')
  ec←⎕EC 'Stage24NextBowlRegression daten'
  AssertEqual (⊂0) (⊂ec[1]) (⊂'Der Gesamtvergleich scheitert auch mit der echten Folge')
  :If ~((daten[1]≡ziel[1])∧(daten[2]≡ziel[2]))
      ⎕ERROR 'Die Abfrage hat das Ergebnis des Nachrührens verändert.'
  :EndIf
  z←ordnung,ist,soll
∇

∇ RunStage24Tests;befund;grund
  RunStage23Tests
  befund←Stage24NextBowlProbe
  AssertEqual (⊂720 18) (⊂⍴befund) (⊂'Alle Anordnungen und beide vollständigen Nachfolgerlisten liegen vor')
  grund←Stage24FoundationProbe
  AssertEqual (⊂befund[442;]) (⊂grund) (⊂'Der echte Gründungstag bestätigt die unabhängig geprüfte Anordnung 442')
  ⎕←'DISCOVERY12: 864 TREFFER, 3456 ABWEICHUNGEN UND 714 FEHLERHAFTE ANORDNUNGEN'
∇
