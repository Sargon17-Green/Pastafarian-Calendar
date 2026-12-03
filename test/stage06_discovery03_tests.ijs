load 'src/calendar_spaghetti.ijs'
load 'test/normative_reference.ijs'

stage06Verifica=: 4 : 0
  if. -. x do.
    echo 'ESEC_STAGE06: ',y
    assert. 0
  end.
  echo 'OK_STAGE06: ',y
  1
)

stage06Ruleaza=: 3 : 0
  calculationDays=. FOUNDATION_DAY , (FOUNDATION_DAY - 2x) , (FOUNDATION_DAY + 2x) , (FOUNDATION_DAY - 4x) , (FOUNDATION_DAY + 1x)
  targetDays=. FOUNDATION_DAY , (FOUNDATION_DAY + 2x) , (FOUNDATION_DAY + 5x) , (FOUNDATION_DAY - 2x) , (FOUNDATION_DAY + 2x)
  legacyExpected=. 0x 1x 6x 4x 2x
  normativeExpected=. 1x 5x 4x 3x 2x
  expectedRed=. 1 1 1 1 0
  caseNames=. ;:'SAME_DAY_FOUNDATION CROSS_FOUNDATION AFTER_AFTER BEFORE_BEFORE ADJACENT_AFTER'
  redCount=. 0
  matchCount=. 0
  for_k. i. 5 do.
    calculationDay=. k { calculationDays
    targetDay=. k { targetDays
    legacy=. calculationDay oldDistance targetDay
    dispatched=. calculationDay dispecerDistantaVeche targetDay
    actual=. calculationDay calendarDistanceSpaghetti targetDay
    normative=. 2 { (calculationDay nr_workCounts targetDay)
    (legacy -: k { legacyExpected) stage06Verifica 'legacy value ',":k
    (dispatched -: legacy) stage06Verifica 'dispatcher preserves legacy ',":k
    (actual -: dispatched) stage06Verifica 'production adapter uses dispatcher ',":k
    (normative -: k { normativeExpected) stage06Verifica 'normative oracle ',":k
    ((actual ~: normative) -: k { expectedRed) stage06Verifica 'expected divergence classification ',":k
    (64 = 3!:0 actual) stage06Verifica 'extended integer type ',":k
    if. actual ~: normative do.
      redCount=. redCount + 1
      classification=. 'EXPECTED_RED'
    else.
      matchCount=. matchCount + 1
      classification=. 'MATCH'
    end.
    echo 'DISCOVERY03_CASE=', (> k { caseNames), ' ACTUAL=', (":actual), ' EXPECTED=', (":normative), ' CLASSIFICATION=', classification
  end.
  (redCount = 4) stage06Verifica 'exactly four expected-red divergences'
  (matchCount = 1) stage06Verifica 'exactly one matching control'
  echo 'DISCOVERY03_EXPECTED_RED_COUNT=',":redCount
  echo 'DISCOVERY03_MATCH_COUNT=',":matchCount

  tagDays=. (FOUNDATION_DAY - 4x) , (FOUNDATION_DAY - 2x) , FOUNDATION_DAY , (FOUNDATION_DAY + 1x) , (FOUNDATION_DAY + 2x) , (FOUNDATION_DAY + 5x)
  tagExpected=. 8x 4x 1x 3x 5x 11x
  for_k. i. 6 do.
    ((calendarEtichetaZiSpaghete (k { tagDays)) -: k { tagExpected) stage06Verifica 'PATCH02 tag remains GREEN ',":k
  end.

  ctxA=. (FOUNDATION_DAY - 2x) calendarDateSpaghettiBootstrap (FOUNDATION_DAY + 2x)
  ((monsterContextLegacyDistance ctxA) -: 1x) stage06Verifica 'production context stores legacy distance'
  ((monsterContextCalculationDay ctxA) -: FOUNDATION_DAY - 2x) stage06Verifica 'first invocation calculation day'
  ((monsterContextTargetDay ctxA) -: FOUNDATION_DAY + 2x) stage06Verifica 'first invocation target day'
  ((monsterContextEtichetaCalcul ctxA) -: 4x) stage06Verifica 'first invocation calculation tag'
  ((monsterContextEtichetaTinta ctxA) -: 5x) stage06Verifica 'first invocation target tag'
  ((monsterContextRestVechi ctxA) -: nr_save (FOUNDATION_DAY - 2x)) stage06Verifica 'PATCH01 SAVE remains intact'
  (MONSTER_STATUS_NOT_INTEGRATED -: monsterContextStatus ctxA) stage06Verifica 'public date remains not integrated'

  ctxB=. (FOUNDATION_DAY + 2x) calendarDateSpaghettiBootstrap (FOUNDATION_DAY + 5x)
  ((monsterContextLegacyDistance ctxB) -: 6x) stage06Verifica 'second invocation owns its distance'
  ((monsterContextCalculationDay ctxB) -: FOUNDATION_DAY + 2x) stage06Verifica 'second invocation calculation day'
  ((monsterContextTargetDay ctxB) -: FOUNDATION_DAY + 5x) stage06Verifica 'second invocation target day'
  ((monsterContextLegacyDistance ctxA) -: 1x) stage06Verifica 'first invocation state remains unchanged'

  productionText=. 1!:1 <'src/calendar_spaghetti.ijs'
  distanceText=. 1!:1 <'src/stage06_distanta_veche.ijs'
  ((+/ 'src/stage06_distanta_veche.ijs' E. productionText) > 0) stage06Verifica 'Stage06 module is loaded by production'
  ((+/ 'calendarDistanceSpaghetti' E. productionText) > 0) stage06Verifica 'production route calls distance adapter'
  ((+/ 'oldDistance' E. distanceText) > 0) stage06Verifica 'separate historical oldDistance exists'
  ((+/ 'dispecerDistantaVeche' E. distanceText) > 0) stage06Verifica 'legacy dispatcher exists'
  (0 = +/ 'normative_reference' E. productionText) stage06Verifica 'production does not load normative oracle'
  (0 = +/ 'nr_' E. distanceText) stage06Verifica 'Stage06 production module does not call test oracle'
  (0 = +/ 'patchedCounts' E. distanceText) stage06Verifica 'no Stage07 count correction'
  (0 = +/ 'chronological' E. distanceText) stage06Verifica 'no Stage07 chronological replacement'
  echo 'STAGE06_DISCOVERY03_EXPECTED_RED_COMPLETE'
  1
)
stage06Ruleaza ''
