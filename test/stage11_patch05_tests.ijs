load 'src/calendar_spaghetti.ijs'
load 'test/normative_reference.ijs'

stage11Verifica=: 4 : 0
  if. -. x do.
    echo 'ESEC_STAGE11: ',y
    assert. 0
  end.
  echo 'OK_STAGE11: ',y
  1
)

stage11Ruleaza=: 3 : 0
  ctx0=. FOUNDATION_DAY calendarDateSpaghettiBootstrap FOUNDATION_DAY
  proba=. 83x 13x 97x 29x 71x 43x 19x
  injectat=. (15;proba) replaceBoxedItem ctx0
  pozitii=. 7 6 5 4 3 2 1
  for_j. i.7 do.
    k=. 1+j
    tag=. ":j
    poz=. pozitieAscunsaPatch05 k
    (poz -: j{pozitii) stage11Verifica 'pozitie ',tag
    (k -: pozitieAscunsaPatch05 poz) stage11Verifica 'involutie ',tag
    ((j{HIDDEN_COEFF) -: coeficientiAscunsaPatch05 k) stage11Verifica 'coeficienti ',tag
    ((k calendarAscunsaSpaghete injectat) -: (6-j){proba) stage11Verifica 'context injectat ',tag
  end.
  perechi=. 8 2 $ 0x 0x 0x 1x _1x 1x _2x _1x _2x 1x 1x 3x 1x _1x 0x 2x
  for_i. i.8 do.
    p=. i{perechi
    c=. FOUNDATION_DAY + 0{p
    t=. FOUNDATION_DAY + 1{p
    ctx=. c calendarDateSpaghettiBootstrap t
    initial=. ctx
    norm=. nr_buildHiddenDrops c nr_workCounts t
    depozit=. monsterContextAscunse ctx
    istoric=. dispecerAscunseVechi ctx
    (depozit -: istoric) stage11Verifica 'depozit istoric ',":i
    for_j. i.7 do.
      k=. 1+j
      idx=. (7*i)+j
      n=. j{norm
      a=. k calendarAscunsaSpaghete ctx
      direct=. k ascunsaVeche istoric
      ((a -: n) *. a -: k ascunsaDupaApropierePatch05 depozit) stage11Verifica 'acces normativ ',":idx
      (direct -: j{istoric) stage11Verifica 'cititor direct ',":idx
      if. j=3 do.
        (direct -: n) stage11Verifica 'egalitate istorica ',":idx
      else.
        (-. direct -: n) stage11Verifica 'divergenta istorica ',":idx
      end.
    end.
    ((ctx -: initial) *. (istoric -: monsterContextAscunse ctx) *. MONSTER_STATUS_NOT_INTEGRATED -: monsterContextStatus ctx) stage11Verifica 'context intact ',":i
  end.
  echo 'STAGE11_PATCH05_GREEN_COMPLETE'
  1
)
stage11Ruleaza ''
