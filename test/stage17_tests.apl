⍝ Die Probe gibt die tatsächlich gelesenen Kennungen in der Reihenfolge der Prüfungen zurück.
⍝ Die ersten 720 Zeilen bilden genau einen Umlauf, die folgenden 18 prüfen seine Grenzen.

∇ z←Stage17OrderProbe;rang;ist;ref;vorher;stellen;pos;gross;werte;k;fest;i;wert
  Testspur19Ort←17005
  z←738 6⍴0
  :For rang :In ⍳720
      Testspur19Index←rang
      Testspur19Ort←17007
      ist←MonsterOrderFromValue rang
      Testspur19Ort←17008
      ref←BowlOrderFromDrop rang
      Testspur19Ort←17009
      AssertEqual (⊂,6) (⊂⍴ist) (⊂'Die aktive Anordnung enthält sechs Kennungen')
      Testspur19Ort←17010
      AssertEqual (⊂1 2 3 4 5 6) (⊂ist[⍋ist]) (⊂'Die aktive Anordnung enthält jede Kennung genau einmal')
      Testspur19Ort←17011
      AssertEqual (⊂ref) (⊂ist) (⊂'Der aktive Rang stimmt mit der unabhängigen Referenz überein')
      :If rang>1
          Testspur19Ort←17013
          AssertTrue (⊂~vorher≡ist) (⊂'Die aktive Anordnung wechselt bei jedem Schritt')
          Testspur19Ort←17014
          stellen←(vorher≠ist)/⍳6
          Testspur19Ort←17015
          pos←stellen[1]
          Testspur19Ort←17016
          AssertTrue (⊂vorher[pos]<ist[pos]) (⊂'Die erste abweichende Kennung wächst im aktiven Weg')
      :EndIf
      Testspur19Ort←17018
      z[rang;]←ist
      Testspur19Ort←17019
      vorher←ist
  :EndFor
  Testspur19Ort←17021
  AssertEqual (⊂1 2 3 4 5 6) (⊂z[1;]) (⊂'Der erste Tropfen öffnet die erste Folge')
  Testspur19Ort←17022
  AssertEqual (⊂6 5 4 3 2 1) (⊂z[720;]) (⊂'Der letzte Tropfen öffnet die letzte Folge')
  Testspur19Ort←17023
  gross←170141183460469231731687303715884105727x
  Testspur19Ort←17024
  werte←0x ¯1x ¯720x 721x 1440x 1441x
  :For k :In 1x ¯1x 720x ¯720x
      Testspur19Index←k
      Testspur19Ort←17026
      werte←werte,((k×gross)+¯1x 0x 1x)
  :EndFor
  Testspur19Ort←17028
  AssertEqual (⊂,18) (⊂⍴werte) (⊂'Alle 18 zusätzlichen Tropfenwerte liegen vor')
  ⍝ Je drei feste Folgen für die kleinen Randfälle und die Nachbarn von M, −M, 720M und −720M.
  Testspur19Ort←17030
  fest←6 5 4 3 2 1  6 5 4 3 1 2  6 5 4 3 2 1
  Testspur19Ort←17031
  fest←fest,1 2 3 4 5 6  6 5 4 3 2 1  1 2 3 4 5 6
  Testspur19Ort←17032
  fest←fest,2 1 3 6 5 4  2 1 4 3 5 6  2 1 4 3 6 5
  Testspur19Ort←17033
  fest←fest,5 6 3 2 4 1  5 6 3 4 1 2  5 6 3 4 2 1
  Testspur19Ort←17034
  fest←fest,6 5 4 3 1 2  6 5 4 3 2 1  1 2 3 4 5 6
  Testspur19Ort←17035
  fest←fest,6 5 4 3 1 2  6 5 4 3 2 1  1 2 3 4 5 6
  Testspur19Ort←17036
  AssertEqual (⊂,108) (⊂⍴fest) (⊂'Jeder Zusatzfall hat sechs feste Sollkennungen')
  Testspur19Ort←17037
  fest←18 6⍴fest
  :For i :In ⍳18
      Testspur19Index←i
      Testspur19Ort←17039
      wert←werte[i]
      Testspur19Ort←17040
      ist←MonsterOrderFromValue wert
      Testspur19Ort←17041
      ref←BowlOrderFromDrop wert
      Testspur19Ort←17042
      AssertEqual (⊂fest[i;]) (⊂ref) (⊂'Die Referenz erfüllt die feste Vorgabe')
      Testspur19Ort←17043
      AssertEqual (⊂fest[i;]) (⊂ist) (⊂'Der Flicken erfüllt die feste Vorgabe auch über Umlaufgrenzen hinweg')
      Testspur19Ort←17044
      z[720+i;]←ist
  :EndFor
  Testspur19Ort←17046
  z←,z
∇

∇ RunStage17Tests;folgen
  Testspur19Ort←17050
  RunStage16Tests
  Testspur19Ort←17051
  folgen←Stage17OrderProbe
  Testspur19Ort←17052
  AssertEqual (⊂,4428) (⊂⍴folgen) (⊂'Für 738 Tropfenwerte liegen je sechs geprüfte Kennungen vor')
  Testspur19Ort←17053
  ⎕←'PATCH08: ALLE 720 ANORDNUNGEN UND 18 ZUSAETZLICHE GRENZFAELLE BESTANDEN'
∇
