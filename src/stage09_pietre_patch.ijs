NB. Etapa 9 / PATCH 04: păstrăm apelul legacy pe o copie.
NB. Cele cinci suprascrieri folosesc exclusiv instantaneul rândului anterior.
mutaPietrePatch04=: 4 : 0
  vechi=. 5 $ y
  copie=. 5 $ y
  gunoi=. x mutaPietreVechi copie
  w=. 0 { vechi
  b=. 1 { vechi
  s=. 2 { vechi
  m=. 3 { vechi
  r=. 4 { vechi
  gunoi=. (calendarSalvareSpaghete +/ (w*w),(3x*b),x) 0} gunoi
  gunoi=. (calendarSalvareSpaghete +/ (b*b),(5x*s),w) 1} gunoi
  gunoi=. (calendarSalvareSpaghete +/ (s*s),(7x*m),b) 2} gunoi
  gunoi=. (calendarSalvareSpaghete +/ (m*m),(11x*r),s) 3} gunoi
  gunoi=. (calendarSalvareSpaghete +/ (r*r),(13x*w),m) 4} gunoi
  gunoi
)

construiesteTabelPietrePatch04=: 3 : 0
  tabel=. 46 5 $ 0x
  stare=. 17x 29x 43x 71x 101x
  tabel=. stare 0} tabel
  for_i. 2 + i.45 do.
    stare=. i mutaPietrePatch04 stare
    tabel=. stare (i-1)} tabel
  end.
  tabel
)

calendarTabelPietreSpaghete=: 3 : 0
  construiesteTabelPietrePatch04 y
)
