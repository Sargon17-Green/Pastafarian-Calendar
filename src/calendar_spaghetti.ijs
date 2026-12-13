load 'src/source_language_catalog.ijs'
load 'src/monster_base.ijs'
load 'src/stage02_rest_vechi.ijs'
load 'src/stage03_save_patch.ijs'
load 'src/stage04_eticheta_veche.ijs'
load 'src/stage05_eticheta_patch.ijs'
load 'src/stage06_distanta_veche.ijs'
load 'src/stage07_distanta_patch.ijs'
load 'src/stage08_pietre_vechi.ijs'
load 'src/stage09_pietre_patch.ijs'
load 'src/stage10_ascunse_vechi.ijs'
load 'src/stage11_ascunse_patch.ijs'

NB. Calea publică folosește învelișul SAVE peste dispecerul istoric.
NB. Data calendaristica completa nu este inca integrata.
calendarDateSpaghettiBootstrap=: 4 : 0
  ctx=. x newMonsterContext y
  ctx=. monsterBaseDispatch ctx
  rest=. calendarSalvareSpaghete monsterContextCalculationDay ctx
  ctx=. (9;rest) replaceBoxedItem ctx
  etichetaCalcul=. calendarEtichetaZiSpaghete monsterContextCalculationDay ctx
  etichetaTinta=. calendarEtichetaZiSpaghete monsterContextTargetDay ctx
  ctx=. ctx , (<etichetaCalcul) , <etichetaTinta
  distanta=. (monsterContextCalculationDay ctx) calendarDistantaSpaghete monsterContextTargetDay ctx
  ctx=. ctx , <distanta
  ctx=. ctx , < calendarTabelPietreSpaghete ''
  ctx=. ctx , < calendarAscunseSpaghete ctx
  ctx=. MONSTER_STATUS_NOT_INTEGRATED monsterContextSetStatus ctx
  ctx
)
