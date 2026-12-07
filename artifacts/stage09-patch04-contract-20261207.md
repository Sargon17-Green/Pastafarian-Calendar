
# Stage09 / PATCH04 — contrato de snapshot y reparación

Fecha: 2026-12-07

Estado de implementación: **IMPLEMENTED_NATIVE_PENDING**. Este documento fija el contrato de la reparación; no constituye aceptación de Stage09.

## Identidad y línea base

- Proyecto: PC-BRANCH-WAT-SPANISH
- Rama autorizada: WAT+Español
- Commit de línea base Stage08: f0afafbccd1d66d9058c5b9774e30a8d14a5c74c
- Blob WAT Stage08: 80661f1bebb2a13032ce7ae12397c10a805a48f9
- SHA-256 WAT Stage08: 79104158860e5f06d9625ff261987732ca33a7048d534aa13f96686a302fa972
- Blob WAT PATCH04: 1caa54554edd12c5db994ea4a0cddbc85f347599
- SHA-256 WAT PATCH04: 4953160672b088e0f3c9e800b2147bd1ef65cfe7b8f0b1f05a1f5d5767be0ce9
- Oracle congelado: artifacts/stage08-discovery04-stones-expected-20261207.json

## Contrato de ejecución

Para cada fila i=2..46:

1. El builder copia íntegramente los cinco valores de la fila anterior a la fila i. Esa fila nueva es el clon de trabajo.
2. Antes de mutar el clon, copia simultáneamente los cinco valores old a cinco celdas de snapshot aisladas:
   - trigo: 5056
   - cebada: 5120
   - sal: 5184
   - amargo: 5248
   - rojo: 5312
3. Invoca exactamente una vez mutateStonesWrong(i) sobre el clon. La definición de esa función debe permanecer byte por byte idéntica a Stage08. Su resultado secuencial es deliberadamente transitorio.
4. Sobrescribe las cinco salidas del clon. Ninguna fórmula puede leer un resultado mutado de la fila i; todos los operandos deben proceder exclusivamente del snapshot.

Con M = 2^127 - 1 y SAVE(x) = 1 + ((x - 1) mod M), las cinco salidas son:

- trigo = SAVE(old_trigo² + 3·old_cebada + i)
- cebada = SAVE(old_cebada² + 5·old_sal + old_trigo)
- sal = SAVE(old_sal² + 7·old_amargo + old_cebada)
- amargo = SAVE(old_amargo² + 11·old_rojo + old_sal)
- rojo = SAVE(old_rojo² + 13·old_trigo + old_amargo)

La fila semilla 1 no se modifica. El camino de producción sigue siendo sauce_wide → init_m → build_stones.

## Aislamiento y límites

El snapshot ocupa cinco celdas de 64 bytes, alineadas, en [5056, 5376). No se reutilizan TMP0..TMP7, porque los helpers aritméticos y SAVE/DIVMOD los utilizan. Se comprueban además dos canaries de frontera nuevos en 4992 y 5376, junto con los seis canaries históricos Stage08: total 8/8.

No se añade lógica de QA, exportaciones de prueba ni fixtures a producción. El probe se añade únicamente al WAT temporal de la prueba y debe ser reversible byte por byte.

## Oráculo y puertas de aceptación

El host recomputa independientemente con enteros arbitrarios tanto el algoritmo normativo simultáneo como el legacy secuencial. El fixture Stage08 debe coincidir exactamente con ese recálculo antes de ejecutar el DUT.

El gate Native debe demostrar:

- 46 filas × 5 campos = 230/230 valores normativos en el DUT rastreado.
- 230/230 valores legacy exactos al invocar la función legacy conservada.
- 225/225 celdas de snapshot correctas: cinco valores old por cada una de las 45 filas mutables.
- Semilla 5/5, módulo 1/1 y canaries 8/8.
- Compilación y validación WABT tanto del DUT rastreado como del probe.
- Ejecución con WasmKit 0.1.6; límite por comando: 30 segundos y 1 GiB de espacio de direcciones.
- Reversión del delta PATCH04 byte por byte al WAT Stage08; definición legacy idéntica y orden estático copia → snapshot → legacy → sobrescritura.
- Regresiones Stage03–Stage08 sobre snapshots históricos exactos. Son regresiones históricas, no afirmaciones de que esos gates se ejecutaron sobre el DUT Stage09.
- El gate semántico canónico Stage02 se adjudica por separado en el CI canónico del commit Stage09.

Una ejecución queued o in_progress, un probe parcial o un PASS local no aceptan Stage09. La aceptación requiere run/job completados, logs, SHA exacto y artifact íntegro. Hasta entonces: Stage09 OPEN / NOT_ACCEPTED.
