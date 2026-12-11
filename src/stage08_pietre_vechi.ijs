NB. Etapa 8 / DISCOVERY 04: actualizare secvențială intenționat greșită.
NB. Fiecare scriere este vizibilă operațiilor următoare din aceeași iterație.
NB. Se păstrează învelișul SAVE deja acceptat; nu se introduce PATCH 04.
mutaPietreVechi=: 4 : 0
  stare=. y
  w=. 0 { stare
  stare=. (calendarSalvareSpaghete +/ (w*w),(3x*1{stare),x) 0} stare
  b=. 1 { stare
  stare=. (calendarSalvareSpaghete +/ (b*b),(5x*2{stare),(0{stare)) 1} stare
  s=. 2 { stare
  stare=. (calendarSalvareSpaghete +/ (s*s),(7x*3{stare),(1{stare)) 2} stare
  m=. 3 { stare
  stare=. (calendarSalvareSpaghete +/ (m*m),(11x*4{stare),(2{stare)) 3} stare
  r=. 4 { stare
  stare=. (calendarSalvareSpaghete +/ (r*r),(13x*0{stare),(3{stare)) 4} stare
  stare
)

construiesteTabelPietreVechi=: 3 : 0
  tabel=. 46 5 $ 0x
  stare=. 17x 29x 43x 71x 101x
  tabel=. stare 0} tabel
  for_i. 2 + i.45 do.
    stare=. i mutaPietreVechi stare
    tabel=. stare (i-1)} tabel
  end.
  tabel
)

dispecerPietreVechi=: 3 : 0
  construiesteTabelPietreVechi y
)

calendarTabelPietreSpaghete=: 3 : 0
  dispecerPietreVechi y
)

monsterContextPietre=: 3 : '> 14 { y'
