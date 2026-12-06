# Stage03 / PATCH01 — SAVE (2026-12-06)

Proyecto PC-BRANCH-WAT-SPANISH. Base 614bc0edeee267c6acfe24aada8768093d912c5c; Stage02 aceptado por reconstrucción autorizada, no evidencia histórica original. Se conserva el bootstrap neutral y el oráculo.

El único delta WAT separa el antiguo resto (divmod y copia incondicional de TMP6) en oldRemainder invocable dentro del módulo. SAVE llama al legacy con TMP6 como destino y conserva exactamente la selección anterior M/resto. La autocopia TMP6 es segura: copy obtiene longitud, set_len solo escribe cabecera y copia cada miembro a sí mismo. No cambia la ABI pública ni los llamadores de save_big.

Contrato positivo: M=2^127-1; SAVE(x)=1+((x-1) mod M). Sondas independientes calculadas con enteros Python, base 2^30; se comparan todos los miembros y longitud. Legacy debe producir RED normativo para M,2M,3M, y GREEN para M+1,1,M-1,2M+1; SAVE debe producir GREEN en los siete. Las sondas se añaden a copia temporal del mismo WAT sin mutar funciones; reverse diff exacto respecto a base. WasmKit 0.1.6 fijado, WABT, 30 s/1 GiB AS por comando. Se conserva stdout/stderr, código de salida, identidad, fuentes y manifiesto.

Regresión afectada: repetir únicamente el gate de producción de cinco campos, tejido completo, seis centinelas y ABI sobre el nuevo blob, no sobre el SHA ya aceptado; 180 s/1 GiB RSS muestreado y oráculo independiente congelado. Los demás módulos no modificados conservan sus locks y evidencia Stage01/02. El marcador LAST_COMPLETED_STAGE permanece 2. Native, regresiones y Stage03 aceptación pendientes. No main, merge ni release.
