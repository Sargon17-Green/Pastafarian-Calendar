⍝ Stufe 16: Die Gleichheitsprüfung verwendet die unveränderte testinterne Referenz.
∇ Stage16OrderRegression wert;soll;ist
  soll←BowlOrderFromDrop wert
  ist←MonsterOrderFromValue wert
  :If ~soll≡ist
      ⎕ERROR 'DISCOVERY08_REIHENFOLGE_DIVERGENZ'
  :EndIf
∇

⍝ Erst die 720 gültigen Altränge, dann die 720 einbasierten Tropfenwerte.
⍝ 1 = richtige Folge, 2 = nächste Folge, 0 = bestätigter Bereichsfehler.
∇ z←Stage16OrderProbe;rang;ref;alt;vorher;aktiv;stellen;pos;direkt;fehler
  z←1440⍴¯1
  :For rang :In ⍳720
      ref←BowlOrderFromDrop rang
      alt←OldPermutationUnrank0 (rang-1)
      AssertEqual (⊂,6) (⊂⍴ref) (⊂'Die Referenz liefert einen Vektor mit sechs Kennungen')
      AssertEqual (⊂1 2 3 4 5 6) (⊂ref[⍋ref]) (⊂'Jede Kennung steht genau einmal in der Anordnung')
      AssertEqual (⊂ref) (⊂alt) (⊂'Der alte Entpacker liefert für seinen eigenen Rang die korrekte Folge')
      z[rang]←alt≡ref
      :If rang>1
          AssertTrue (⊂~vorher≡ref) (⊂'Benachbarte Folgen sind verschieden')
          stellen←(vorher≠ref)/⍳6
          pos←stellen[1]
          AssertTrue (⊂vorher[pos]<ref[pos]) (⊂'Die erste abweichende Kennung wächst lexikografisch')
          AssertEqual (⊂ref) (⊂aktiv) (⊂'Der vorige Aufruf lieferte bereits die unmittelbar nächste Folge')
          z[720+(rang-1)]←2×aktiv≡ref
      :EndIf
      :If rang<720
          aktiv←MonsterOrderFromValue rang
          AssertTrue (⊂~ref≡aktiv) (⊂'Der aktive Aufruf weicht von der verlangten Folge ab')
      :Else
          direkt←⎕EC 'OldPermutationUnrank0 720x'
          fehler←⎕EC 'MonsterOrderFromValue 720x'
          AssertEqual (⊂0) (⊂direkt[1]) (⊂'Rang 720 liegt außerhalb des alten Bereichs')
          AssertEqual (⊂direkt[1]) (⊂fehler[1]) (⊂'Beim Tropfenwert 720 scheitert auch der aktive Aufruf')
          AssertEqual (⊂direkt[2]) (⊂fehler[2]) (⊂'Der Fehlertyp stimmt mit der direkten Bereichsverletzung überein')
          z[1440]←⊃fehler[1]
      :EndIf
      vorher←ref
  :EndFor
∇

∇ RunStage16Tests;befund;ec
  RunStage15Tests
  AssertEqual (⊂1 2 3 4 5 6) (⊂OldPermutationUnrank0 0x) (⊂'Der alte Rang null eröffnet die lexikografische Folge')
  AssertEqual (⊂6 5 4 3 2 1) (⊂OldPermutationUnrank0 719x) (⊂'Der alte Rang 719 schließt die Folge ab')
  AssertEqual (⊂1 2 3 4 6 5) (⊂MonsterOrderFromValue 1x) (⊂'Der Tropfenwert eins führt bereits zur zweiten Folge')
  AssertEqual (⊂1 2 3 4 6 5) (⊂MonsterOrderFromValue 721x) (⊂'Nach einem Umlauf wiederholt sich die Verschiebung')
  AssertEqual (⊂6 5 4 3 2 1) (⊂BowlOrderFromDrop 1440x) (⊂'Das zweite Vielfache von 720 verlangt die letzte Folge')
  ec←⎕EC 'OldPermutationUnrank0 ¯1x'
  AssertEqual (⊂0) (⊂ec[1]) (⊂'Ein negativer Altrang wird abgewiesen')
  ec←⎕EC 'MonsterOrderFromValue 1440x'
  AssertEqual (⊂0) (⊂ec[1]) (⊂'Auch das zweite Vielfache erreicht den ungültigen Altrang 720')
  befund←Stage16OrderProbe
  AssertEqual (⊂(720⍴1)) (⊂(720↑befund)) (⊂'Alle 720 Altränge wurden unabhängig bestätigt')
  AssertEqual (⊂((719⍴2),0)) (⊂(720↓befund)) (⊂'719 Verschiebungen und der Fehler am oberen Rand wurden bestätigt')
  ec←⎕EC 'Stage16OrderRegression 1x'
  AssertEqual (⊂0) (⊂ec[1]) (⊂'Die Gleichheitsprüfung scheitert am ersten Tropfenwert')
  ec←⎕EC 'Stage16OrderRegression 719x'
  AssertEqual (⊂0) (⊂ec[1]) (⊂'Die Gleichheitsprüfung scheitert am letzten noch lesbaren Altrang')
  ec←⎕EC 'Stage16OrderRegression 720x'
  AssertEqual (⊂0) (⊂ec[1]) (⊂'Die Gleichheitsprüfung scheitert an der oberen Bereichsgrenze')
  ⎕←'DISCOVERY08: 720 KONTROLLEN, 719 VERSCHIEBUNGEN UND EIN BEREICHSFEHLER'
∇
