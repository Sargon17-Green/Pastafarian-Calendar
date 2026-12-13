⍝ Stufe 8: Die fünf alten Zuweisungen schreiben nacheinander in denselben lokalen Vektor.
⍝ Reihenfolge der Steine: Weizen, Gerste, Salz, Bitter, Rot.

∇ z←i MutateStonesWrong s
  s[1]←SavePatch (s[1]×s[1])+(3×s[2])+i
  s[2]←SavePatch (s[2]×s[2])+(5×s[3])+s[1]
  s[3]←SavePatch (s[3]×s[3])+(7×s[4])+s[2]
  s[4]←SavePatch (s[4]×s[4])+(11×s[5])+s[3]
  s[5]←SavePatch (s[5]×s[5])+(13×s[1])+s[4]
  z←s
∇

∇ z←GetStoneTableThroughLegacyBuilder;s;tabelle;i
  s←17x 29x 43x 71x 101x
  tabelle←46 5⍴0x
  tabelle[1;]←s
  i←2
  :While i≤46
      s←i MutateStonesWrong s
      tabelle[i;]←s
      i←i+1
  :EndWhile
  z←tabelle
∇
