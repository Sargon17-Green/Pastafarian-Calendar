⍝ Die Probe gibt die tatsächlich gelesenen Kennungen in der Reihenfolge der Prüfungen zurück.
⍝ Die ersten 720 Zeilen bilden genau einen Umlauf, die folgenden 18 prüfen seine Grenzen.

∇ z←Stage17OrderProbe;rang;ist;ref;vorher;stellen;pos;gross;werte;k;fest;i;wert
  z←738 6⍴0
  :For rang :In ⍳720
      ist←MonsterOrderFromValue rang
      ref←BowlOrderFromDrop rang
      AssertEqual (⊂,6) (⊂⍴ist) (⊂'Die aktive Anordnung enthält sechs Kennungen')
      AssertEqual (⊂1 2 3 4 5 6) (⊂ist[⍋ist]) (⊂'Die aktive Anordnung enthält jede Kennung genau einmal')
      AssertEqual (⊂ref) (⊂ist) (⊂'Der aktive Rang stimmt mit der unabhängigen Referenz überein')
      :If rang>1
          AssertTrue (⊂~vorher≡ist) (⊂'Die aktive Anordnung wechselt bei jedem Schritt')
          stellen←(vorher≠ist)/⍳6
          pos←stellen[1]
          AssertTrue (⊂vorher[pos]<ist[pos]) (⊂'Die erste abweichende Kennung wächst im aktiven Weg')
      :EndIf
      z[rang;]←ist
      vorher←ist
  :EndFor
  AssertEqual (⊂1 2 3 4 5 6) (⊂z[1;]) (⊂'Der erste Tropfen öffnet die erste Folge')
  AssertEqual (⊂6 5 4 3 2 1) (⊂z[720;]) (⊂'Der letzte Tropfen öffnet die letzte Folge')
  gross←170141183460469231731687303715884105727x
  werte←0x ¯1x ¯720x 721x 1440x 1441x
  :For k :In 1x ¯1x 720x ¯720x
      werte←werte,((k×gross)+¯1x 0x 1x)
  :EndFor
  AssertEqual (⊂,18) (⊂⍴werte) (⊂'Alle 18 zusätzlichen Tropfenwerte liegen vor')
  ⍝ Je drei feste Folgen für die kleinen Randfälle und die Nachbarn von M, −M, 720M und −720M.
  fest←6 5 4 3 2 1  6 5 4 3 1 2  6 5 4 3 2 1
  fest←fest,1 2 3 4 5 6  6 5 4 3 2 1  1 2 3 4 5 6
  fest←fest,2 1 3 6 5 4  2 1 4 3 5 6  2 1 4 3 6 5
  fest←fest,5 6 3 2 4 1  5 6 3 4 1 2  5 6 3 4 2 1
  fest←fest,6 5 4 3 1 2  6 5 4 3 2 1  1 2 3 4 5 6
  fest←fest,6 5 4 3 1 2  6 5 4 3 2 1  1 2 3 4 5 6
  AssertEqual (⊂,108) (⊂⍴fest) (⊂'Jeder Zusatzfall hat sechs feste Sollkennungen')
  fest←18 6⍴fest
  :For i :In ⍳18
      wert←werte[i]
      ist←MonsterOrderFromValue wert
      ref←BowlOrderFromDrop wert
      AssertEqual (⊂fest[i;]) (⊂ref) (⊂'Die Referenz erfüllt die feste Vorgabe')
      AssertEqual (⊂fest[i;]) (⊂ist) (⊂'Der Flicken erfüllt die feste Vorgabe auch über Umlaufgrenzen hinweg')
      z[720+i;]←ist
  :EndFor
  z←,z
∇

∇ RunStage17Tests;folgen
  RunStage16Tests
  folgen←Stage17OrderProbe
  AssertEqual (⊂,4428) (⊂⍴folgen) (⊂'Für 738 Tropfenwerte liegen je sechs geprüfte Kennungen vor')
  ⎕←'PATCH08: ALLE 720 ANORDNUNGEN UND 18 ZUSAETZLICHE GRENZFAELLE BESTANDEN'
∇
