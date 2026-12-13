⍝ Testkopie der früheren vollständigen Schleife mit der unveränderten alten Tabelle.
∇ z←i Stage14LegacyDrop daten;stand;tabelle;steine;g;paket
  stand←i VisibleDropStart daten
  tabelle←LegacyGrindTable
  steine←⊃daten[2]
  g←1
  :Repeat
      :If g=12 ⋄ :Leave ⋄ :EndIf
      paket←(⊂tabelle),(⊂steine[i;]),(⊂g)
      stand←stand ApplyLegacyGrind paket
      g←g+1
  :EndRepeat
  z←stand[1]
∇

⍝ Stufe 14: Klassifikation der zwölf Indizes von null bis elf.
⍝ 1 = erste Datenzeile, 2 = nachgewiesene Verschiebung um eine Zeile, 0 = bestätigter Zugriffsfehler.

∇ z←Stage14GrindProbe;tabelle;zeile;g;direkt;zugriff
  AssertEqual (⊂1) (⊂⎕IO) (⊂'Der Indexursprung bleibt eins')
  tabelle←LegacyGrindTable
  AssertEqual (⊂11 5) (⊂⍴tabelle) (⊂'Die alte Tabelle hat elf Zeilen und fünf Spalten')
  AssertEqual (⊂VISIBLE_GRINDS) (⊂tabelle) (⊂'Alle elf Datenzeilen stehen in der richtigen Reihenfolge')
  z←12⍴¯1
  zeile←tabelle LegacyGrindRow 0
  AssertEqual (⊂VISIBLE_GRINDS[1;]) (⊂zeile) (⊂'Der alte Index null liefert die erste Datenzeile')
  z[1]←zeile≡VISIBLE_GRINDS[1;]
  :For g :In ⍳10
      zeile←tabelle LegacyGrindRow g
      AssertTrue (⊂~zeile≡VISIBLE_GRINDS[g;]) (⊂'Die gewählte Zeile weicht von der verlangten Zeile ab')
      AssertEqual (⊂VISIBLE_GRINDS[g+1;]) (⊂zeile) (⊂'Der alte Zugriff liefert exakt die nächste Zeile')
      z[g+1]←2×zeile≡VISIBLE_GRINDS[g+1;]
  :EndFor
  direkt←⎕EC 'tabelle[12;]'
  zugriff←⎕EC 'tabelle LegacyGrindRow 11'
  AssertEqual (⊂0) (⊂direkt[1]) (⊂'Die unmittelbare Indizierung der zwölften Zeile scheitert')
  AssertEqual (⊂direkt[1]) (⊂zugriff[1]) (⊂'Der alte Zugriff scheitert ebenfalls')
  AssertEqual (⊂direkt[2]) (⊂zugriff[2]) (⊂'Der Fehlertyp entspricht der unmittelbaren Indizierung')
  z[12]←⊃zugriff[1]
∇

⍝ Für den ersten Tropfen prüfen wir den Anfang und zehn echte Mahlgänge gegen die verschobenen Referenzzeilen.
∇ z←Stage14DropProbe;grund;werte;steine;sichtbar;ablage;daten;stand;tabelle;ref;verborgen;p1;p3;p7;x;g;paket;zeile;alt;direkt;schritt;gesamt
  grund←¯15055671x
  werte←grund PatchedCounts grund
  steine←GetStoneTableThroughLegacyBuilder
  sichtbar←46⍴0x
  ablage←werte BuildHiddenWithBackwardStorage steine
  daten←(⊂werte),(⊂steine),(⊂sichtbar),(⊂ablage)
  stand←1 VisibleDropStart daten
  tabelle←LegacyGrindTable
  ref←grund WorkCounts grund
  verborgen←BuildHidden ref
  p1←verborgen[1]
  p3←verborgen[3]
  p7←verborgen[7]
  x←Save ((STONES[1;1]×ref[1])+(STONES[1;2]×ref[2])+(STONES[1;3]×ref[3])+(STONES[1;4]×ref[4])+(STONES[1;5]×ref[5])+p1+(3×p3)+(5×p7)+1)
  z←12⍴¯1
  AssertEqual (⊂x p1 p3 p7) (⊂stand) (⊂'Anfangswert und drei Rückgriffe des ersten Tropfens stimmen')
  z[1]←stand≡x p1 p3 p7
  :For g :In ⍳10
      paket←(⊂tabelle),(⊂steine[1;]),(⊂g)
      stand←stand ApplyLegacyGrind paket
      zeile←VISIBLE_GRINDS[g+1;]
      alt←x
      x←Save ((alt×alt)+(zeile[1]×alt)+(zeile[2]×p1)+(zeile[3]×p3)+(zeile[4]×p7)+STONES[1;zeile[5]])
      AssertEqual (⊂x p1 p3 p7) (⊂stand) (⊂'Der echte Mahlgang entspricht der verschobenen Referenzrechnung')
      z[g+1]←stand≡x p1 p3 p7
  :EndFor
  paket←(⊂tabelle),(⊂steine[1;]),(⊂11)
  direkt←⎕EC 'tabelle[12;]'
  schritt←⎕EC 'stand ApplyLegacyGrind paket'
  gesamt←⎕EC '1 Stage14LegacyDrop daten'
  AssertEqual (⊂0) (⊂direkt[1]) (⊂'Die zwölfte Zeile fehlt tatsächlich')
  AssertEqual (⊂direkt[1]) (⊂schritt[1]) (⊂'Der elfte Mahlgang scheitert')
  AssertEqual (⊂direkt[2]) (⊂schritt[2]) (⊂'Der elfte Mahlgang meldet denselben Fehlertyp')
  AssertEqual (⊂direkt[1]) (⊂gesamt[1]) (⊂'Der vollständige Aufruf des ersten Tropfens scheitert')
  AssertEqual (⊂direkt[2]) (⊂gesamt[2]) (⊂'Der vollständige Aufruf meldet denselben Fehlertyp')
  z[12]←⊃gesamt[1]
∇

∇ RunStage14Tests;zeilen;tropfen;tabelle;g;grund;werte;steine;ablage;sichtbar;daten;ref;verborgen;soll;ist
  RunStage13Tests
  zeilen←Stage14GrindProbe
  tropfen←Stage14DropProbe
  AssertEqual (⊂1 2 2 2 2 2 2 2 2 2 2 0) (⊂zeilen) (⊂'Alle zwölf Tabellenzugriffe sind belegt')
  AssertEqual (⊂1 1 1 1 1 1 1 1 1 1 1 0) (⊂tropfen) (⊂'Der Anfang, zehn Mahlgänge und der Fehler sind belegt')
  tabelle←MonsterGrindTable
  AssertEqual (⊂12 5) (⊂⍴tabelle) (⊂'Die aktive Tabelle enthält die Nullzeile und elf Mahlzeilen')
  AssertEqual (⊂0 0 0 0 0) (⊂tabelle LegacyGrindRow 0) (⊂'Index null ist die dauerhafte Nullzeile')
  :For g :In ⍳11
      AssertEqual (⊂VISIBLE_GRINDS[g;]) (⊂tabelle LegacyGrindRow g) (⊂'Die aktive Mahlzeile stimmt vollständig mit der Referenz überein')
  :EndFor
  grund←¯15055671x
  werte←grund PatchedCounts grund
  steine←GetStoneTableThroughLegacyBuilder
  ablage←werte BuildHiddenWithBackwardStorage steine
  sichtbar←46⍴0x
  daten←(⊂werte),(⊂steine),(⊂sichtbar),(⊂ablage)
  ref←grund WorkCounts grund
  verborgen←BuildHidden ref
  soll←ref BuildVisible verborgen
  ist←1 OneVisibleDrop daten
  AssertEqual (⊂soll[1]) (⊂ist) (⊂'Der erste sichtbare Tropfen besteht alle elf Mahlgänge')
  ⎕←'DISCOVERY07: ALTWEG BESTAETIGT, ELF MAHLZEILEN UND ERSTER TROPFEN BESTANDEN'
∇
