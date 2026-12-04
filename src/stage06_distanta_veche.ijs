NB. Stage 6 / DISCOVERY 03: ipoteza greșită confundă distanța cu diferența etichetelor.
distantaVeche=: 4 : 0
  c=. calendarEtichetaZiSpaghete x
  t=. calendarEtichetaZiSpaghete y
  | c - t
)

dispecerDistantaVeche=: 4 : 0
  x distantaVeche y
)

calendarDistantaSpaghete=: 4 : 0
  x dispecerDistantaVeche y
)

monsterContextDistanta=: 3 : '> 13 { y'
