# Stage07 — PATCH03: contrato de distancia cronológica

**Proyecto:** PC-BRANCH-WAT-SPANISH  
**Etapa:** 7 / PATCH03  
**Padre de código:** Stage06 HEAD 8f62509fcb6aa8dcc1e09ef153ec3ae1beab07ee  
**Blob padre:** 1ced0651216db0a72194e0c633aa08ba10f518da  
**Blob de producción propuesto:** a3b0f1be457613f13336400279a4b701e8fbc101

## Alcance

Preservar oldDistance como función legacy invocable. Añadir patchedDistance y cambiar únicamente la llamada del tercer campo en work_counts_wide. No cambiar los tags, la suma, el sentido, el ABI, el bootstrap neutral, los otros módulos ni el oráculo.

La semántica corresponde al Appendix B del contrato original:

1. d := oldDistance(tag(c), tag(t)).
2. chronological := |t-c|, calculado sobre los días originales.
3. Si d no coincide con chronological, sustituir d por chronological.
4. Añadir 1 y publicar el tercer conteo.

El dominio de entrada de esta etapa es signed-i64. Con F=-15055671 y M=2^127-1, la magnitud máxima |t-c| es 2^64-1 y |t-c|+1 cabe holgadamente en M.

## Implementación de memoria

patchedDistance escribe temporalmente SAVE(chronological) en COUNT(5). Ese slot aún no contiene el campo direction: work_counts_wide lo escribe después de calcular el tercer y cuarto conteos. No se usa TMP7 porque SAVE/DIVMOD lo utiliza internamente como scratch; compartirlo produciría aliasing.

La función legacy oldDistance permanece sin cambios. La reversión del delta nuevo debe reconstruir byte por byte el blob padre 1ced065... y restaurar la llamada directa anterior.

## Oracle y matriz

Diez pares: before_adj, before_rev, after_adj, equal, before_gap, after_gap, cross, cross_rev, extreme y min_before. El oracle se calcula con enteros Python independientes: tag(d)=2·|d-F|+[d≥F], tercer campo normativo |t-c|+1, conexión SAVE(tag(c)+tag(t)) y sentido 1/2/3.

Se exigen simultáneamente:
- Legacy exacto en los diez pares; 7 divergencias RED esperadas contra la norma y 3 controles coincidentes.
- patchedDistance/work_counts_wide GREEN 10/10 contra los cinco campos completos y todos los limbs.
- La diferencia entre patched y legacy debe limitarse al tercer campo en los siete pares divergentes; los otros cuatro campos deben coincidir en los diez.
- Reversión exacta PATCH03→Stage06 y eliminación exacta del probe overlay.
- Compilación/validación del DUT exacto y del overlay, timeout 30 s, memoria acotada 1 GiB.
- Regresiones históricas PATCH01 y PATCH02, además del Canonical Names Lock. No repetir DISCOVERY03 como gate histórico ni ejecutar el calendario completo.

La aceptación requiere los jobs naturales completados, logs, artefactos, identity y SHA/CRC/manifiesto verificados. La implementación y el smoke local no son por sí solos aceptación Stage07.
