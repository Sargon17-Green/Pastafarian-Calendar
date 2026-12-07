# Stage07 — PATCH03: aceptación GREEN

**Proyecto:** PC-BRANCH-WAT-SPANISH  
**Decisión:** ACCEPTED_GREEN  
**HEAD de evidencia:** a7ceec865eeddb94fe3132f2bc4bba52101c383e  
**Blob de producción:** a3b0f1be457613f13336400279a4b701e8fbc101  
**Padre Stage06:** commit 43896da32756e44aaa4cbf736844420bd52cb02f, blob 1ced0651216db0a72194e0c633aa08ba10f518da

## Resultado funcional

PATCH03 conserva oldDistance como función legacy invocable y sin modificar. patchedDistance calcula la distancia cronológica a partir de los días originales, sustituye la magnitud histórica solo cuando difiere y añade uno. La llamada nueva se limita al tercer conteo.

El probe paired compara los cinco campos completos y todos los limbs contra un oracle Python de enteros independientes. Resultados:

| Comprobación | Resultado |
|---|---:|
| Legacy que reproduce exactamente la hipótesis histórica | 10/10 |
| Legacy divergente frente a la norma | 7 RED |
| Controles legacy coincidentes | 3 GREEN |
| patchedDistance / work_counts_wide contra la norma | 10/10 GREEN |
| Casos donde patched difiere de legacy en el tercer campo | 7 |
| Casos con los otros cuatro campos exactos | 10/10 |

La matriz incluye before_adj, before_rev, after_adj, equal, before_gap, after_gap, cross, cross_rev, extreme y min_before. El extremo cubre signed-i64 completo. La semántica corregida del tercer campo es |t-c|+1; la prueba no deriva el oracle del código WAT.

## Gate Native y artifact

- Run: 47881751991; job: 146848046664; attempt: 1.
- Artifact: 16085619233.
- ZIP: 103.957 bytes; SHA-256 `18d619fed13e4f0da3e8d81c5d64d45b1a36168b74dd653621596856808a10bd`.
- 93 entradas ZIP; CRC comprobado sin errores.
- Manifiesto: 92/92 archivos con SHA-256 coincidente.
- identity.txt: HEAD a7ceec865eeddb94fe3132f2bc4bba52101c383e / run 47881751991 / attempt 1.
- cases.jsonl: 42/42 registros; todos passed, exit 0 y stderr vacío.
- Source SHA-256: aad313f5ac92680e593c47a20034e09fd9fc54ae8d96fbfb081afd8c9e1e0f45.
- Parent SHA-256: 3d4d8b62b8cb25b41ccf5fbde420c710177c25d4916d2eb77bcb4bbad6ce42da.
- Probe WASM SHA-256: 1024da8c27c3e9f0f130d485aa4688646d774c263713ac5caaaa5c30ea68001f.

El gate compiló y validó el DUT rastreado exacto, además del overlay. La reversión PATCH03→Stage06 es byte por byte exacta y la eliminación del overlay reconstruye el DUT original. La prueba no alteró el árbol rastreado.

## Regresiones obligatorias

Los dos gates históricos corrieron sobre el mismo blob de producción a3b0f1be457613f13336400279a4b701e8fbc101. Sus commits de evidencia son anteriores a la corrección del pin de padre del harness; el código de producción no cambió entre ellos y el HEAD final.

| Gate | Run / job | Artifact / SHA-256 ZIP | Integridad y resultado |
|---|---|---|---|
| PATCH01 regression | 47880597071 / 146843941796 | 16085059505 / `82ca3656f4df84a0ef75670df44526326bf912b4b96a8053ece7da78670eaaf5` | 69 entradas CRC OK, manifiesto 68/68; 30 comandos; 3 RED + 4 controles; wrapper 7/7 GREEN; reversión Stage07 exacta |
| PATCH02 regression | 47880597156 / 146843940211 | 16088196023 / `850cccd053dfe02f042c1e419dd10c6c2dac382e187482cf25beb6394c408e90` | 77 entradas CRC OK, manifiesto 76/76; 32 comandos; 4 RED + 3 controles; wrapper 7/7 GREEN; reversiones Stage07 y Stage06 exactas |

Ambos artifacts tienen identity y manifiestos verificados. PATCH01 reconstruye el source Stage07 con Git blob a3b0; PATCH02 conserva tracked-stage07.wat con el mismo blob y tracked-stage06.wat con blob 1ced.

## Canonical Names Lock

Run 47881751927, HEAD a7ceec865eeddb94fe3132f2bc4bba52101c383e:
- verify job 146848047991: SUCCESS.
- semantic job 146848048861: SUCCESS.
- 111/111 casos Native y paso de 83 oráculos BigInt exactos.
- Lock de selector normativo y hash verificados.

## Incidencias de infraestructura, no algorítmicas

1. Run 47880597636: falló la descarga del instalador incorrecto antes de compilar. Artifact 16086197852, SHA-256 e8a06da29370d3f8ec5d00b9950d3a98006b357c1933f1c1ed7c34448064f9e7, 372 bytes, solo identity y manifiesto.
2. Run 47881145287: WasmKit 0.1.6 se instaló correctamente, pero el harness leyó HEAD^ después de un commit adicional de workflow y encontró el blob PATCH03 en vez del padre Stage06. Artifact 16086797272, SHA-256 6def0888f7348b80b640133f7d4ba5ba5237266a920e99f0def448e27422966c, 370 bytes, solo identity y manifiesto.

Ambos fallaron antes de ejecutar vectores Native. Se corrigieron respectivamente el instalador (WasmKit 0.1.6 con SHA fijado) y el pin del padre (commit Stage06 explícito, fetch-depth 0). El tercer run natural completó el gate; no se repitió una prueba algorítmica fallida.

## Límites y siguiente paso

Stage07 queda aceptado GREEN. No se ejecutó el calendario completo; no se modificaron main, merge, release, Stage02 ni la decisión B09.

La secuencia siguiente es Stage08/DISCOVERY04. No se encontró un contrato específico WAT+Español para esa etapa en el árbol de esta rama ni en la búsqueda dirigida de Library. No se utilizarán contratos de otras ramas. NEXT: recuperar el contrato original de WAT+Español antes de cambiar código. Esto es una tarea abierta, no una declaración de bloqueo.
