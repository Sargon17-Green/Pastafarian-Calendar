# Stage13/PATCH06 — adjudicación parcial, 2026-12-12

DUT: `523f26433f9f4beffcf37c48d6a90567b07ed2d6`, blob `c24c36b5a02e7d17e58ad943737d7d56c057e516`, SHA256 `440bc997a80cb9a785c20b9188543b66f872bc1c0f182e0c0187e8459be77a7f`.

- CI canónico 48978300526 SUCCESS; verify 150644815519, semántico Stage02 150644815893 y PATCH06 150644845641 SUCCESS.
- Native PATCH06: 33/33 comandos; 138/138 lecturas normativas, 127/127 visibles de legado coincidentes, 11/11 divergencias legacy preservadas, 21/21 gotas ocultas, 28/28 coeficientes, 138/138 gotas visibles completas. Matriz Stage01 56 fuentes y 56 registros. Los dos cambios de producción se revierten exactamente a la fuente aceptada anterior.
- Artefacto 16619050017: 195320 bytes, SHA256 4806c0504b3b3d1f3ec77daceddb4eabb401df6b05a932e42a8d60beb178078d; CRC 81/81 y manifiesto 80/80 verificados sobre el ZIP descargado. Identidad y datos crudos verificados; cálculo independiente de gotas visibles.
- Los flujos automáticos históricos 48978300528/150644814993, 48978300558/150644815197 y 48978300575/150644815295 fallaron antes de Native por anclas de identidad de fuentes anteriores; no demuestran regresión matemática. No se rebajan ni se cambian esas anclas, ni se repite ciegamente una ejecución.
- Se añade una puerta dirigida sobre el blob actual exacto: SAVE (28 resultados), etiquetas de día (28), distancia y cinco cuentas (40), con oráculos y ayudantes históricos fijados y aislamiento temporal. 98 comandos esperados. Esta puerta todavía no está adjudicada. Los criterios históricos originales siguen vigentes, con su alcance de instantáneas históricas.
- Stage13 Native específico PASS, aceptación integral NOT_ACCEPTED hasta conciliar las regresiones. Stage14 aún no abierto. B09 independiente, sin main, fusión ni publicación.

Evidencias: https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48978300526 y https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48978300526/artifacts/16619050017 .
