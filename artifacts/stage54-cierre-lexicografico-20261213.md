# Etapa 54 · Corrección aislada del oráculo de cierre

El primer candidato `d1586a07c749a3e799af43d5701336276c367362` falló en [49104640615](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49104640615), trabajo 151050388382, intento 1. Nombres y semántica correctos. ZIP 16672146950, 76462 bytes, SHA-256 `c4579544b5f3a16cabe311bb0913bdc08d76e3cb270f8e908a7435cee45eb1cb`, CRC 13/13, manifiesto 12/12. El módulo compiló y pasó la validación. La primera comparación de tejido completo falló antes de completar una consulta de la batería. Salida 1, 5,884 s, RSS muestreada 544976896 bytes. No fue un límite de recursos.

El §19 del anexo A de 06-implementation-prompt.md, líneas 2805–2813 y 2890–2926, exige orden creciente del identificador de mes en cada día. El antiguo oráculo de la etapa 2 cambia a subconjuntos descendentes tras la última apertura. PATCH24 ya conserva el orden diario. Se mantiene intacto el oráculo anterior para reproducir ese antecedente. En un proceso independiente se sustituye solo su rutina de cierre, sin usar valores del motor. Se mantienen todas las comprobaciones públicas y límites. La prueba directa de siete familias enumera 140 sufijos válidos. El nuevo cálculo reproduce los 140 y el orden por subconjuntos discrepa en 98.

## Cálculo independiente

Si S es el total de las multiplicidades restantes hasta el mes j y c la del mes j, la última de esas S posiciones pertenece a j. Las otras c−1 se eligen entre S−1 posiciones. En un bloque de B palabras, las que comienzan por un mes inferior a j son exactamente B·(S−c)/(S−1). Esta razón resulta de fijar la primera posición fuera de las c−1 elegidas. Los meses inferiores mantienen su orden relativo y su número de posibilidades es común a todos los subconjuntos. La división se comprueba sin resto. Se desciende por bloques acumulados y se conserva el rango residual hasta el último símbolo. La primera y la última aparición conservan su orden.

| Año | Primer día distinto desde 1 | Histórico | Cronológico | Días distintos |
|---:|---:|---:|---:|---:|
|4999|192|24|14|3816|
|5000|256|31|34|3906|
|5001|247|32|13|5209|

Estos son contrastes de ambas enumeraciones a partir del rango y las longitudes del oráculo independiente. Para aislar la causa se leyó también el WASM exacto del ZIP, SHA-256 `d1c37b912ef6825fdabd213ed1a6d2ac51cb8a041e5b36dcc21ad648f352f312`, en una instancia nueva con Node. Al cierre de 4999 coincidieron las 4126 posiciones con el nuevo oráculo. SHA-256 del tejido en palabras de 32 bits de menor peso primero `60ae0657ae440dc4a2a8fff1545d7f247483f873275f5f50a480e150c02c5701`. Se observaron 29 salsas, 1334 gotas, 348 agitaciones posteriores, 16 aciertos y 25 inserciones de puertas. Este diagnóstico no acepta la integración.

## Regresiones históricas preservadas

Las tres ejecuciones sobre el primer candidato fueron correctas. Comprobados SHA, intento 1, trabajos, registros, digest de carga, CRC, manifiestos y salidas. El motor candidato se conserva byte a byte. Los trabajos utilizan la revisión histórica 2471be3a6c1475c8e8293eb93add7efc22c1d91c. No se repiten en la corrección de pruebas.

| Ejecución | Trabajo | ZIP | Bytes | CRC | Manifiesto | Salidas | SHA-256 |
|---|---|---|---:|---:|---:|---:|---|
| 49104640592 | 151050337449 | 16672091872 | 97552 | 70 | 69 | 28 | `01ef777167e04a1f68b5e94868c479628638fd0cdd2309306794052d4facca94` |
| 49104640638 | 151050337429 | 16672191516 | 184467 | 78 | 77 | 28 | `ebb753c5e563076105e62f347fb02747bffeff06c19ce6fd2003631bc20469dd` |
| 49104640564 | 151050337281 | 16672411731 | 104310 | 94 | 93 | 40 | `40cfa47413abd8197ad746186a825498561650f7788947b9d2c5801e87a9ba9d` |

**Estado pendiente.** La nueva ejecución debe contrastar las cinco consultas completas y las regresiones encadenadas del candidato sin cambios de producción. El ancla de pruebas es ahora el primer candidato de la etapa 54, cuyo padre es la aceptación de la etapa 53.
