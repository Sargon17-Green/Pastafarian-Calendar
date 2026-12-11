load 'src/calendar_spaghetti.ijs'
load 'test/normative_reference.ijs'

stage08Verifica=: 4 : 0
  if. -. x do.
    echo 'ESEC_STAGE08: ',y
    assert. 0
  end.
  echo 'OK_STAGE08: ',y
  1
)

NB. Verificarea recurenței secvențiale folosește SAVE normativ independent.
NB. Fiecare celulă este determinată de rândul anterior și de celulele
NB. deja verificate ale rândului curent; nu apelează mutaPietreVechi.
stage08MartorRand=: 4 : 0
  i=. > 0 { x
  vechi=. > 1 { x
  curent=. y
  w=. 0 { vechi
  b=. 1 { vechi
  s=. 2 { vechi
  m=. 3 { vechi
  r=. 4 { vechi
  cw=. nr_save +/ (w*w),(3x*b),i
  cb=. nr_save +/ (b*b),(5x*s),(0{curent)
  cs=. nr_save +/ (s*s),(7x*m),(1{curent)
  cm=. nr_save +/ (m*m),(11x*r),(2{curent)
  cr=. nr_save +/ (r*r),(13x*0{curent),(3{curent)
  cw,cb,cs,cm,cr
)

stage08Ruleaza=: 3 : 0
  actual=. calendarTabelPietreSpaghete ''
  normativ=. nr_buildStones ''
  seed=. 17x 29x 43x 71x 101x
  (($actual) -: 46 5) stage08Verifica 'forma 46 x 5'
  (64 = 3!:0 actual) stage08Verifica 'tip intreg extins'
  (*./ 1x <: ,actual) stage08Verifica 'limita inferioara SAVE'
  (*./ M >: ,actual) stage08Verifica 'limita superioara SAVE'
  (seed -: 0{actual) stage08Verifica 'samanta'
  ((378x 1434x 3780x 9932x 25047x) -: 1{actual) stage08Verifica 'randul 2 legacy'
  ((378x 1073x 2375x 6195x 10493x) -: 1{normativ) stage08Verifica 'randul 2 normativ'
  ((118770386089319316263556950639169879948x 108611667402997880462142775424276000135x 136025650143927806769446050036952498894x 32116062476790515497926088211239081898x 78540708704199165895720164580040574844x) -: 45{actual) stage08Verifica 'randul 46 legacy'
  ((73799454308499791987382386781055001470x 147925408106533232424672641008220632365x 94499522601819303005579577099149028685x 108473647672201258090947028490673028834x 137131922036975206684616468948804344042x) -: 45{normativ) stage08Verifica 'randul 46 normativ'
  ctx=. FOUNDATION_DAY calendarDateSpaghettiBootstrap FOUNDATION_DAY
  ((monsterContextPietre ctx) -: actual) stage08Verifica 'ruta contextului'
  ctx2=. (FOUNDATION_DAY-1x) calendarDateSpaghettiBootstrap FOUNDATION_DAY+1x
  ((actual -: monsterContextPietre ctx2) *. actual -: monsterContextPietre ctx) stage08Verifica 'invocari independente'
  ((MONSTER_STATUS_NOT_INTEGRATED -: monsterContextStatus ctx2) *. (3x -: monsterContextDistanta ctx2)) stage08Verifica 'status si PATCH03 neschimbate'
  for_i. i.46 do.
    curent=. i { actual
    martor=. seed
    if. i > 0 do.
      martor=. ((i+1);((i-1){actual)) stage08MartorRand curent
    end.
    for_j. i.5 do.
      k=. (5*i)+j
      a=. j{curent
      n=. j{i{normativ
      (a -: j{martor) stage08Verifica 'recurenta legacy ',":k
      if. k < 6 do.
        (a -: n) stage08Verifica 'control normativ ',":k
        echo 'GREEN_STAGE08: ',":k
      else.
        (-. a -: n) stage08Verifica 'divergenta normativ ',":k
        echo 'RED_STAGE08: ',":k
      end.
    end.
  end.
  echo 'STAGE08_DISCOVERY04_EXPECTED_RED_COMPLETE'
  1
)
stage08Ruleaza ''
