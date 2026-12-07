# Historia de desarrollo del monstruo de espagueti

## Etapa 1 — Arranque

Se inició desde cero la línea WAT + español. No se usó ninguna implementación de otro lenguaje como fuente de código, valores esperados, casos fijos, tablas, registros o resúmenes criptográficos.

### Base de producción

Se creó únicamente infraestructura neutral: contexto por invocación, despachador base, validador base, frontera de error determinista y observabilidad no semántica.

### Oráculo

Se construyó un oráculo limpio de pruebas a partir del Apéndice A. La aritmética exacta, la salsa, las puertas, los años, las familias combinatorias, el entrelazado y el resolver final se mantienen fuera de la ruta de producción.

### Catálogo

Se preparó `SourceLanguageCatalog` versión 1 con 17 nombres de chuletas y 47 nombres de meses en español. El orden semántico depende exclusivamente de `canonicalIndex`. La congelación formal queda reservada para el cierre verde de la etapa 1.

### Crecimiento monstruoso

No se añadió ninguna capa monstruosa específica de un parche. La única estructura permitida en esta etapa es la base neutral que necesitarán etapas posteriores.

Todavía no existe ningún apartado de “qué se creía”, “qué se descubrió” o “qué se rodeó”, porque el primer defecto histórico solo puede aparecer en `DISCOVERY 01`.

### Auditoría final de la etapa 1

La reconciliación final del catálogo sustituyó las traducciones semánticas incorrectas de topónimos por `Lagash`, `Acad` y `Susa`, de acuerdo con las reglas del documento autoritativo. TSV y módulo WAT quedaron sincronizados.

La familia de entrelazado pasó por varias generaciones experimentales. El motor intermedio `normative_weaving_packed_unrank_telescoped.wat` conservaba la idea de sumas telescópicas, pero al completar su cierre sintáctico seguía fallando la validación WebAssembly por residuos de pila. Antes de retirarlo se comprobó que el conocimiento útil ya estaba incorporado en `wf_unrank3` de `normative_foundation_structure_integrated.wat`, donde la misma selección telescópica está expresada con flujo de control plano. El motor empaquetado anterior también fue retirado después de comprobar mecánicamente que no tenía funciones ni globales únicos respecto del camino integrado. Su exportación de desenmallado antiguo no completaba en un tiempo razonable en la batería final. La equivalencia semántica del sucesor `wf_unrank3` quedó reforzada con `test_general_weaving_exhaustive_3x2`, que enumera en WAT todo el caso 3×2 y compara cada rango válido con la salida exacta del desenmallado.

La integración de años amplios y estructura general añadió un oráculo `oracle/normative_calendar_wide.wat`. Se corrigieron únicamente fallos demostrados de integración: separación de espacios de memoria, uso del motor BigNat correcto en tres llamadas combinatorias, parametrización de longitudes para el entrelazado y el incremento de `dayInMonth`. Las optimizaciones de `year5000`, `nextYear` y `previousYear` memorizan puertas o candidatos ya calculados sin cambiar su orden normativo ni la selección por sello.

La antigua prueba `test_next_previous_inverse_foundation` imponía una propiedad no especificada: `previousYear(nextYear(y)) == y`. Los sellos 11 y 12 son independientes. El módulo i64 que contenía esa prueba terminó siendo redundante y excesivamente costoso frente al oráculo amplio. Antes de retirarlo se trasladó la propiedad realmente autoritativa a `normative_wide_gate_year.wat`: `test_wide_next_boundary_continuity` y `test_wide_previous_boundary_continuity` comprueban por separado que el año siguiente abre en el cierre actual, que el anterior cierra en la apertura actual y que un número de año superior a `i64` cambia en ±1. Las semánticas de pertenencia de las puertas de apertura y cierre quedan cubiertas además por `test_wide_find_opening_boundary` y `test_wide_find_closing_boundary`.

Las sondas `debug_*` y `probe_*` usadas para aislar tiempos, memoria, nombres y etapas de `structure` se retiraron del árbol de entrega después de convertir sus conclusiones necesarias en pruebas o en esta historia.

### Cierre verde de la etapa 1

La auditoría final retiró además los helpers internos sin referencias `$ws_build` y `$wf_unrank` y la exportación lenta `fixture_weaving_count_bitlen_stream`. Sus sucesores activos son `ws_build_fast` y `wf_unrank3`. La retirada se hizo únicamente después de verificar que la cardinalidad seguía siendo de `26403` bits y que la estructura integrada de Fundación seguía devolviendo `(5000, 10, 949, 3, 54)` con validador `1`.

La batería final completó el camino general `findTargetYear → year5000 → estructura → entrelazado → resolver` y las pruebas de precisión amplia. Después de traducir los últimos anglicismos de comentarios se revalidaron todos los módulos afectados. La etapa 1 termina sin código de `DISCOVERY 01`, sin llamadas de producción al oráculo y con el catálogo de idioma fuente congelado.

## Etapa 6 — DISCOVERY03 (ACCEPTED_EXPECTED_RED)

Se confirmó que la diferencia absoluta entre los tags no equivale en general a la distancia cronológica. El camino rastreado sauce_wide → work_counts_wide → oldDistance conserva deliberadamente la hipótesis histórica: siete de diez pares divergen de la norma y tres son controles coincidentes. La aceptación certifica el descubrimiento, no la corrección del algoritmo.

La evidencia Native se adjudicó en artifacts/stage06-discovery03-acceptance-20261207.md. Se conservaron oldDistance y todos los deltas anteriores; Stage07/PATCH03 queda abierto para corregir solo el tercer conteo.

## Etapa 7 — PATCH03 (ACCEPTED_GREEN)

Se añadió patchedDistance y se conectó solo al tercer conteo de work_counts_wide. oldDistance permanece invocable y sin cambios. El wrapper calcula |t-c| sobre los días originales, compara contra el legado, repara solo si diverge y suma uno. COUNT(5) se usa como scratch transitorio porque el sentido se escribe después; TMP7 se evita porque SAVE/DIVMOD lo utiliza internamente.

Aceptación Native: run 47881751991, job 146848046664, artifact 16085619233, SHA-256 18d619fed13e4f0da3e8d81c5d64d45b1a36168b74dd653621596856808a10bd. 42/42 comandos; legacy 7 RED + 3 controles, patched 10/10 GREEN; los otros cuatro campos permanecen exactos. La reversión reconstruye el blob Stage06 1ced0651216db0a72194e0c633aa08ba10f518da byte por byte. Regresiones PATCH01/PATCH02 y Canonical Names Lock completadas con éxito. La adjudicación detallada está en artifacts/stage07-patch03-acceptance-20261207.md.

### Incidencia de instalación inicial de PATCH03

El primer run natural 47880597636 falló en el paso de instalación, antes de compilar o ejecutar cualquier vector Native. Su artifact 16086197852 contiene solo identity.txt y SHA256SUMS: 372 bytes, SHA-256 e8a06da29370d3f8ec5d00b9950d3a98006b357c1933f1c1ed7c34448064f9e7, CRC sin error y manifiesto 1/1. No hay evidencia de fallo algorítmico ni se ejecutó la prueba. La causa fue una URL de descarga incorrecta en el workflow nuevo; se sustituyó por el instalador WasmKit 0.1.6 y su SHA-256 fijado, ya usado y validado por Stage06. El siguiente run es una corrección de infraestructura, no una repetición de una prueba Native fallida.

### Segunda incidencia de preflight PATCH03

El run 47881145287 instaló correctamente WasmKit 0.1.6 y WABT, pero la prueba terminó antes de compilar: el harness tomó HEAD^ como fuente Stage06. Tras el commit separado que corrigió la instalación, HEAD^ ya era el commit PATCH03, por lo que el blob leído no podía ser el padre Stage06. El artifact 16086797272 contiene solo identity.txt y SHA256SUMS: 370 bytes, SHA-256 6def0888f7348b80b640133f7d4ba5ba5237266a920e99f0def448e27422966c, CRC sin error y manifiesto 1/1. No se ejecutó ningún vector Native. El harness ahora fija explícitamente el commit de aceptación Stage06 43896da32756e44aaa4cbf736844420bd52cb02f y usa fetch-depth 0; el blob padre esperado sigue siendo 1ced0651216db0a72194e0c633aa08ba10f518da.

### Siguiente secuencia: Stage08 / DISCOVERY04

El árbol rastreado de WAT+Español y la búsqueda dirigida en Library no aportaron un contrato Stage08/DISCOVERY04 específico de esta rama. Los resultados de otras ramas se excluyeron deliberadamente. NEXT es recuperar el contrato original de WAT+Español; no crear un stage ni cambiar código por analogía.

## Etapa 8 — DISCOVERY04 (ACCEPTED_EXPECTED_RED)

Se conectó al camino real `sauce_wide → init_m → build_stones` la mutación secuencial `mutateStonesWrong`. El builder copia la fila anterior y modifica la fila nueva in-place, de modo que cada escritura alimenta la siguiente. El gate Native comparó las 230 celdas y todos sus limbs: 230/230 coinciden con el legacy; frente al oracle normativo, 224 divergen en 45 filas y seis coinciden. La fila semilla quedó intacta (5/5) y seis canaries permanecieron intactos. La reversión del delta reconstruye exactamente el Stage07 parent. Stage08 queda aceptada como descubrimiento EXPECTED_RED, no como algoritmo correcto.

Evidencia: run 47897623451, job 146904355683, artifact 16093967810, SHA-256 `65ff8844ef2a27a740c60156a91a44e78612b5036db63eb41feb1ead8384efe3`. El ZIP descargado coincide con el digest de GitHub; todas las entradas de SHA256SUMS verifican. El gate ejecutó 55 comandos Native, כולם exit 0 ו־stderr ריק. Stage03–Stage07 se revalidaron en snapshots históricos exactos; el Stage02 semantic job pasó 111 Native y 83 oráculos BigInt.

Los workflows automáticos históricos Stage03, Stage05 y Stage07 también se activaron al cambiar el source, pero fallaron únicamente en sus pins de blob históricos antes de ejecutar Native. No se usaron como evidencia de regresión; el workflow unificado reejecutó esos gates en sus snapshots exactos y todos pasaron.

## Etapa 9 — PATCH04 (READY)

NEXT: conservar `mutateStonesWrong` sin cambios; copiar los cinco valores `old` a un snapshot; ejecutar la llamada legacy real sobre la fila clonada; después sobrescribir las cinco salidas mediante fórmulas que lean exclusivamente el snapshot. No eliminar ni corregir la función legacy. La aceptación requiere 230/230 salidas normativas, comprobación independiente del legacy, snapshot exacto, canaries, compilación/validación del DUT y regresiones históricas.


## Etapa 9 — PATCH04 (IMPLEMENTED_NATIVE_PENDING)

Se implementó el wrapper PATCH04 en el camino de producción. Para cada fila nueva se copian primero los cinco valores old a cinco celdas aisladas, se ejecuta exactamente una vez mutateStonesWrong sobre el clon y después se sobrescriben las cinco salidas con fórmulas que leen exclusivamente el snapshot. La definición de mutateStonesWrong se conserva byte por byte respecto de Stage08; el reverse-diff del source elimina únicamente el bloque de snapshot, el wrapper y el cambio de llamada en build_stones para reconstruir Stage08 exactamente.

El snapshot ocupa las celdas alineadas 5056–5375, fuera de TMP0..TMP7. Se añadieron dos canaries de frontera, para ocho en total. El gate independiente verifica el legacy 230/230, la salida normativa 230/230, snapshot 225/225, semilla 5/5, módulo 1/1 y canaries 8/8; compila y valida tanto el DUT como el probe con WABT y ejecuta con WasmKit 0.1.6 bajo 30 s/1 GiB por comando.

El contrato y workflow quedaron preparados. No hay todavía evidencia Native/CI de Stage09 ni aceptación de la etapa. NEXT es adjudicar el run/job completado, sus logs, SHA y artifact; las regresiones Stage03–Stage08 se ejecutan sobre snapshots históricos exactos.
