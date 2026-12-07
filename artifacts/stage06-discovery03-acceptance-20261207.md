# Stage06 — DISCOVERY03: aceptación como RED esperado

**Proyecto:** PC-BRANCH-WAT-SPANISH  
**Rama:** WAT+Español  
**HEAD adjudicado:** 8f62509fcb6aa8dcc1e09ef153ec3ae1beab07ee  
**Padre de la implementación DISCOVERY03:** aa199f148bfb127509627896b3ffe73ce54dd740  
**Blob de src/calendar_production.wat:** 1ced0651216db0a72194e0c633aa08ba10f518da  
**Decisión:** ACCEPTED_EXPECTED_RED. No es PATCH03 ni una aceptación GREEN del cálculo de distancia.

## Contrato adjudicado

Con F = -15055671 y M = 2^127 - 1, el oráculo entero independiente define:

- tag(d) = 2·|d-F| + [d ≥ F].
- counts(c,t) = [tag(c), tag(t), |t-c|+1, SAVE(tag(c)+tag(t)), direction(t,c)].
- La hipótesis histórica ensayada por DISCOVERY03 usa |tag(c)-tag(t)| como tercer campo.

Los diez pares cubren igualdad, ambos sentidos, ambos lados de la fundación, cruce de la fundación y extremos signed-i64. Los controles coincidentes son before_adj, before_rev y after_adj; los siete casos restantes son RED esperado. Los cinco campos se comparan por longitud y todos sus limbs.

## Runs naturales y evidencia

| Gate | Run / job | Artifact | Resultado |
|---|---|---|---|
| DISCOVERY03 | 47781732781 / 146502065481 | 16042444017 | 7 RED esperados, 3 controles GREEN; 10/10 vectores legacy exactos |
| PATCH01 regression | 47781732616 / 146502064583 | 16042367477 | 3 legacy RED, 4 controles; wrapper SAVE 7/7 GREEN |
| PATCH02 regression | 47781732514 / 146502064559 | 16043355598 | 4 legacy RED, 3 controles; wrapper 7/7 GREEN |
| Canonical Names Lock | 47781732595; verify 146502065351, semantic 146502066084 | sin artifact | ambos jobs SUCCESS |

Los cuatro runs naturales quedaron completed/success, intento 1, sobre el HEAD adjudicado. No se despachó ninguna repetición.

### Integridad de ZIP y pruebas de reversión

- DISCOVERY03: 94.626 bytes; SHA-256 2b29a07e9afcbce636ddc473b616d18e705d4cf74537cd37a843909fbcc930e9; CRC 53/53; manifiesto 52/52.
- PATCH01: 96.700 bytes; SHA-256 759df91377c83eab7e643084db0ccdf64592f2a13e28ad718b1cc8ea9c8493f1; CRC 69/69; manifiesto 68/68.
- PATCH02: 158.674 bytes; SHA-256 7e165465d310fbd309376165aa729c038abd9e4bd499e05304d33a8cada85cbb; CRC 76/76; manifiesto 75/75.

Los tres identity.txt coinciden exactamente con HEAD, run y attempt. No hubo errores CRC ni discrepancias de manifiesto. Los registros de comandos fueron 22/22, 30/30 y 32/32; todos los procesos terminaron con exit 0 y stderr vacío.

La reversión independiente de DISCOVERY03 reconstruye byte por byte el blob Stage05 eec2dcfb608bf6ac8947e226fd9a47e279800d9e. La reversión encadenada de PATCH01 reconstruye el blob inicial de producción 6139ce8dab95ed36dc403541b114785d47904d1d. PATCH02 se revirtió exactamente desde Stage06 a Stage05 y desde PATCH02 a Stage04. Los tres probe overlays se reconstruyeron y eliminaron exactamente; ninguno altera el DUT rastreado.

### Regresiones y locks anteriores

- PATCH01: el legado conserva 3 RED y 4 controles; SAVE permanece GREEN en los siete casos, con comprobación exacta de valor y longitud.
- PATCH02: el legado conserva 4 RED y 3 controles; el wrapper GREEN en siete pares conserva los cinco campos.
- Canonical Names Lock: verify SUCCESS; semantic SUCCESS. El log fija tests/normative_selector.wat SHA-256 18e2c15a142b3a262ff38a1e084d86bdc1a139ce030b0318f279dbcdb23f8980, con 111/111 casos Native y el paso de 83 oráculos BigInt exactos.
- Stage01: el árbol Git recursivo 7365f6b3822c18261a7c989a1f60ee52711d4d27 contiene 292 entradas y no está truncado. Se verificaron 56/56 blobs de registros y las 14/14 fuentes distintas de la matriz; no hay faltantes ni discrepancias. El blob agregado bd33a996bc4811cbf1490bc6300e056f5b076cad corresponde a artifacts/stage01-verification.log; la matriz Stage01 tiene blob 0f2fcc3943827dfa7fed1137996fa1585f21e304.
- El receipt dirigido de Stage01: run 47620875384, job 145991434745, artifact 15975716394, SHA-256 ZIP d2cdf9db4a2e9f5244404e18c65b77b8f63cc1f0cf23e64e07f722a13c93ba61, 6.089 bytes, CRC 12/12 y manifiesto 11/11. Su identidad es c7f2bbdbdf419008ed1b727864a4a777495a6b3e / 47620875384 / 1. El resumen clasifica el receipt como RECONSTRUCTED_CONTEXT_NOT_ORIGINAL: 56 registros, 49 comandos únicos, una invocación Native nueva que cubre las filas 25 y 54 idénticas. No se repitió SAVE y no se convierte evidencia reconstruida en histórica.

La matriz original permanece intacta como registro histórico; el receipt separado adjudica las dos filas dirigidas como TARGETED_NATIVE_RECEIPT_PASS. Stage01 queda reconciliado sin 56 reruns.

## Alcance y límites

Se acepta únicamente Stage06/DISCOVERY03 como descubrimiento RED esperado. No se afirma que la distancia esté corregida, que el calendario completo se haya ejecutado, ni que exista una nueva aceptación de Stage02 o una resolución B09.

El commit 9e794935a8657185768d12b9bc7843c5462980ee de la autorización inicial de entrada de producción es ancestro de este HEAD: comparación ahead_by=11, behind_by=0, merge-base igual a ese commit. Su texto «Stage02 no aceptada / Stage03 no abierta» describe el estado en aquel commit y no reemplaza el estado posterior de esta rama. No se restauró su blob histórico como HEAD.

**NEXT:** Stage07/PATCH03: preservar oldDistance como legado invocable y corregir el tercer campo mediante la distancia cronológica, con oráculo independiente y regresiones PATCH01/PATCH02.
