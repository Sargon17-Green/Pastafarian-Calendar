load 'src/calendar_spaghetti.ijs'
load 'test/normative_reference.ijs'

stage10Verifica=: 4 : 0
  if. -. x do.
    echo 'ESEC_STAGE10: ',y
    assert. 0
  end.
  echo 'OK_STAGE10: ',y
  1
)

stage10Ruleaza=: 3 : 0
  perechi=. 8 2 $ 0x 0x 0x 1x _1x 1x _2x _1x _2x 1x 1x 3x 1x _1x 0x 2x
  ((|. HIDDEN_COEFF) -: COEFICIENTI_ASCUNSI_VECHI) stage10Verifica 'coeficienti inversati'
  ctx0=. FOUNDATION_DAY calendarDateSpaghettiBootstrap FOUNDATION_DAY
  asteptat=. 119390830530032782664128530203002080344x 11877236279154673426874867061566696749x 24217814924229232987463457533828175476x 166629231917547214614573522551290204247x 81202913407267092008896220686064041568x 73551520026920072430116213847585486272x 6164285870955721082771365327359496898x
  ((|. asteptat) -: monsterContextAscunse ctx0) stage10Verifica 'martor exact la fundatie'
  for_i. i.8 do.
    p=. i{perechi
    c=. FOUNDATION_DAY + 0{p
    t=. FOUNDATION_DAY + 1{p
    ctx=. c calendarDateSpaghettiBootstrap t
    num=. c nr_workCounts t
    norm=. nr_buildHiddenDrops num
    depozit=. monsterContextAscunse ctx
    tag=. ":i
    (num -: numaratoriAscunseVechi ctx) stage10Verifica 'numaratori ',tag
    ((,7) -: $depozit) stage10Verifica 'forma ',tag
    (64 = 3!:0 depozit) stage10Verifica 'tip extins ',tag
    ((*./ 1x <: depozit) *. *./ M >: depozit) stage10Verifica 'interval SAVE ',tag
    ((|. norm) -: depozit) stage10Verifica 'depozit inversat ',tag
    ((calendarAscunseSpaghete ctx) -: depozit) stage10Verifica 'dispecer ',tag
    ((MONSTER_STATUS_NOT_INTEGRATED -: monsterContextStatus ctx) *. ((2{num) -: monsterContextDistanta ctx) *. (STONES -: monsterContextPietre ctx)) stage10Verifica 'context anterior intact ',tag
    for_j. i.7 do.
      k=. 1+j
      idx=. (7*i)+j
      a=. k calendarAscunsaSpaghete ctx
      n=. j{norm
      vechi=. k ascunsaVeche depozit
      (vechi -: j{depozit) stage10Verifica 'slot legacy ',":idx
      ((vechi -: n) = j=3) stage10Verifica 'martor divergenta ',":idx
      if. a -: n do.
        echo 'GREEN_STAGE10: ',":idx
      else.
        echo 'RED_STAGE10: ',":idx
        assert. 0
      end.
    end.
  end.
  echo 'STAGE10_PATCH05_GREEN_COMPLETE'
  1
)
stage10Ruleaza ''
