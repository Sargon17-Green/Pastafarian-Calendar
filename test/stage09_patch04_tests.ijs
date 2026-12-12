load 'src/calendar_spaghetti.ijs'
load 'test/normative_reference.ijs'

stage09Verifica=: 4 : 0
  if. -. x do.
    echo 'ESEC_STAGE09: ',y
    assert. 0
  end.
  echo 'OK_STAGE09: ',y
  1
)

NB. Martor independent al actualizării simultane, folosind SAVE normativ.
stage09MartorRand=: 4 : 0
  w=. 0 { y
  b=. 1 { y
  s=. 2 { y
  m=. 3 { y
  r=. 4 { y
  nw=. nr_save +/ (w*w),(3x*b),x
  nb=. nr_save +/ (b*b),(5x*s),w
  ns=. nr_save +/ (s*s),(7x*m),b
  nm=. nr_save +/ (m*m),(11x*r),s
  nr=. nr_save +/ (r*r),(13x*w),m
  nw,nb,ns,nm,nr
)

stage09Ruleaza=: 3 : 0
  actual=. calendarTabelPietreSpaghete ''
  istoric=. dispecerPietreVechi ''
  normativ=. nr_buildStones ''
  seed=. 17x 29x 43x 71x 101x
  (($actual) -: 46 5) stage09Verifica 'forma 46 x 5'
  (64 = 3!:0 actual) stage09Verifica 'tip intreg extins'
  (*./ 1x <: ,actual) stage09Verifica 'limita inferioara SAVE'
  (*./ M >: ,actual) stage09Verifica 'limita superioara SAVE'
  (seed -: 0{actual) stage09Verifica 'samanta'
  ((378x 1073x 2375x 6195x 10493x) -: 1{actual) stage09Verifica 'randul 2 reparat'
  ((378x 1434x 3780x 9932x 25047x) -: 1{istoric) stage09Verifica 'randul 2 istoric'
  ((73799454308499791987382386781055001470x 147925408106533232424672641008220632365x 94499522601819303005579577099149028685x 108473647672201258090947028490673028834x 137131922036975206684616468948804344042x) -: 45{actual) stage09Verifica 'randul 46 reparat'
  ((118770386089319316263556950639169879948x 108611667402997880462142775424276000135x 136025650143927806769446050036952498894x 32116062476790515497926088211239081898x 78540708704199165895720164580040574844x) -: 45{istoric) stage09Verifica 'randul 46 istoric'
  ((2x mutaPietrePatch04 seed) -: 1{actual) stage09Verifica 'apel direct patch'
  ((seed -: 17x 29x 43x 71x 101x) *. (2x mutaPietreVechi seed) -: 1{istoric) stage09Verifica 'snapshot si legacy intacte'
  ctx=. (FOUNDATION_DAY-1x) calendarDateSpaghettiBootstrap FOUNDATION_DAY+1x
  ((actual -: monsterContextPietre ctx) *. (3x -: monsterContextDistanta ctx) *. MONSTER_STATUS_NOT_INTEGRATED -: monsterContextStatus ctx) stage09Verifica 'ruta publica si contextul anterior'
  for_i. i.46 do.
    martor=. seed
    if. i > 0 do.
      martor=. (i+1) stage09MartorRand (i-1){actual
    end.
    for_j. i.5 do.
      k=. (5*i)+j
      a=. j{i{actual
      n=. j{i{normativ
      h=. j{i{istoric
      ((a -: j{martor) *. a -: n) stage09Verifica 'snapshot normativ ',":k
      if. k < 6 do.
        (h -: n) stage09Verifica 'egalitate istorica ',":k
      else.
        (-. h -: n) stage09Verifica 'divergenta istorica ',":k
      end.
    end.
  end.
  echo 'STAGE09_PATCH04_GREEN_COMPLETE'
  1
)
stage09Ruleaza ''
