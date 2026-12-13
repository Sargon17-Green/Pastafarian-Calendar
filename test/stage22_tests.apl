⍝ Eine Runde aus PostStir12. Die Referenz benutzt die eigene A1-Summe und den einbasierten Entpacker.
∇ z←runde Stage22ReferenceStep alt;gespeichert;rang;folge;neu;pos;id;links;rechts;s
  gespeichert←PostStirSavedSum ((⊂alt),(⊂runde))
  AssertEqual (⊂Save ((+/alt)+(149×runde))) (⊂gespeichert) (⊂'A1 speichert die Summe erst nach dem Zuschlag')
  rang←1+(720 RegularMod (gespeichert-1))
  folge←PermutationUnrank1 rang
  neu←6⍴0x
  :For pos :In ⍳6
      id←folge[pos]
      links←folge[6 Wrap1 (pos-1)]
      rechts←folge[6 Wrap1 (pos+1)]
      s←alt[id]+(3×alt[links])+(5×alt[rechts])+gespeichert+runde+(pos×pos)
      neu[id]←Save ((s×s)+(7×alt[links]×alt[rechts]))
  :EndFor
  z←(⊂gespeichert),(⊂rang),(⊂folge),(⊂neu)
∇

∇ erwartet Stage22OrderRegression erhalten
  :If ~erwartet≡erhalten
      ⎕ERROR 'DISCOVERY11_REIHENFOLGE_DIVERGENZ'
  :EndIf
∇

⍝ Spalten je Runde. A1-Wert, Rang, Rührfolge, sechs Inhalte, ausgegebene und verlangte Reihenfolge.
∇ z←Stage22PostStirProbe;grund;werte;steine;ablage;tropfen;start;anfang;ref;sichtbar;paar;alt;erwartet;stand;runde;schritt;soll;gespeichert;rang;folge;schalen;erhalten;treffer;ec;gesamt;ziel;aktiv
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
  AssertEqual (⊂sichtbar) (⊂tropfen) (⊂'Alle 46 Tropfen stimmen')
  AssertEqual (⊂alt) (⊂⊃anfang[1]) (⊂'Alle sechs Inhalte stimmen vor dem Nachrühren')
  AssertEqual (⊂BowlOrderFromDrop sichtbar[46]) (⊂erwartet) (⊂'Die verlangte Folge gehört zu Tropfen 46')
  AssertEqual (⊂4 5 2 3 6 1) (⊂erwartet) (⊂'Die feste Schlussfolge des Gründungstags stimmt')
  AssertEqual (⊂erwartet) (⊂⊃anfang[2]) (⊂'Vor dem Nachrühren steht die richtige Folge im Ausgabefeld')
  erwartet Stage22OrderRegression (⊃anfang[2])
  stand←anfang
  treffer←0
  z←12 26⍴0x
  :For runde :In ⍳12
      schritt←runde LegacyPostStirStep stand
      soll←runde Stage22ReferenceStep alt
      schalen←⊃schritt[1]
      erhalten←⊃schritt[2]
      gespeichert←⊃schritt[3]
      rang←⊃schritt[4]
      folge←⊃schritt[5]
      AssertEqual (⊂⊃soll[1]) (⊂gespeichert) (⊂'Die Produktion verwendet genau den gespeicherten A1-Wert')
      AssertEqual (⊂⊃soll[2]) (⊂rang) (⊂'Der einbasierte Rang stimmt')
      AssertEqual (⊂⊃soll[3]) (⊂folge) (⊂'Die Nachrührordnung stimmt mit dem Referenzrang überein')
      AssertEqual (⊂⊃soll[4]) (⊂schalen) (⊂'Alle sechs Inhalte stimmen in Kennungsfolge')
      AssertEqual (⊂folge) (⊂erhalten) (⊂'Die alte Küche gibt ihre aktuelle Rührfolge zurück')
      AssertTrue (⊂~erwartet≡erhalten) (⊂'Die ausgegebene Reihenfolge weicht von Tropfen 46 ab')
      treffer←treffer+(+/erwartet=erhalten)
      ec←⎕EC 'erwartet Stage22OrderRegression erhalten'
      AssertEqual (⊂0) (⊂ec[1]) (⊂'Die nachgewiesene Überschreibung lässt die Gleichheitsprüfung scheitern')
      z[runde;]←gespeichert,rang,folge,schalen,erhalten,erwartet
      stand←schritt[1 2]
      alt←⊃soll[4]
  :EndFor
  AssertEqual (⊂491 671 438 116 200 69 231 127 384 526 500 116) (⊂z[;2]) (⊂'Alle zwölf Ränge stimmen mit den festen Vorgaben überein')
  AssertEqual (⊂10) (⊂treffer) (⊂'Nur zehn der 72 ausgegebenen Kennungen stimmen an ihrer Position')
  AssertEqual (⊂1 6 5 2 4 3) (⊂erhalten) (⊂'Am Ende steht die Folge der zwölften Runde im Ausgabefeld')
  gesamt←LegacyPostStir12 anfang
  ziel←grund Sauce grund
  AssertEqual (⊂schalen) (⊂⊃gesamt[1]) (⊂'Der historische Aufruf erreicht die sechs einzeln berechneten Inhalte')
  AssertEqual (⊂⊃ziel[1]) (⊂⊃gesamt[1]) (⊂'Alle sechs Endinhalte stimmen mit der vollständigen Referenz überein')
  AssertEqual (⊂erwartet) (⊂⊃ziel[2]) (⊂'Die Referenz behält die Folge von Tropfen 46')
  AssertEqual (⊂erhalten) (⊂⊃gesamt[2]) (⊂'Der historische Aufruf liefert die letzte Nachrührordnung')
  aktiv←MonsterPostStir12 anfang
  AssertEqual (⊂schalen) (⊂⊃aktiv[1]) (⊂'Der Flicken lässt die sechs Endinhalte unverändert')
  erwartet Stage22OrderRegression (⊃aktiv[2])
  :If ~((anfang[1]≡paar[1])∧(anfang[2]≡paar[2]))
      ⎕ERROR 'Der Eingang des Nachrührens wurde verändert.'
  :EndIf
∇

∇ RunStage22Tests;befund
  RunStage21Tests
  befund←Stage22PostStirProbe
  AssertEqual (⊂12 26) (⊂⍴befund) (⊂'Alle zwölf Nachrührrunden liegen mit ihren Rechenwerten und Ordnungen vor')
  ⎕←'DISCOVERY11: 62 HISTORISCHE ABWEICHUNGEN UND RICHTIGE AKTIVE AUSGABE'
∇
