# Etapa 55 · Reparación verificada del recorrido de 378 años

El caso que agotaba el montón en la [primera prueba](stage55-auditoria-20261213.md) alcanzó la respuesta completa. Sigue abierta la auditoría final. Este resultado no establece el rendimiento en los años 1, 0 y −1.

## Procedencia

- SHA probado `f3ed99814eaaa55b6990b16d7b4925daa39c0309`, padre `a80a87f0fd36e47d91953a705388b3e50b12b515`. Objeto WAT `f9bee89bbc6489ecca42530d19f81dc62109865e`, SHA-256 `f14fffb5b5fe1f1ac0eab2881ea40c3ec67c7be78c7e8f61041c062a792356f5`.
- [Ejecución 49106234850, trabajo 151055442614](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49106234850/job/151055442614), primer intento del envío a WAT+Español. Verificación 151055376814 y control semántico 151055377024 correctos. Registro del trabajo cotejado con SHA, identificador y resumen del archivo.
- [Artefacto 16672877710](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49106234850/artifacts/16672877710), 3322037 bytes, SHA-256 `2d1c9d666a4739b4e8d3d3ee92eb0bf5447c1a02c30749123ae6784f80631965`. CRC 3194/3194, manifiesto 3193/3193. Identidad interna, fuente y padre cotejados.
- WASM público con nombres de depuración `a3f1dba2aad16f21549f1671597387cd577e2fc74deacaa00d0064f6156e2256`. La sonda de observación tiene otro binario y sirve exclusivamente para leer el recorrido y probar la división.

## Resultados

La interfaz pública produjo [4622, 8, 220, 14, 19] en 134,131 s y 173060096 bytes de RSS máxima muestreada. La sonda empleó 134,205 s y 172986368 bytes. Coincidieron los cinco campos y los 4071 días del tejido. Los 379 registros completos de la sonda coinciden con la referencia local independiente y la calculada en CI, desde el año 5000 hasta 4622. Se verificaron la continuidad de las puertas y el intervalo abierto por la izquierda y cerrado por la derecha. Ambas ejecuciones registraron 4783 salsas, 220018 gotas, 57396 agitaciones y 212 aciertos de caché.

Se compararon 1088 dividendos, 2176 comprobaciones de cociente y resto frente a BigInt, incluida la ruta general. Las cinco consultas de integración tardaron juntas 9,202 s, con máximo de 297512960 bytes. Se reconstruyeron los cinco campos y las huellas de los tejidos de los años 4999, 5000 y 5001, con verificaciones de centinelas y rechazo de reutilización.

Se comprobaron 1525 comandos, 1459 salidas y 98897 valores contra los archivos de salida. Los 45 objetivos reconstruyen cuatro divergencias históricas y 41 controles. Coinciden los 867 objetivos de la etapa 51 tanto en la sonda corriente como en la trazada. Se conservaron las 56 fuentes y 56 registros fijados y las regresiones previas.

## Regresiones independientes del candidato

Los tres trabajos probaron el objeto histórico a3b0f1be457613f13336400279a4b701e8fbc101 en 2471be3a6c1475c8e8293eb93add7efc22c1d91c. Se comprobaron identidad, primer intento, registro, ZIP, CRC, manifiesto y salidas por separado.

| Etapa | Ejecución | Trabajo | Archivo | SHA-256 | Archivos del manifiesto | Valores |
|---|---|---|---|---|---|---|
| 03 | [49106234779](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49106234779/job/151055375681) | 151055375681 | 16673061706 | da8af854e7c2f69d9212e67f90563cfc66724a49b90f71ff4b600227e2cf93f3 | 69 | 28 |
| 05 | [49106234826](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49106234826/job/151055375917) | 151055375917 | 16673330151 | 2b67a139012be8ff17a95d0b504051fa8868e29362749776e6f11abfb73e3339 | 77 | 28 |
| 07 | [49106234840](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49106234840/job/151055375877) | 151055375877 | 16672847175 | 6becdb4369078155e51334ba0324c5ee6e9a33bf5056535fa6110891e3caa08d | 93 | 40 |
