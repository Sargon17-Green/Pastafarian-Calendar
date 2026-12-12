# Stage12 / DISCOVERY06 — acta de aceptación

PROJECT_ID=PC-BRANCH-WAT-SPANISH
ETAPA=12
CLASIFICACION=ACCEPTED_EXPECTED_RED_RECONSTRUCTED
SHA_PROBADO=479c3d285384da3cb9074a1f1ac3bb47e1dcdbd0
BLOB_DUT=9e4de2af05f35edaf581aae1d77141c009cde6c0
SHA256_DUT=28c4929a9811ad885ef59ed20b1f1a6574c36e62c50b852991b5c5913c2efdef
RUN=48977706472
ATTEMPT=1
JOB_NATIVE=150643245434
JOB_VERIFY=150642908406
JOB_SEMANTICO=150642908729
ARTIFACT=16618381010
ARTIFACT_BYTES=87912
ARTIFACT_SHA256=68ca08382d0bffe9ed8dc063bc77e64dc281022e40547cefb770b39717cc90c4

El run concluyó SUCCESS; los tres trabajos requeridos SUCCESS. Checkout exacto, WasmKit 0.1.6 y WABT 1.0.34; cuatro comandos de compilación/validación y doce grupos Native exit0, stderr vacío. Se descargó el ZIP real y se comprobó SHA256, CRC 42/42, manifiesto 41/41, identidad exacta, blob DUT y fixture 578203bc67a8172b5f3944a7238b63e90c09e398, matriz Stage01 0f2fcc3943827dfa7fed1137996fa1585f21e304. Se reconstruyó el DUT original retirando el sufijo de sonda: igualdad de bytes. La auditoría independiente volvió a interpretar las 12 salidas brutas, comparó las 138 sextuplas con la fórmula y confirmó 127 controles visibles, 3 lecturas del hueco, 8 ocultas desplazadas, siete ranuras distintas; doce indicadores de inmutabilidad de 868 palabras por grupo. Sin traps. La ejecución verificó 56 fuentes y 56 registros Stage01. Regresión semántica canónica SUCCESS (111/111 Native y puerta BigInt ejecutada). No se repitió Stage11 sobre el SHA anterior.

La reconstrucción reproduce la lectura directa exigida por DISCOVERY06, pero no afirma que existiera una función histórica autónoma ni que el DUT aceptado tuviera este fallo. El hueco contiene marcas de la sonda, no valores históricos. $prior ya implementaba el mapeo oculto de PATCH05. No se modifica su semántica. Stage11 permanece ACCEPTED_GREEN. La decisión 13 habilita Stage13/PATCH06, con contrato original: conservar legacyPrior que solo lee dropStore[i-back]; delegar ranura positiva al legado y ranuras 0..-6 a hiddenK=1-slot. Se formalizará la llamada al legado, sin deshacer PATCH05. B09 independiente; sin main, fusión ni publicación.

Pruebas: https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48977706472
https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48977706472/artifacts/16618381010
