⍝ PATCH09. Die Spalten entsprechen der historischen Probe. Jede Anordnung beginnt von vorn.
∇ z←Stage19PourProbe;grund;schalen;steine;d;wert;ordnung;daten;kopie;zuordnung;zugriff;j;ist;soll;vorgabe
  grund←¯15055671x
  schalen←InitialBowlsThroughOldFactory (grund PatchedCounts grund)
  steine←GetStoneTableThroughLegacyBuilder
  AssertEqual (⊂InitialBowls (grund WorkCounts grund)) (⊂schalen) (⊂'Die sechs Anfangsinhalte stimmen')
  AssertEqual (⊂STONES) (⊂steine) (⊂'Alle Steinzeilen stimmen')
  z←720 18⍴0x
  :For d :In ⍳720
      wert←d×1x
      ordnung←MonsterOrderFromValue wert
      daten←(⊂wert),(⊂steine),(⊂schalen),(⊂ordnung)
      kopie←(⊂wert),(⊂steine[⍳46;]),(⊂schalen[⍳6]),(⊂ordnung[⍳6])
      zuordnung←InstallOrderAliases ordnung
      AssertEqual (⊂BowlOrderFromDrop wert) (⊂zuordnung) (⊂'Jede Zuordnung übernimmt die sechs aktuellen Kennungen')
      zugriff←(⊂schalen),(⊂zuordnung)
      :For j :In ⍳6
          AssertEqual (⊂schalen[ordnung[j]]) (⊂zugriff BowlByLegacyPosition j) (⊂'Die alte Positionsnummer liest die richtige Schüssel')
      :EndFor
      ist←1 MonsterPours daten
      soll←1 Stage18ReferencePours daten
      vorgabe←(wert×wert)+(17x 29x 43x×schalen[3↑ordnung])+3x 5x 7x
      AssertEqual (⊂vorgabe) (⊂3↑ist) (⊂'Alle drei Einschenkungen folgen den Positionen')
      AssertEqual (⊂0 0 0) (⊂3↓ist) (⊂'An den Positionen vier bis sechs wird nichts eingeschenkt')
      AssertEqual (⊂soll) (⊂ist) (⊂'Alle sechs Mengen stimmen mit der unabhängigen Referenz überein')
      AssertEqual (⊂,4) (⊂⍴daten) (⊂'Die Eingabe enthält weiterhin vier Felder')
      AssertEqual (⊂⍴kopie) (⊂⍴daten) (⊂'Die Form entspricht der Sicherung')
      :For j :In ⍳4
          AssertEqual (⊂kopie[j]) (⊂daten[j]) (⊂'Jedes Eingabefeld bleibt unverändert')
      :EndFor
      z[d;]←ordnung,ist,soll
  :EndFor
∇

⍝ Für jeden der 46 echten Tropfen wird die zugehörige Steinzeile verwendet.
⍝ Wir prüfen nur das Einschenken. Jede Zeile beginnt mit denselben sechs Anfangsinhalten.
∇ z←Stage19VisiblePourProbe;grund;werte;steine;ablage;paket;tropfen;ref;verborgen;folge;schalen;i;wert;ordnung;daten;kopie;ist;soll;j
  grund←¯15055671x
  werte←grund PatchedCounts grund
  steine←GetStoneTableThroughLegacyBuilder
  ablage←werte BuildHiddenWithBackwardStorage steine
  paket←(⊂steine),(⊂ablage)
  tropfen←werte MonsterVisible paket
  ref←grund WorkCounts grund
  verborgen←BuildHidden ref
  folge←ref BuildVisible verborgen
  AssertEqual (⊂,46) (⊂⍴tropfen) (⊂'Der Produktionsweg liefert 46 Tropfen')
  AssertEqual (⊂folge) (⊂tropfen) (⊂'Jeder Tropfen stimmt mit der Referenz überein')
  schalen←InitialBowlsThroughOldFactory werte
  AssertEqual (⊂InitialBowls ref) (⊂schalen) (⊂'Die erste Füllung entspricht der Referenz')
  z←46 19⍴0x
  :For i :In ⍳46
      wert←tropfen[i]
      ordnung←MonsterOrderFromValue wert
      AssertEqual (⊂BowlOrderFromDrop folge[i]) (⊂ordnung) (⊂'Die Schüsselreihenfolge gehört zum aktuellen Tropfen')
      daten←(⊂wert),(⊂steine),(⊂schalen),(⊂ordnung)
      kopie←(⊂wert),(⊂steine[⍳46;]),(⊂schalen[⍳6]),(⊂ordnung[⍳6])
      ist←i MonsterPours daten
      soll←i Stage18ReferencePours daten
      AssertEqual (⊂soll) (⊂ist) (⊂'Die Mengen stimmen auch bei wechselnder Steinzeile')
      AssertEqual (⊂0 0 0) (⊂3↓ist) (⊂'Auch beim echten Tropfen bleiben die hinteren Positionen leer')
      i Stage18PourRegression daten
      AssertEqual (⊂,4) (⊂⍴daten) (⊂'Der Tropfen behält sein vierteiliges Paket')
      AssertEqual (⊂⍴kopie) (⊂⍴daten) (⊂'Die Form entspricht der Sicherung')
      :For j :In ⍳4
          AssertEqual (⊂kopie[j]) (⊂daten[j]) (⊂'Der Aufruf erhält jedes Eingabefeld')
      :EndFor
      z[i;]←wert,ordnung,ist,soll
  :EndFor
  AssertEqual (⊂folge[46]) (⊂z[46;1]) (⊂'Die letzte Zeile belegt den Wert von Tropfen 46')
  AssertEqual (⊂folge) (⊂tropfen) (⊂'Die Tropfenfolge blieb unverändert')
  AssertEqual (⊂InitialBowls ref) (⊂schalen) (⊂'Die Anfangsschüsseln blieben unverändert')
  AssertEqual (⊂STONES) (⊂steine) (⊂'Die Steintabelle blieb unverändert')
∇

∇ RunStage19Tests;anordnungen;tropfen
  RunStage18Tests
  anordnungen←Stage19PourProbe
  AssertEqual (⊂720 18) (⊂⍴anordnungen) (⊂'Alle 720 aktiven Anordnungen liegen mit beiden Mengenfolgen vor')
  tropfen←Stage19VisiblePourProbe
  AssertEqual (⊂46 19) (⊂⍴tropfen) (⊂'Für jeden der 46 Tropfen liegen Wert, Anordnung und beide Mengenfolgen vor')
  ⎕←'PATCH09: ALLE 720 ANORDNUNGEN UND 46 TROPFEN MIT IHREN STEINZEILEN BESTANDEN'
∇
