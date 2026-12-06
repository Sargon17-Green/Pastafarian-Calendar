NB. Stage 7 / PATCH 03: distanta legacy ramane intacta si este apelata efectiv.
NB. Diferenta etichetelor nu este distanta cronologica; suprascriem numai daca difera.
distantaPatch03=: 4 : 0
  d=. x dispecerDistantaVeche y
  cx=. 0 { 2 x: x
  tx=. 0 { 2 x: y
  cronologic=. | tx - cx
  if. d ~: cronologic do.
    d=. cronologic
  end.
  d + 1x
)

calendarDistantaSpaghete=: 4 : 0
  x distantaPatch03 y
)
