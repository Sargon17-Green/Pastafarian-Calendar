# Stage08 / DISCOVERY04 — contrato recuperado y adaptación WAT+Español (2026-12-07)

Proyecto PC-BRANCH-WAT-SPANISH. Padre exacto 2471be3a6c1475c8e8293eb93add7efc22c1d91c, árbol be442f27a81957bc133ea05fe6dbe46cfc728df6, DUT src/calendar_production.wat blob a3b0f1be457613f13336400279a4b701e8fbc101. El contrato general original 06-implementation-prompt.md (2026-08-26, Library file_000000003bf881f5bee252b1c10017c9, versión 1) es el mismo que este branch ya empleó para Stage06 (artifacts/stage06-discovery03-distance-contract-20261207.md). No se ha encontrado un segundo documento histórico exclusivo WAT+Español; esta adaptación se deriva directamente del original y del DUT de esta rama, sin importar contratos ni código de otras implementaciones.

## Anclajes originales
- §9 parche 04, líneas 685–691: mutateStonesWrong actualiza in-place; PATCH futuro conserva llamada real sobre clone y sobrescribe las cinco salidas usando snapshot old.
- §10, líneas 952–970: Stage08 DISCOVERY04, Stage09 PATCH04, separados.
- §11, líneas 1014–1029: conectar legacy al camino real, demostrar divergencia esperada y conservar regresiones anteriores; no aplicar el patch.
- Apéndice B, líneas 1805–1833: seed [17,29,43,71,101], 46 filas, cinco resultados simultáneos desde old.
- Pseudocódigo de la cicatriz, líneas 3504–3528: orden exacto w,b,s,m,r, cada asignación legacy inmediatamente visible a las siguientes.
- M=2^127-1 (líneas 312–318); SAVE=1+mod(x-1,M).

## Contrato medible
Para i=2..46, sobre una copia de fila previa, mutateStonesWrong(i,S) asigna secuencialmente:
w=SAVE(w*w+3*b+i); b=SAVE(b*b+5*s+w); s=SAVE(s*s+7*m+b); m=SAVE(m*m+11*r+s); r=SAVE(r*r+13*w+m).
El oracle normativo usa exclusivamente los cinco valores previos para las cinco expresiones. La fila1 es control. La fila2 normativa [378,1073,2375,6195,10493] y legacy [378,1434,3780,9932,25047] evidencian contaminación incluso sin reducción. El cálculo host BigInt independiente completo (archivo JSON adjunto) predice 45 filas divergentes, 224/230 celdas divergentes, 6 controles coincidentes: cinco de fila1 y trigo de fila2. No es salida de WAT ni ejecución Native.

## Adaptación concreta WAT
El DUT actual llama init_m -> build_stones desde sauce_wide (línea 1053); build_stones (567–607) lee siempre stone(i-1,k) y escribe stone(i,k), así que todavía es estructuralmente simultáneo. stone(i,k) direcciona STONES=8192 +64*((i-1)*5+(k-1)); la tabla termina antes de COUNTS=24576. DISCOVERY debe copiar las cinco celdas de fila i-1 a i, invocar una función legacy separada mutateStonesWrong sobre fila i, leer/escribir esa misma fila en orden w,b,s,m,r; preservar la fila previa. Mantener helpers SAVE, bounds, ABI y el resto del motor. No introducir snapshot de corrección ni wrapper PATCH04 hasta Stage09. No modificar oracle existente ni bootstrap/catálogo.

Gate: WasmKit 0.1.6 con installer SHA fijado, parent explícito, 30s/1GiB AS por comando, checkout exacto. Compilar/validar DUT y probe temporal de sufijo reversible; iniciar M y ejecutar build_stones real. Comparar longitud y todos los limbs (base 2^30, sin truncar) de 230 celdas contra oracle legacy y normativo independientes. Exigir 230/230 coincidencias legacy, exactamente 224 divergencias normativas en 45 filas, 6 coincidencias; verificar límites/canarios, estabilidad de fila1, del ABI y de helpers anteriores. Confirmar por delta reversible que solo se altera ruta de piedras. Reconciliar locks Stage01 y evidencia PATCH01/02/03: ejecutar gates afectados sobre DUT actual o reconstrucción exacta cuando la prueba histórica exige revertir el delta; no presentar una reversión como ejecución del DUT actual. No reclamar calendario completo GREEN en DISCOVERY. Registrar SHA, run/job/attempt, raw logs, manifest y artifact ZIP.

CI anterior: run47882836717, attempt1, exact HEAD 2471be3a6c1475c8e8293eb93add7efc22c1d91c, completed success; verify146851883117 y semantic146851883970 completed success, logs consultados, demás gates omitidos, lista artifacts vacía. Sin nueva ejecución Native Stage08.

Estado: CONTRACT_RECOVERED_BRANCH_ADAPTATION_DOCUMENTED; source sin cambios, Stage08 NOT_ACCEPTED, LAST_COMPLETED_STAGE=7. NEXT: implementar únicamente legacy DISCOVERY04 y gate Native definido arriba. No Stage09, main, merge, release.
