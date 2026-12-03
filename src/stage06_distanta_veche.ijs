NB. Stage 6 / DISCOVERY 03: ipoteza legacy confundă distanța dintre etichete cu distanța cronologică.
NB. oldDistance rămâne intenționat greșită; corecția aparține exclusiv Stage 7 / PATCH 03.
oldDistance=: 4 : 0
  calculationDay=. x
  targetDay=. y
  assert. monsterValidateDiscreteDay calculationDay
  assert. monsterValidateDiscreteDay targetDay
  calculationTag=. calendarEtichetaZiSpaghete calculationDay
  targetTag=. calendarEtichetaZiSpaghete targetDay
  | calculationTag - targetTag
)

dispecerDistantaVeche=: 4 : 0
  x oldDistance y
)

calendarDistanceSpaghetti=: 4 : 0
  x dispecerDistantaVeche y
)

monsterContextLegacyDistance=: 3 : '> 13 { y'
