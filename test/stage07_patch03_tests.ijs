load 'src/calendar_spaghetti.ijs'
load 'test/normative_reference.ijs'

stage07Verifica=: 4 : 0
  if. -. x do.
    echo 'ESEC_STAGE07: ',y
    assert. 0
  end.
  echo 'OK_STAGE07: ',y
  1
)

stage07Ruleaza=: 3 : 0
  zile=. FOUNDATION_DAY + _3x _2x _1x 0x 1x 2x 3x
  for_i. i. 7 do.
    for_j. i. 7 do.
      c=. i { zile
      t=. j { zile
      d=. c calendarDistantaSpaghete t
      n=. 2 { c nr_workCounts t
      (d -: n) stage07Verifica 'oracle ',(":i),',',":j
      (64 = 3!:0 d) stage07Verifica 'tip extins ',(":i),',',":j
    end.
  end.
  mare=. 2x ^ 240
  c=. FOUNDATION_DAY - mare
  t=. FOUNDATION_DAY + mare
  ((c dispecerDistantaVeche t) -: 1x) stage07Verifica 'legacy traversare mare intact'
  ((c calendarDistantaSpaghete t) -: 1x+2x*mare) stage07Verifica 'traversare mare reparata'
  ((t calendarDistantaSpaghete c) -: 1x+2x*mare) stage07Verifica 'simetrie mare'
  ((c calendarDistantaSpaghete c) -: 1x) stage07Verifica 'diagonala mare'
  ((t calendarDistantaSpaghete t+1x) -: 2x) stage07Verifica 'adiacent mare'
  rat=. _15055670r1
  ((FOUNDATION_DAY calendarDistantaSpaghete rat) -: 2x) stage07Verifica 'rational intreg tinta'
  ((rat calendarDistantaSpaghete FOUNDATION_DAY) -: 2x) stage07Verifica 'rational intreg calcul'
  ((FOUNDATION_DAY calendarDistantaSpaghete FOUNDATION_DAY) -: 1x) stage07Verifica 'diagonala fundatie'
  ((FOUNDATION_DAY dispecerDistantaVeche FOUNDATION_DAY) -: 0x) stage07Verifica 'legacy diagonala'
  ((FOUNDATION_DAY dispecerDistantaVeche FOUNDATION_DAY+1x) -: 2x) stage07Verifica 'legacy adiacent'
  ctx=. c calendarDateSpaghettiBootstrap t
  ((monsterContextDistanta ctx) -: 1x+2x*mare) stage07Verifica 'context distanta'
  ((monsterContextEtichetaCalcul ctx) -: nr_dayCount c) stage07Verifica 'context eticheta calcul'
  ((monsterContextEtichetaTinta ctx) -: nr_dayCount t) stage07Verifica 'context eticheta tinta'
  (MONSTER_STATUS_NOT_INTEGRATED -: monsterContextStatus ctx) stage07Verifica 'data publica neintegrata'
  respins=. 0
  try.
    1r2 calendarDistantaSpaghete FOUNDATION_DAY
  catch.
    respins=. 1
  end.
  (respins = 1) stage07Verifica 'calcul fractionar respins'
  respins=. 0
  try.
    FOUNDATION_DAY calendarDistantaSpaghete 1r2
  catch.
    respins=. 1
  end.
  (respins = 1) stage07Verifica 'tinta fractionara respinsa'
  echo 'STAGE07_PATCH03_GREEN_COMPLETE'
  1
)
stage07Ruleaza ''
