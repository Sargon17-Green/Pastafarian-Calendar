⍝ Stufe 10: Die alte Koeffiziententabelle beginnt mit der fernsten verborgenen Position.

∇ z←CoeffForHidden k;rueckwaerts
  rueckwaerts←7 4⍴15 22 30 32  13 19 26 28  11 16 22 24  9 13 18 20  7 10 14 16  5 7 10 12  3 4 6 8
  z←rueckwaerts[8-k;]
∇

⍝ Der alte Platzhalter steht vor den sieben Steinarten. Bei Indexursprung eins liegt Mahlgang g auf g+1.
∇ z←HiddenStoneKind g;seltsam
  seltsam←(⊂'dummy'),1 2 3 4 5 1 2
  z←⊃seltsam[g+1]
∇

∇ z←counts BuildHiddenWithBackwardStorage stones;speicher;k;a;b;c;d;x;art;g;vorher
  speicher←7⍴0x
  :For k :In ⍳7
      (a b c d)←CoeffForHidden k
      x←counts[1]+(a×counts[2])+(b×counts[3])+(c×counts[4])+(d×counts[5])
      :For art :In ⍳5
          x←x+stones[k;art]
      :EndFor
      x←SavePatch x
      g←1
      :While g≤7
          vorher←x
          art←HiddenStoneKind g
          x←SavePatch ((vorher×vorher)+(3×vorher)+stones[k;art]+g)
          g←g+1
      :EndWhile
      speicher[8-k]←x
  :EndFor
  z←speicher
∇

⍝ Der alte Leser behandelt die verlangte Nähe unmittelbar als Speicherplatz.
∇ z←speicher OldHiddenDirect k
  z←speicher[k]
∇

⍝ Stufe 11: Der Direktleser verwechselt Nähe und Platz. Zur Kompatibilität bleibt die Ablage erhalten.
⍝ Der Schreiber legt den Wert für k auf Platz 8−k. Der Leser greift auf genau diesen Platz zu.
∇ z←speicher HiddenByNearness k
  z←speicher[8-k]
∇

∇ z←speicher MonsterHidden k
  z←speicher HiddenByNearness k
∇
