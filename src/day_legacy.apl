⍝ Stufe 4: Die alte Tageszählung verdoppelt nur den Abstand zum Gründungstag.
⍝ Die exakte Konstante gehört zum Produktionsweg. Die testinterne Referenz bleibt getrennt.

∇ z←OldDayTag tag;grund
  tag←MonsterExactDay tag
  grund←¯15055671x
  z←2x×(|tag-grund)
∇

⍝ Stufe 5: Der alte Aufruf bleibt erhalten, damit die fehlende Unterscheidung prüfbar bleibt.
⍝ Vor dem Gründungstag stimmt die gerade Zahl. Ab diesem Tag fehlt genau eins.
∇ z←DayTagWithFoundationScar tag;n;grund
  n←OldDayTag tag
  grund←¯15055671x
  :If tag≥grund
      n←n+1x
  :EndIf
  ⍝ Der zweite Schutz bleibt vom historischen Fehler am Gründungstag erhalten.
  :If (tag=grund)∧(n≠1)
      n←1x
  :EndIf
  z←n
∇

∇ z←MonsterDayTag tag
  z←DayTagWithFoundationScar tag
∇
