⍝ Die erste Stelle belegt die bleibende Nullzeile, die folgenden elf die echten Mahlzeilen.

∇ z←Stage15GrindProbe;tabelle;g
  tabelle←MonsterGrindTable
  z←12⍴¯1
  z[1]←(tabelle LegacyGrindRow 0)≡0 0 0 0 0
  :For g :In ⍳11
      z[g+1]←(tabelle LegacyGrindRow g)≡VISIBLE_GRINDS[g;]
  :EndFor
∇

∇ z←Stage15VisibleProbe;grund;start;ziel;steine;fall;c;t;werte;ablage;paket;sicherung;vorher;ist;ref;verborgen;soll;i;n
  grund←¯15055671x
  start←0 ¯1 1
  ziel←0 1 ¯1
  steine←GetStoneTableThroughLegacyBuilder
  z←138⍴¯1
  n←0
  :For fall :In ⍳3
      c←grund+start[fall]
      t←grund+ziel[fall]
      werte←c PatchedCounts t
      ablage←werte BuildHiddenWithBackwardStorage steine
      paket←(⊂steine),(⊂ablage)
      sicherung←(⊂steine[⍳46;]),(⊂ablage[⍳7])
      vorher←werte[⍳5]
      ist←werte MonsterVisible paket
      AssertEqual (⊂vorher) (⊂werte) (⊂'Die Arbeitswerte bleiben unverändert')
      AssertEqual (⊂sicherung) (⊂paket) (⊂'Steintabelle und verborgene Ablage bleiben unverändert')
      AssertEqual (⊂,46) (⊂⍴ist) (⊂'Die Produktion liefert 46 sichtbare Tropfen')
      ref←c WorkCounts t
      verborgen←BuildHidden ref
      soll←ref BuildVisible verborgen
      :For i :In ⍳46
          n←n+1
          z[n]←soll[i]≡ist[i]
          AssertEqual (⊂soll[i]) (⊂ist[i]) (⊂'Der sichtbare Tropfen stimmt mit dem unabhängigen Referenzwert überein')
      :EndFor
  :EndFor
  AssertEqual (⊂138) (⊂n) (⊂'Alle drei Folgen wurden vollständig verglichen')
∇

∇ RunStage15Tests;zeilen;tropfen
  RunStage14Tests
  zeilen←Stage15GrindProbe
  tropfen←Stage15VisibleProbe
  AssertEqual (⊂(12⍴1)) (⊂zeilen) (⊂'Die Nullzeile und alle elf Mahlzeilen sind korrekt')
  AssertEqual (⊂(138⍴1)) (⊂tropfen) (⊂'Alle 138 sichtbaren Tropfen stimmen überein')
  ⎕←'PATCH07: NULLZEILE, ELF MAHLZEILEN UND 138 TROPFEN BESTANDEN'
∇
