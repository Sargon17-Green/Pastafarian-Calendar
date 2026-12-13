⍝ Stufe 22. Die erste Runde erhält die Schüsseln und die Reihenfolge von Tropfen 46.
⍝ Die alte Küche benutzt dasselbe Ordnungsfeld für die Nachrührrunden und für die Ausgabe.
∇ z←runde LegacyPostStirStep stand;schalen;ordnung;alt;rawSum;sumThatActuallyGotSaved;rang;postOrder;pending;pos;id;links;rechts;s
  schalen←⊃stand[1]
  ordnung←⊃stand[2]
  alt←schalen[⍳6]
  ⍝ A1. Erst nach dem Zuschlag wird einmal gespeichert. Dieser Wert bestimmt Rang und Mischungen.
  rawSum←alt[1]+alt[2]+alt[3]+alt[4]+alt[5]+alt[6]
  sumThatActuallyGotSaved←SavePatch (rawSum+(149×runde))
  rang←1x+(720x|(sumThatActuallyGotSaved-1x))
  postOrder←OldPermutationUnrank0 (rang-1x)
  ordnung←postOrder
  pending←schalen[⍳6]
  :For pos :In ⍳6
      id←ordnung[pos]
      links←ordnung[1+6|(pos-2)]
      rechts←ordnung[1+6|pos]
      s←alt[id]+(3×alt[links])+(5×alt[rechts])+sumThatActuallyGotSaved+runde+(pos×pos)
      pending[id]←SavePatch ((s×s)+(7×alt[links]×alt[rechts]))
  :EndFor
  schalen←pending
  ⍝ Die ersten beiden Felder bilden den Folgezustand. Danach folgen die Rechenwerte der Runde.
  z←(⊂schalen),(⊂ordnung),(⊂sumThatActuallyGotSaved),(⊂rang),(⊂postOrder)
∇

∇ z←LegacyPostStir12 anfang;stand;runde;schritt
  stand←anfang
  :For runde :In ⍳12
      schritt←runde LegacyPostStirStep stand
      stand←schritt[1 2]
  :EndFor
  z←stand
∇

⍝ PATCH11. Der alte Rundenschritt ersetzt sein Ordnungsfeld und bleibt für die Berechnung erhalten.
⍝ Die Ausgabe braucht dagegen die Reihenfolge von Tropfen 46. Vor dem Nachrühren wird sie
⍝ einmal in ihrer ursprünglichen Reihenfolge kopiert. Danach nimmt jede Ausgabe ihre Reihenfolge aus dieser Sicherung.
∇ z←PostStirWithOrderLatch anfang;ordnung;orderAt46Latch;stand;spur;runde;schritt;postStirOrderDiagnostic;ausgabe
  ordnung←⊃anfang[2]
  orderAt46Latch←ordnung[⍳6]
  stand←anfang
  spur←12 20⍴0x
  :For runde :In ⍳12
      schritt←runde LegacyPostStirStep stand
      stand←schritt[1 2]
      postStirOrderDiagnostic←⊃schritt[5]
      ausgabe←(⊂⊃stand[1]),(⊂orderAt46Latch)
      spur[runde;]←(⊃schritt[3]),(⊃schritt[4]),postStirOrderDiagnostic,(⊃ausgabe[1]),(⊃ausgabe[2])
  :EndFor
  z←ausgabe,⊂spur
∇

∇ z←MonsterPostStir12 anfang;ergebnis
  ergebnis←PostStirWithOrderLatch anfang
  z←ergebnis[1 2]
∇
