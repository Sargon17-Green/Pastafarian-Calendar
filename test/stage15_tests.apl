⍝ Die erste Stelle belegt die bleibende Nullzeile, die folgenden elf die echten Mahlzeilen.

∇ z←Stage15GrindProbe;tabelle;g
  Testspur19Ort←15004
  tabelle←MonsterGrindTable
  Testspur19Ort←15005
  z←12⍴¯1
  Testspur19Ort←15006
  z[1]←(tabelle LegacyGrindRow 0)≡0 0 0 0 0
  :For g :In ⍳11
      Testspur19Index←g
      Testspur19Ort←15008
      z[g+1]←(tabelle LegacyGrindRow g)≡VISIBLE_GRINDS[g;]
  :EndFor
∇

∇ z←Stage15VisibleProbe;grund;start;ziel;steine;fall;c;t;werte;ablage;paket;sicherung;vorher;ist;ref;verborgen;soll;i;n
  Testspur19Ort←15013
  grund←¯15055671x
  Testspur19Ort←15014
  start←0 ¯1 1
  Testspur19Ort←15015
  ziel←0 1 ¯1
  Testspur19Ort←15016
  steine←GetStoneTableThroughLegacyBuilder
  Testspur19Ort←15017
  z←138⍴¯1
  Testspur19Ort←15018
  n←0
  :For fall :In ⍳3
      Testspur19Index←fall
      Testspur19Ort←15020
      c←grund+start[fall]
      Testspur19Ort←15021
      t←grund+ziel[fall]
      Testspur19Ort←15022
      werte←c PatchedCounts t
      Testspur19Ort←15023
      ablage←werte BuildHiddenWithBackwardStorage steine
      Testspur19Ort←15024
      paket←(⊂steine),(⊂ablage)
      Testspur19Ort←15025
      sicherung←(⊂steine[⍳46;]),(⊂ablage[⍳7])
      Testspur19Ort←15026
      vorher←werte[⍳5]
      Testspur19Ort←15027
      ist←werte MonsterVisible paket
      Testspur19Ort←15028
      AssertEqual (⊂vorher) (⊂werte) (⊂'Die Arbeitswerte bleiben unverändert')
      Testspur19Ort←15029
      AssertEqual (⊂sicherung) (⊂paket) (⊂'Steintabelle und verborgene Ablage bleiben unverändert')
      Testspur19Ort←15030
      AssertEqual (⊂,46) (⊂⍴ist) (⊂'Die Produktion liefert 46 sichtbare Tropfen')
      Testspur19Ort←15031
      ref←c WorkCounts t
      Testspur19Ort←15032
      verborgen←BuildHidden ref
      Testspur19Ort←15033
      soll←ref BuildVisible verborgen
      :For i :In ⍳46
          Testspur19Index←i
          Testspur19Ort←15035
          n←n+1
          Testspur19Ort←15036
          z[n]←soll[i]≡ist[i]
          Testspur19Ort←15037
          AssertEqual (⊂soll[i]) (⊂ist[i]) (⊂'Der sichtbare Tropfen stimmt mit dem unabhängigen Referenzwert überein')
      :EndFor
  :EndFor
  Testspur19Ort←15040
  AssertEqual (⊂138) (⊂n) (⊂'Alle drei Folgen wurden vollständig verglichen')
∇

∇ RunStage15Tests;zeilen;tropfen
  Testspur19Ort←15044
  RunStage14Tests
  Testspur19Ort←15045
  zeilen←Stage15GrindProbe
  Testspur19Ort←15046
  tropfen←Stage15VisibleProbe
  Testspur19Ort←15047
  AssertEqual (⊂(12⍴1)) (⊂zeilen) (⊂'Die Nullzeile und alle elf Mahlzeilen sind korrekt')
  Testspur19Ort←15048
  AssertEqual (⊂(138⍴1)) (⊂tropfen) (⊂'Alle 138 sichtbaren Tropfen stimmen überein')
  Testspur19Ort←15049
  ⎕←'PATCH07: NULLZEILE, ELF MAHLZEILEN UND 138 TROPFEN BESTANDEN'
∇
