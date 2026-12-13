⍝ PATCH04: Einzelübergänge aus Referenzzeilen und eine getrennte Kette des echten Altwegs.

∇ RunStage09Tests;i;eingabe;sicherung;ergebnis;historisch;abweichungen;faelle
  RunStage08Tests
  historisch←17x 29x 43x 71x 101x
  abweichungen←0
  faelle←0
  :For i :In 1+⍳45
      eingabe←STONES[i-1;]
      sicherung←eingabe[⍳5]
      ergebnis←i StonePatch eingabe
      AssertEqual (⊂sicherung) (⊂eingabe) (⊂'Der Flicken lässt die Eingabe unverändert')
      AssertEqual (⊂STONES[i;]) (⊂ergebnis) (⊂'Der Einzelübergang liefert die fünf erwarteten Steine')
      historisch←i MutateStonesWrong historisch
      abweichungen←abweichungen+(+/historisch≠STONES[i;])
      faelle←faelle+1
  :EndFor
  AssertEqual (⊂45) (⊂faelle) (⊂'Alle 45 Einzelübergänge wurden geprüft')
  AssertEqual (⊂224) (⊂abweichungen) (⊂'Die alte Kette reproduziert die 224 belegten Abweichungen')
  ⎕←'PATCH04: 45 EINZELUEBERGAENGE UND HISTORISCHE KETTE BESTANDEN'
∇
