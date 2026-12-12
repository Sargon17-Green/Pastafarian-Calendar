# Stage12 / DISCOVERY06 — continuación canónica y contrato de descubrimiento

PROJECT_ID=PC-BRANCH-WAT-SPANISH
OWNER_DECISION=13
BASE_HEAD=29eec4feac97625babd5263f436675b8852bc858
STAGE11_ACCEPTANCE=ACCEPTED_GREEN
STAGE12_ACCEPTANCE=NOT_ACCEPTED
STAGE12_NATIVE=NOT_RUN

El propietario revocó el 2026-12-12 las pausas artificiales entre etapas aceptadas. Quedan 44 etapas del itinerario original de 55. Esta decisión sustituye exclusivamente las prohibiciones de abrir Stage12 tras aceptar Stage11 que constan en `DEVELOPMENT_STAGE.md`, el contrato y el acta de Stage11. Se conservan intactos los hechos, los SHA y las pruebas históricas: run48664766727, job149574872324, artefacto16463692914. No se cambia B09, producción, main ni publicación.

## Fuente y alcance

Se recuperó el texto original de 06-implementation-prompt.md de la biblioteca del propietario: §5 (líneas345–367), PATCH06 (703–708), mapa (967–968) y pseudocódigo del anexo (3605–3624). Se verificó el contenido textual; no se afirma identidad criptográfica con una copia original en bytes. La etapa 12 es DISCOVERY06; la 13 es PATCH06. La primera debe demostrar la divergencia del acceso legado que lee solamente dropStore[i-back]; la segunda, aún no autorizada por la puerta de aceptación de la 12, debe conservar ese acceso y adaptar slot>=1 al legado y slot<=0 a hiddenK=1-slot, para slot=0..-6.

El blob aceptado src/calendar_production.wat es 9e4de2af05f35edaf581aae1d77141c009cde6c0. Su función $prior (líneas721–726) ya distingue slot>=1 con $drop y slot<=0 con $hidden_patch(1-slot), por la adaptación anterior de PATCH05. $hidden_patch usa $hidden(8-k). No se puede atribuir a esa ruta un fallo histórico que no se observó ni deshacer una corrección aceptada. DISCOVERY06 debe exponer el acceso legado directo en una sonda aislada, con clasificación explícita de reconstrucción si el legado directo no existe como función autónoma.

## Puerta propuesta

- Bloquear el SHA actual aceptado y todos los blobs y fixtures de Stage11 y de la matriz Stage01; no modificar el DUT aceptado para fabricar un RED.
- Sonda WAT temporal que confronte la lectura de $drop(i-back) con $prior en slots 0..-6 y slots positivos; usar celdas marcadas distintas y centinelas de memoria sin invadir otras áreas. Comprobar límites, direcciones, contenidos exactos y ausencia de mutación. Distinguir claramente un acceso indebido, un trap y un valor divergente; no convertir cualquier fallo en RED aceptable.
- Enumerar las combinaciones i=1..46, back=1,3,7, y controles de los siete slots ocultos. Generar el oráculo independiente desde el contrato y fijar la matriz antes de ejecutar Native. Mantener la adaptación 8-k y la ruta visible. Si se usa una reconstrucción aislada, no presentarla como prueba histórica original.
- Mantener todas las puertas previas, WABT 1.0.34, WasmKit 0.1.6, 30 segundos y 1 GiB por comando, código de salida y stderr, ZIP/CRC/manifest y matriz Stage01. Adjudicar solo SHA exacto, run/job/artifact y pruebas verificadas. No abrir PATCH06 hasta aceptar DISCOVERY06.

Contrato inicial preparado; la sonda, fixture y ejecución Native todavía no se han realizado. Decisiones 11 y 13 permiten continuar su preparación y las pruebas justificadas sin una nueva aprobación individual. No se salta ninguna etapa ni se publica.
