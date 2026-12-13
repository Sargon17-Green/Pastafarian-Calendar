# Etapa 53 · PATCH26 aceptado en verde

13 de diciembre de 2026 · PC-BRANCH-WAT-SPANISH · WAT+Español

El SHA probado es `e54ea402ba493a7009d47901a4b345f61b986ca6`, avance de una confirmación desde `232f001e163750922615a1d97936e0a70f492ba5`. El motor pasa del objeto `9136d131f72cb43abebedbdda13aed4e10e53b5d` a `2ae9af5d8b8ef6a934b2ffd1a130fdb5eb6bf677`, SHA-256 `1f5f6bb7d760b937ed3d9cfe2e0b8e0e7976431b41483d73c48d0dc69245b94c`. La comparación de retroceso se expresa mediante <=. El intervalo sigue siendo (apertura, cierre]. El defecto se reprodujo en la copia histórica aislada y el motor anterior ya daba la respuesta correcta.

## Evidencias comprobadas

Cuatro ejecuciones automáticas, intento 1, terminadas con éxito para el SHA y la rama indicados. Lectura de trabajos y registros brutos, identificadores de carga, tamaño, SHA-256 del ZIP, CRC de cada entrada y correspondencia exacta entre manifiesto y contenido. Los trabajos de nombres 151036190247 y semántica 151036190461 también concluyeron con éxito. Se excluyen los trabajos omitidos.

| Ejecución | Trabajo | ZIP | Bytes | CRC | Manifiesto | SHA-256 |
|---|---|---|---:|---:|---:|---|
| [49100156577](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49100156577) | 151036218906 | 16670368249 | 3016534 | 3167 | 3166 | `93662871cf515063feebfe215efc968978b230cc2e854800aa4768fee4179b0f` |
| [49100156515](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49100156515) | 151036189612 | 16670118586 | 97550 | 70 | 69 | `3c4dc617469d734d50eae6ef0a0403cb291b68494af720cd1eca9f67661d9ac8` |
| [49100156543](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49100156543) | 151036189537 | 16670567224 | 184468 | 78 | 77 | `85217da93818a988663e3727c7efef263679b70ccccc7a21f9021138eca49dcc` |
| [49100156561](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49100156561) | 151036190132 | 16670556271 | 104311 | 94 | 93 | `2ddad4967c4208d713e139b38aa5cc6e67809f1af1a23fa219c8a8614769b1bd` |

El primer ZIP contiene 1523 comandos con retorno cero, 1459 salidas de ejecución y 98897 valores cotejados entre la salida bruta, la observación y la expectativa. Los 56 registros y las 56 fuentes de la matriz coinciden con el árbol de Git. Se verificaron las dos matrices congeladas.

- PATCH26. Un segundo cálculo por búsqueda binaria del primer cierre que contiene el objetivo reprodujo los 1755 valores de 45 consultas, incluidos los cinco campos, sentido y número de pasos, pertenencia y conservación del objetivo. En −15070673, −15064992, −15061829 y −15057703 el legado reconstruido devolvió respectivamente 4997, 4998, 4999 y 5000. El recorrido probado devolvió 4996, 4997, 4998 y 4999. Los otros 41 casos coincidieron. Los nueve años se suministraron a la sonda. El ensayo no genera calendarios completos.
- PATCH25. Reconstrucción independiente mediante ordenación por ronda, posición del mes y ordinal de la ocurrencia, con última ronda reservada. Se contrastaron los 867 objetivos en 28 grupos ordinarios y sus 28 copias trazadas. La traza comprueba la llamada antigua antes de la sobrescritura inclusiva.
- PATCH24 y anteriores. 44 tejidos, 1316 días y las regresiones encadenadas sobre el motor presente, incluidas 96 salidas básicas. Los otros tres ZIP corresponden exclusivamente a la revisión histórica `2471be3a6c1475c8e8293eb93add7efc22c1d91c`, con 28, 28 y 40 salidas respectivamente. No se cuentan como regresión del motor nuevo.

**ACCEPTED_GREEN**. LAST_COMPLETED_STAGE=53. Procede la integración de la etapa 54 según el §13. La auditoría 55 requiere aceptación previa de la integración. B09 conserva su estado independiente. No se autoriza publicación.
