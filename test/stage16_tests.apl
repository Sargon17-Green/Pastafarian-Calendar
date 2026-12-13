⍝ Stufe 16: Die Gleichheitsprüfung verwendet die unveränderte testinterne Referenz.
∇ Stage16OrderRegression wert;soll;ist
  Testspur19Ort←16003
  soll←BowlOrderFromDrop wert
  Testspur19Ort←16004
  ist←MonsterOrderFromValue wert
  :If ~soll≡ist
      Testspur19Ort←16006
      ⎕ERROR 'DISCOVERY08_REIHENFOLGE_DIVERGENZ'
  :EndIf
∇

⍝ Erst die 720 gültigen Altränge, dann die 720 einbasierten Tropfenwerte.
⍝ 1 = richtige Folge, 2 = nächste Folge, 0 = bestätigter Bereichsfehler.
∇ z←Stage16OrderProbe;rang;ref;alt;vorher;damals;stellen;pos;direkt;fehler
  Testspur19Ort←16013
  z←1440⍴¯1
  :For rang :In ⍳720
      Testspur19Index←rang
      Testspur19Ort←16015
      ref←BowlOrderFromDrop rang
      Testspur19Ort←16016
      alt←OldPermutationUnrank0 (rang-1)
      Testspur19Ort←16017
      AssertEqual (⊂,6) (⊂⍴ref) (⊂'Die Referenz liefert einen Vektor mit sechs Kennungen')
      Testspur19Ort←16018
      AssertEqual (⊂1 2 3 4 5 6) (⊂ref[⍋ref]) (⊂'Jede Kennung steht genau einmal in der Anordnung')
      Testspur19Ort←16019
      AssertEqual (⊂ref) (⊂alt) (⊂'Der alte Entpacker liefert für seinen eigenen Rang die korrekte Folge')
      Testspur19Ort←16020
      z[rang]←alt≡ref
      :If rang>1
          Testspur19Ort←16022
          AssertTrue (⊂~vorher≡ref) (⊂'Benachbarte Folgen sind verschieden')
          Testspur19Ort←16023
          stellen←(vorher≠ref)/⍳6
          Testspur19Ort←16024
          pos←stellen[1]
          Testspur19Ort←16025
          AssertTrue (⊂vorher[pos]<ref[pos]) (⊂'Die erste abweichende Kennung wächst lexikografisch')
          Testspur19Ort←16026
          AssertEqual (⊂ref) (⊂damals) (⊂'Der vorige Aufruf lieferte bereits die unmittelbar nächste Folge')
          Testspur19Ort←16027
          z[720+(rang-1)]←2×damals≡ref
      :EndIf
      :If rang<720
          Testspur19Ort←16030
          damals←OldOrderFromValue rang
          Testspur19Ort←16031
          AssertTrue (⊂~ref≡damals) (⊂'Der historische Aufruf weicht von der verlangten Folge ab')
      :Else
          Testspur19Ort←16033
          direkt←⎕EC 'OldPermutationUnrank0 720x'
          Testspur19Ort←16034
          fehler←⎕EC 'OldOrderFromValue 720x'
          Testspur19Ort←16035
          AssertEqual (⊂0) (⊂direkt[1]) (⊂'Rang 720 liegt außerhalb des alten Bereichs')
          Testspur19Ort←16036
          AssertEqual (⊂direkt[1]) (⊂fehler[1]) (⊂'Beim Tropfenwert 720 scheitert auch der historische Aufruf')
          Testspur19Ort←16037
          AssertEqual (⊂direkt[2]) (⊂fehler[2]) (⊂'Der Fehlertyp stimmt mit der direkten Bereichsverletzung überein')
          Testspur19Ort←16038
          z[1440]←⊃fehler[1]
      :EndIf
      Testspur19Ort←16040
      vorher←ref
  :EndFor
∇

∇ RunStage16Tests;befund;ec
  Testspur19Ort←16045
  RunStage15Tests
  Testspur19Ort←16046
  AssertEqual (⊂1 2 3 4 5 6) (⊂OldPermutationUnrank0 0x) (⊂'Der alte Rang null eröffnet die lexikografische Folge')
  Testspur19Ort←16047
  AssertEqual (⊂6 5 4 3 2 1) (⊂OldPermutationUnrank0 719x) (⊂'Der alte Rang 719 schließt die Folge ab')
  Testspur19Ort←16048
  AssertEqual (⊂1 2 3 4 6 5) (⊂OldOrderFromValue 1x) (⊂'Der Tropfenwert eins führt bereits zur zweiten Folge')
  Testspur19Ort←16049
  AssertEqual (⊂1 2 3 4 6 5) (⊂OldOrderFromValue 721x) (⊂'Nach einem Umlauf wiederholt sich die Verschiebung')
  Testspur19Ort←16050
  AssertEqual (⊂6 5 4 3 2 1) (⊂BowlOrderFromDrop 1440x) (⊂'Das zweite Vielfache von 720 verlangt die letzte Folge')
  Testspur19Ort←16051
  ec←⎕EC 'OldPermutationUnrank0 ¯1x'
  Testspur19Ort←16052
  AssertEqual (⊂0) (⊂ec[1]) (⊂'Ein negativer Altrang wird abgewiesen')
  Testspur19Ort←16053
  ec←⎕EC 'OldOrderFromValue 1440x'
  Testspur19Ort←16054
  AssertEqual (⊂0) (⊂ec[1]) (⊂'Auch das zweite Vielfache erreicht den ungültigen Altrang 720')
  Testspur19Ort←16055
  befund←Stage16OrderProbe
  Testspur19Ort←16056
  AssertEqual (⊂(720⍴1)) (⊂(720↑befund)) (⊂'Alle 720 Altränge wurden unabhängig bestätigt')
  Testspur19Ort←16057
  AssertEqual (⊂((719⍴2),0)) (⊂(720↓befund)) (⊂'719 Verschiebungen und der Fehler am oberen Rand wurden bestätigt')
  Testspur19Ort←16058
  Stage16OrderRegression 1x
  Testspur19Ort←16059
  Stage16OrderRegression 719x
  Testspur19Ort←16060
  Stage16OrderRegression 720x
  Testspur19Ort←16061
  ⎕←'DISCOVERY08: ALTWEG BELEGT UND DREI AKTIVE GRENZFAELLE BESTANDEN'
∇
