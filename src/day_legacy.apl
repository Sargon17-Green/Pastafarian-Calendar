⍝ Stufe 4: Die alte Tageszählung verdoppelt nur den Abstand zum Gründungstag.
⍝ Die exakte Konstante gehört zum Produktionsweg. Die testinterne Referenz bleibt getrennt.

∇ z←OldDayTag tag;grund
  tag←MonsterExactDay tag
  grund←¯15055671x
  z←2x×(|tag-grund)
∇

∇ z←MonsterDayTag tag
  z←OldDayTag tag
∇
