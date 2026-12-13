NB. Etapa 11 / PATCH 05. Cititorul vechi confundă apropierea cu poziția.
NB. Îl păstrăm pentru depozitul istoric și pentru reproducerea erorii.
NB. În ordinea 7,…,1 poziția lui k este 8-k. Aplicarea de două ori redă k.
pozitieAscunsaPatch05=: 3 : 0
  assert. y e. 1 + i.7
  8-y
)

coeficientiAscunsaPatch05=: 3 : 0
  pozitie=. pozitieAscunsaPatch05 y
  (pozitie-1){COEFICIENTI_ASCUNSI_VECHI
)

NB. Construim local în ordinea apropierii. Depozitul rămâne în ordinea veche.
calendarAscunseSpaghete=: 3 : 0
  num=. numaratoriAscunseVechi y
  pietre=. monsterContextPietre y
  depozit=. 7 $ 0x
  for_k. 1 + i.7 do.
    coef=. coeficientiAscunsaPatch05 k
    piatra=. (k-1){pietre
    v=. calculeazaPicaturaAscunsaVeche num;coef;piatra
    pozitie=. pozitieAscunsaPatch05 k
    depozit=. v (pozitie-1)} depozit
  end.
  depozit
)

ascunsaDupaApropierePatch05=: 4 : 0
  (pozitieAscunsaPatch05 x) ascunsaVeche y
)

calendarAscunsaSpaghete=: 4 : 0
  x ascunsaDupaApropierePatch05 monsterContextAscunse y
)
