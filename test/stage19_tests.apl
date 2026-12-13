⍝ PATCH09. Die Spalten entsprechen der historischen Probe. Jede Anordnung beginnt von vorn.
∇ z←Stage19PourProbe;grund;schalen;steine;d;wert;ordnung;daten;kopie;zuordnung;zugriff;j;ist;soll;vorgabe
  Testspur19Ort←19003
  grund←¯15055671x
  Testspur19Ort←19004
  schalen←InitialBowlsThroughOldFactory (grund PatchedCounts grund)
  Testspur19Ort←19005
  steine←GetStoneTableThroughLegacyBuilder
  Testspur19Ort←19006
  AssertEqual (⊂InitialBowls (grund WorkCounts grund)) (⊂schalen) (⊂'Die sechs Anfangsinhalte stimmen')
  Testspur19Ort←19007
  AssertEqual (⊂STONES) (⊂steine) (⊂'Alle Steinzeilen stimmen')
  Testspur19Ort←19008
  z←720 18⍴0x
  :For d :In ⍳720
      Testspur19Index←d
      Testspur19Ort←19010
      wert←d×1x
      Testspur19Ort←19011
      ordnung←MonsterOrderFromValue wert
      Testspur19Ort←19012
      daten←(⊂wert),(⊂steine),(⊂schalen),(⊂ordnung)
      Testspur19Ort←19013
      kopie←(⊂wert),(⊂steine[⍳46;]),(⊂schalen[⍳6]),(⊂ordnung[⍳6])
      Testspur19Ort←19014
      zuordnung←InstallOrderAliases ordnung
      Testspur19Ort←19015
      AssertEqual (⊂BowlOrderFromDrop wert) (⊂zuordnung) (⊂'Jede Zuordnung übernimmt die sechs aktuellen Kennungen')
      Testspur19Ort←19016
      zugriff←(⊂schalen),(⊂zuordnung)
      :For j :In ⍳6
          Testspur19Ort←19018
          AssertEqual (⊂schalen[ordnung[j]]) (⊂zugriff BowlByLegacyPosition j) (⊂'Die alte Positionsnummer liest die richtige Schüssel')
      :EndFor
      Testspur19Ort←19020
      ist←1 MonsterPours daten
      Testspur19Ort←19021
      soll←1 Stage18ReferencePours daten
      Testspur19Ort←19022
      vorgabe←(wert×wert)+(17x 29x 43x×schalen[3↑ordnung])+3x 5x 7x
      Testspur19Ort←19023
      AssertEqual (⊂vorgabe) (⊂3↑ist) (⊂'Alle drei Einschenkungen folgen den Positionen')
      Testspur19Ort←19024
      AssertEqual (⊂0 0 0) (⊂3↓ist) (⊂'An den Positionen vier bis sechs wird nichts eingeschenkt')
      Testspur19Ort←19025
      AssertEqual (⊂soll) (⊂ist) (⊂'Alle sechs Mengen stimmen mit der unabhängigen Referenz überein')
      Testspur19Ort←19026
      AssertEqual (⊂,4) (⊂⍴daten) (⊂'Die Eingabe enthält weiterhin vier Felder')
      Testspur19Ort←19027
      AssertEqual (⊂⍴kopie) (⊂⍴daten) (⊂'Die Form entspricht der Sicherung')
      :For j :In ⍳4
          Testspur19Ort←19029
          ⍝ Grenzfehler 18090. Genau dasselbe Feld unmittelbar prüfen, ohne erneute Verpackung.
          :If ~(kopie[j]≡daten[j])
              ⎕ERROR 'Jedes Eingabefeld bleibt unverändert'
          :EndIf
      :EndFor
      Testspur19Ort←19031
      z[d;]←ordnung,ist,soll
  :EndFor
∇

⍝ Für jeden der 46 echten Tropfen wird die zugehörige Steinzeile verwendet.
⍝ Wir prüfen nur das Einschenken. Jede Zeile beginnt mit denselben sechs Anfangsinhalten.
∇ z←Stage19VisiblePourProbe;grund;werte;steine;ablage;paket;tropfen;ref;verborgen;folge;schalen;i;wert;ordnung;daten;kopie;ist;soll;j
  Testspur19Ort←19038
  grund←¯15055671x
  Testspur19Ort←19039
  werte←grund PatchedCounts grund
  Testspur19Ort←19040
  steine←GetStoneTableThroughLegacyBuilder
  Testspur19Ort←19041
  ablage←werte BuildHiddenWithBackwardStorage steine
  Testspur19Ort←19042
  paket←(⊂steine),(⊂ablage)
  Testspur19Ort←19043
  tropfen←werte MonsterVisible paket
  Testspur19Ort←19044
  ref←grund WorkCounts grund
  Testspur19Ort←19045
  verborgen←BuildHidden ref
  Testspur19Ort←19046
  folge←ref BuildVisible verborgen
  Testspur19Ort←19047
  AssertEqual (⊂,46) (⊂⍴tropfen) (⊂'Der Produktionsweg liefert 46 Tropfen')
  Testspur19Ort←19048
  AssertEqual (⊂folge) (⊂tropfen) (⊂'Jeder Tropfen stimmt mit der Referenz überein')
  Testspur19Ort←19049
  schalen←InitialBowlsThroughOldFactory werte
  Testspur19Ort←19050
  AssertEqual (⊂InitialBowls ref) (⊂schalen) (⊂'Die erste Füllung entspricht der Referenz')
  Testspur19Ort←19051
  z←46 19⍴0x
  :For i :In ⍳46
      Testspur19Index←i
      Testspur19Ort←19053
      wert←tropfen[i]
      Testspur19Ort←19054
      ordnung←MonsterOrderFromValue wert
      Testspur19Ort←19055
      AssertEqual (⊂BowlOrderFromDrop folge[i]) (⊂ordnung) (⊂'Die Schüsselreihenfolge gehört zum aktuellen Tropfen')
      Testspur19Ort←19056
      daten←(⊂wert),(⊂steine),(⊂schalen),(⊂ordnung)
      Testspur19Ort←19057
      kopie←(⊂wert),(⊂steine[⍳46;]),(⊂schalen[⍳6]),(⊂ordnung[⍳6])
      Testspur19Ort←19058
      ist←i MonsterPours daten
      Testspur19Ort←19059
      soll←i Stage18ReferencePours daten
      Testspur19Ort←19060
      AssertEqual (⊂soll) (⊂ist) (⊂'Die Mengen stimmen auch bei wechselnder Steinzeile')
      Testspur19Ort←19061
      AssertEqual (⊂0 0 0) (⊂3↓ist) (⊂'Auch beim echten Tropfen bleiben die hinteren Positionen leer')
      Testspur19Ort←19062
      i Stage18PourRegression daten
      Testspur19Ort←19063
      AssertEqual (⊂,4) (⊂⍴daten) (⊂'Der Tropfen behält sein vierteiliges Paket')
      Testspur19Ort←19064
      AssertEqual (⊂⍴kopie) (⊂⍴daten) (⊂'Die Form entspricht der Sicherung')
      :For j :In ⍳4
          Testspur19Ort←19066
          ⍝ Grenzfehler 18090. Genau dasselbe Feld unmittelbar prüfen, ohne erneute Verpackung.
          :If ~(kopie[j]≡daten[j])
              ⎕ERROR 'Der Aufruf erhält jedes Eingabefeld'
          :EndIf
      :EndFor
      Testspur19Ort←19068
      z[i;]←wert,ordnung,ist,soll
  :EndFor
  Testspur19Ort←19070
  AssertEqual (⊂folge[46]) (⊂z[46;1]) (⊂'Die letzte Zeile belegt den Wert von Tropfen 46')
  Testspur19Ort←19071
  AssertEqual (⊂folge) (⊂tropfen) (⊂'Die Tropfenfolge blieb unverändert')
  Testspur19Ort←19072
  AssertEqual (⊂InitialBowls ref) (⊂schalen) (⊂'Die Anfangsschüsseln blieben unverändert')
  Testspur19Ort←19073
  AssertEqual (⊂STONES) (⊂steine) (⊂'Die Steintabelle blieb unverändert')
∇

∇ RunStage19Tests;anordnungen;tropfen
  ⍝ Testspur19 erfasst nur den letzten betretenen Prüfpunkt und die laufende Zeile.
  Testspur19Index←0
  Testspur19Ort←19077
  RunStage18Tests
  Testspur19Ort←19078
  anordnungen←Stage19PourProbe
  Testspur19Ort←19079
  AssertEqual (⊂720 18) (⊂⍴anordnungen) (⊂'Alle 720 aktiven Anordnungen liegen mit beiden Mengenfolgen vor')
  Testspur19Ort←19080
  tropfen←Stage19VisiblePourProbe
  Testspur19Ort←19081
  AssertEqual (⊂46 19) (⊂⍴tropfen) (⊂'Für jeden der 46 Tropfen liegen Wert, Anordnung und beide Mengenfolgen vor')
  Testspur19Ort←19082
  ⎕←'PATCH09: ALLE 720 ANORDNUNGEN UND 46 TROPFEN MIT IHREN STEINZEILEN BESTANDEN'
∇
