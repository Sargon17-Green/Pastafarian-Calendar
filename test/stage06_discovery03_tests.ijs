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
  offsetC=. 0x 0x _1x _2x _2x 1x 1x 0x
  offsetT=. 0x 1x 1x _1x 1x 3x _1x 2x
  martori=. 0x 2x 1x 2x 1x 4x 1x 4x
  normativ=. 1x 2x 3x 2x 4x 3x 3x 3x
  for_k. i. 8 do.
    c=. FOUNDATION_DAY + k { offsetC
    t=. FOUNDATION_DAY + k { offsetT
    v=. c dispecerDistantaVeche t
    n=. 2 { c nr_workCounts t
    ctx=. c calendarDateSpaghettiBootstrap t
    (v -: k { martori) stage06Verifica 'martor legacy ',":k
    (n -: k { normativ) stage06Verifica 'oracle si fixture ',":k
    (n -: c calendarDistantaSpaghete t) stage06Verifica 'ruta publica ',":k
    (n -: monsterContextDistanta ctx) stage06Verifica 'context distanta ',":k
    ((nr_dayCount c) -: monsterContextEtichetaCalcul ctx) stage06Verifica 'eticheta calcul ',":k
    ((nr_dayCount t) -: monsterContextEtichetaTinta ctx) stage06Verifica 'eticheta tinta ',":k
    (64 = 3!:0 v) stage06Verifica 'tip exact ',":k
    if. k e. 1 3 do.
      (v -: n) stage06Verifica 'control normativ ',":k
      echo 'GREEN_STAGE06: ',":k
    else.
      ((-. v -: n) *. n -: c calendarDistantaSpaghete t) stage06Verifica 'divergenta legacy si reparatie ',":k
      echo 'GREEN_STAGE06: ',":k
    end.
  end.
  mare=. 2x ^ 240
  c=. FOUNDATION_DAY - mare
  t=. FOUNDATION_DAY + mare
  ((c dispecerDistantaVeche t) -: 1x) stage06Verifica 'traversare foarte mare legacy'
  ((2 { c nr_workCounts t) -: 1x + 2x * mare) stage06Verifica 'traversare foarte mare normativ'
  ((t dispecerDistantaVeche c) -: 1x) stage06Verifica 'simetrie foarte mare'
  rat=. _15055670r1
  (128 = 3!:0 rat) stage06Verifica 'fixture rational'
  ((FOUNDATION_DAY calendarDistantaSpaghete rat) -: 2x) stage06Verifica 'rational intreg exact'
  ctx6=. FOUNDATION_DAY calendarDateSpaghettiBootstrap FOUNDATION_DAY
  ctx6b=. FOUNDATION_DAY calendarDateSpaghettiBootstrap FOUNDATION_DAY+2x
  ((monsterContextDistanta ctx6) -: 1x) stage06Verifica 'context anterior intact'
  ((monsterContextDistanta ctx6b) -: 3x) stage06Verifica 'context separat'
  ((monsterContextRestVechi ctx6) -: nr_save FOUNDATION_DAY) stage06Verifica 'SAVE nemodificat'
  (MONSTER_STATUS_NOT_INTEGRATED -: monsterContextStatus ctx6) stage06Verifica 'data publica neintegrata'
  respins=. 0
  try.
    FOUNDATION_DAY calendarDistantaSpaghete 1r2
  catch.
    respins=. 1
  end.
  (respins = 1) stage06Verifica 'fractia respinsa'
  echo 'STAGE06_PATCH03_GREEN_COMPLETE'
  1
)
stage06Ruleaza ''
