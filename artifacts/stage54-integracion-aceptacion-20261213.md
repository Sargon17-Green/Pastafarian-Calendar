# Etapa 54 · Integración aceptada

Se acepta el alcance de [la integración](stage54-integracion-contrato-20261213.md) el 13 de diciembre de 2026. El primer fallo y los tres controles históricos permanecen en [el análisis del cierre](stage54-cierre-lexicografico-20261213.md). El cambio de oráculo no alteró el motor. Ambas ejecuciones públicas usaron exactamente el mismo WASM de 37373 bytes, SHA-256 `d1c37b912ef6825fdabd213ed1a6d2ac51cb8a041e5b36dcc21ad648f352f312`.

- SHA `1a3c4ca71d1a0942add48f8b4d841303e915b120`, motor `e32aac476c91a8f1bc40ac21888e448eaf0fc23e`, [ejecución 49104971127](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49104971127), intento 1. Trabajos 151051381935, 151051382230 y 151051451745 completados con éxito. Se cotejaron los registros brutos con la revisión y la carga de evidencias.
- [ZIP 16672278486](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49104971127/artifacts/16672278486), 3214078 bytes, SHA-256 `4ba11fa54aad7932263edbe9d8d60e24e7f2655409adb2a86fc7e84abbfcd156`. Identidad correcta, 3178 CRC y 3177 entradas de manifiesto sin discrepancias.
- Alcance estático de 234 funciones, incluidas las 59 requeridas. 109 anclas, 56 fuentes y 56 registros. Oráculo con 140 cierres enumerados y 98 discrepancias históricas. Tiempo del oráculo 4,680 s y RSS 207503360 bytes. Ejecución pública 20,291 s y pico muestreado de 290959360 bytes. Sin sobrepasar los límites.
- Cinco consultas con día de cálculo −15055671. Se cotejaron los tejidos enteros de 4999, 5000 y 5001, las particiones, los nombres y las longitudes, seis centinelas por instancia, rechazo antes de obtener resultado y rechazo de reutilización. Se verificaron 89700 bytes de tejido contando cada consulta. Se recalcularon los campos a partir de los límites y las ocurrencias inclusivas de cada mes.

| Objetivo | Año | Chuleta | Día de chuleta | Mes | Día de mes |
|---:|---:|---:|---:|---:|---:|
|−15057703|4999|15|433|32|121|
|−15057702|5000|15|1|18|1|
|−15053459|5000|13|218|26|105|
|−15053458|5001|9|1|41|1|
|−15055580|5000|14|91|10|52|

Las regresiones sobre el motor integrado dieron 1523 comandos correctos, 1459 salidas y 98897 valores cotejados con las salidas brutas. Los cuatro empates y los 41 controles de PATCH26 y los 867 objetivos normales y trazados de PATCH25 se verificaron con cálculos separados. PATCH24 incluye 44 tejidos y 1316 días. Se conserva la marca histórica stage02_accepted=false del comprobador público. La adjudicación aquí se refiere únicamente a la integración.

**ACCEPTED_GREEN**, LAST_COMPLETED_STAGE=54. No se certifica el dominio completo. La auditoría debe comprobar especialmente la vida útil de los temporales del recorrido largo antes de declarar la equivalencia. B09 sigue independiente.
