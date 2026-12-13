NB. Etapa 10 / DISCOVERY 05: depozitul istoric începe cu picătura 7.
NB. Calculul fiecărei picături rămâne exact; cititorul vechi confundă slotul cu apropierea.
COEFICIENTI_ASCUNSI_VECHI=: 7 4 $ 15x 22x 30x 32x 13x 19x 26x 28x 11x 16x 22x 24x 9x 13x 18x 20x 7x 10x 14x 16x 5x 7x 10x 12x 3x 4x 6x 8x
PIETRE_TOCARI_ASCUNSE_VECHI=: 0 1 2 3 4 0 1

numaratoriAscunseVechi=: 3 : 0
  c=. monsterContextEtichetaCalcul y
  t=. monsterContextEtichetaTinta y
  d=. monsterContextDistanta y
  legatura=. c+t
  directie=. 2x
  if. (monsterContextTargetDay y) < monsterContextCalculationDay y do.
    directie=. 1x
  else.
    if. (monsterContextTargetDay y) > monsterContextCalculationDay y do.
      directie=. 3x
    end.
  end.
  c,t,d,legatura,directie
)

calculeazaPicaturaAscunsaVeche=: 3 : 0
  num=. >0{y
  coef=. >1{y
  piatra=. >2{y
  v=. +/ (0{num),((0{coef)*(1{num)),((1{coef)*(2{num)),((2{coef)*(3{num)),((3{coef)*(4{num))
  for_j. i.5 do.
    v=. v + j{piatra
  end.
  v=. calendarSalvareSpaghete v
  for_g. 1 + i.7 do.
    vechi=. v
    fel=. (g-1){PIETRE_TOCARI_ASCUNSE_VECHI
    v=. calendarSalvareSpaghete +/ (vechi*vechi),(3x*vechi),(fel{piatra),g
  end.
  v
)

construiesteAscunseVechi=: 4 : 0
  num=. x
  pietre=. y
  depozit=. 7 $ 0x
  for_slot. i.7 do.
    k=. 7-slot
    coef=. slot{COEFICIENTI_ASCUNSI_VECHI
    piatra=. (k-1){pietre
    v=. calculeazaPicaturaAscunsaVeche num;coef;piatra
    depozit=. v slot} depozit
  end.
  depozit
)

dispecerAscunseVechi=: 3 : 0
  (numaratoriAscunseVechi y) construiesteAscunseVechi monsterContextPietre y
)

calendarAscunseSpaghete=: 3 : 0
  dispecerAscunseVechi y
)

NB. Cititorul greșit accesează slotul k fără traducerea istorică viitoare.
ascunsaVeche=: 4 : '(x-1){y'
monsterContextAscunse=: 3 : '> 15 { y'
calendarAscunsaSpaghete=: 4 : 'x ascunsaVeche monsterContextAscunse y'
