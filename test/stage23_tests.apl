⍝ Die ersten 20 Felder jeder Zeile kommen aus der Produktion. Die Referenz liefert die sechs Sollkennungen.
∇ z←Stage23PostStirProbe;grund;werte;steine;ablage;tropfen;start;anfang;ref;sichtbar;paar;alt;erwartet;ergebnis;spur;runde;soll;erhalten;gesamt;ziel
  grund←¯15055671x
  werte←grund PatchedCounts grund
  steine←GetStoneTableThroughLegacyBuilder
  ablage←werte BuildHiddenWithBackwardStorage steine
  tropfen←werte MonsterVisible ((⊂steine),(⊂ablage))
  start←InitialBowlsThroughOldFactory werte
  anfang←start MonsterApplyVisible ((⊂tropfen),(⊂steine))
  ref←grund WorkCounts grund
  sichtbar←ref BuildVisible (BuildHidden ref)
  paar←(InitialBowls ref) ApplyVisible sichtbar
  alt←⊃paar[1]
  erwartet←⊃paar[2]
  AssertEqual (⊂sichtbar) (⊂tropfen) (⊂'Alle Tropfen stimmen vor dem Nachrühren')
  AssertEqual (⊂alt) (⊂⊃anfang[1]) (⊂'Die sechs Ausgangsinhalte stimmen')
  AssertEqual (⊂erwartet) (⊂⊃anfang[2]) (⊂'Die Eingabe enthält die Reihenfolge von Tropfen 46')
  ergebnis←PostStirWithOrderLatch anfang
  spur←⊃ergebnis[3]
  AssertEqual (⊂12 20) (⊂⍴spur) (⊂'Die Produktion gibt zwölf vollständige Diagnosezeilen zurück')
  z←12 26⍴0x
  :For runde :In ⍳12
      soll←runde Stage22ReferenceStep alt
      AssertEqual (⊂⊃soll[1]) (⊂spur[runde;1]) (⊂'Die gespeicherte Summe entspricht A1')
      AssertEqual (⊂⊃soll[2]) (⊂spur[runde;2]) (⊂'Der einbasierte Rang stimmt')
      AssertEqual (⊂⊃soll[3]) (⊂spur[runde;2+⍳6]) (⊂'Die aktuelle Nachrührordnung bleibt für die Diagnose sichtbar')
      AssertEqual (⊂⊃soll[4]) (⊂spur[runde;8+⍳6]) (⊂'Alle sechs Rührergebnisse stimmen')
      erhalten←spur[runde;14+⍳6]
      erwartet Stage22OrderRegression erhalten
      z[runde;]←spur[runde;],erwartet
      alt←⊃soll[4]
  :EndFor
  gesamt←MonsterPostStir12 anfang
  ziel←grund Sauce grund
  AssertEqual (⊂,2) (⊂⍴gesamt) (⊂'Der Aufrufer erhält genau zwei Ergebnisfelder')
  AssertEqual (⊂alt) (⊂⊃ergebnis[1]) (⊂'Der Flicken übernimmt die richtigen Endinhalte')
  AssertEqual (⊂erwartet) (⊂⊃ergebnis[2]) (⊂'Die letzte Ausgabe enthält die gesicherte Folge')
  :If ~((gesamt[1]≡ziel[1])∧(gesamt[2]≡ziel[2]))
      ⎕ERROR 'Inhalte oder Reihenfolge weichen von der vollständigen Referenz ab.'
  :EndIf
  :If ~((anfang[1]≡paar[1])∧(anfang[2]≡paar[2]))
      ⎕ERROR 'Das Nachrühren hat die Eingabe verändert.'
  :EndIf
∇

⍝ Zwei verschiedene Eingangsfolgen bei denselben Schüsseln und Änderungen außerhalb des Aufrufs.
∇ z←Stage23LatchProbe;schalen;erste;zweite;eingang;a;b;spurA;spurB;ausgabe;runde
  schalen←1x 2x 3x 4x 5x 6x
  erste←2 4 6 1 3 5
  zweite←5 3 1 6 4 2
  eingang←(⊂schalen),(⊂erste)
  a←PostStirWithOrderLatch eingang
  spurA←⊃a[3]
  z←6⍴0
  eingang[2]←⊂zweite
  z[1]←(zweite≡⊃eingang[2])∧(erste≡⊃a[2])
  b←PostStirWithOrderLatch eingang
  spurB←⊃b[3]
  z[2]←(zweite≡⊃b[2])∧(erste≡⊃a[2])
  z[3]←(a[1]≡b[1])∧((PostStir12 schalen)≡⊃b[1])
  z[4]←spurA[;⍳14]≡spurB[;⍳14]
  :For runde :In ⍳12
      erste Stage22OrderRegression spurA[runde;14+⍳6]
      zweite Stage22OrderRegression spurB[runde;14+⍳6]
  :EndFor
  ausgabe←⊃a[2]
  ausgabe[1]←0
  z[5]←(ausgabe[1]=0)∧(erste≡⊃a[2])∧(zweite≡⊃b[2])
  spurB[12;15]←0
  z[6]←(spurB[12;15]=0)∧(zweite≡⊃b[2])∧(zweite≡⊃eingang[2])
∇

∇ RunStage23Tests;befund;schutz
  RunStage22Tests
  befund←Stage23PostStirProbe
  AssertEqual (⊂12 26) (⊂⍴befund) (⊂'Alle zwölf Runden enthalten die aktive und die verlangte Reihenfolge')
  schutz←Stage23LatchProbe
  AssertEqual (⊂1 1 1 1 1 1) (⊂schutz) (⊂'Alle sechs Prüfungen zur Trennung der Reihenfolgen bestehen')
  ⎕←'PATCH11: 72 INHALTE, 72 KENNUNGEN UND SECHS SCHUTZPRUEFUNGEN BESTANDEN'
∇
