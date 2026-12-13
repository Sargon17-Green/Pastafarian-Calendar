⍝ PATCH02: Fünf Paare im gleichen Abstand vor und nach dem Gründungstag.
⍝ Die mittleren drei Paare umfassen die Tage −1, 0 und 1. Der größte Abstand ist 10 hoch 30.

∇ RunStage05Tests;grund;abstand;gerade;ungerade;i;frueh;spaet;links;rechts;faelle
  RunStage04Tests
  grund←¯15055671x
  abstand←3x 15055670x 15055671x 15055672x 1000000000000000000000000000000x
  gerade←6x 30111340x 30111342x 30111344x 2000000000000000000000000000000x
  ungerade←7x 30111341x 30111343x 30111345x 2000000000000000000000000000001x
  faelle←0
  :For i :In ⍳5
      frueh←grund-abstand[i]
      spaet←grund+abstand[i]
      links←MonsterDayTag frueh
      rechts←MonsterDayTag spaet
      AssertEqual (⊂gerade[i]) (⊂OldDayTag frueh) (⊂'Der Altweg liefert links die gerade Tageszahl')
      AssertEqual (⊂gerade[i]) (⊂OldDayTag spaet) (⊂'Der Altweg liefert rechts dieselbe Tageszahl')
      AssertEqual (⊂gerade[i]) (⊂links) (⊂'Die frühere Tageszahl bleibt gerade')
      AssertEqual (⊂ungerade[i]) (⊂rechts) (⊂'Die spätere Tageszahl ist ungerade')
      AssertEqual (⊂1x) (⊂(rechts-links)) (⊂'Die beiden Tageszahlen unterscheiden sich um genau eins')
      Stage04DayRegression frueh
      Stage04DayRegression spaet
      faelle←faelle+2
  :EndFor
  AssertEqual (⊂10) (⊂faelle) (⊂'Alle zehn Tagesfälle wurden geprüft')
  ⎕←'PATCH02: ZEHN TAGESFAELLE BESTANDEN'
∇
