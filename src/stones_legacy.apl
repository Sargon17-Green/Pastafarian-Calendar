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

⍝ Stufe 9: Der alte Aufruf liest bereits ersetzte Steine. Zur Kompatibilität läuft er auf einer eigenen Kopie.
⍝ Alle fünf Ersatzwerte stammen aus derselben gesicherten Zeile. Damit entspricht das Ergebnis der gemeinsamen Aktualisierung.
∇ z←i StonePatch s;alt;kopie;ausschuss
  alt←s[⍳5]
  kopie←s[⍳5]
  ausschuss←i MutateStonesWrong kopie
  ausschuss[1]←SavePatch (alt[1]×alt[1])+(3×alt[2])+i
  ausschuss[2]←SavePatch (alt[2]×alt[2])+(5×alt[3])+alt[1]
  ausschuss[3]←SavePatch (alt[3]×alt[3])+(7×alt[4])+alt[2]
  ausschuss[4]←SavePatch (alt[4]×alt[4])+(11×alt[5])+alt[3]
  ausschuss[5]←SavePatch (alt[5]×alt[5])+(13×alt[1])+alt[4]
  z←ausschuss
∇

∇ z←GetStoneTableThroughLegacyBuilder;s;tabelle;i
  s←17x 29x 43x 71x 101x
  tabelle←46 5⍴0x
  tabelle[1;]←s
  i←2
  :While i≤46
      s←i StonePatch s
      tabelle[i;]←s
      i←i+1
  :EndWhile
  z←tabelle
∇
