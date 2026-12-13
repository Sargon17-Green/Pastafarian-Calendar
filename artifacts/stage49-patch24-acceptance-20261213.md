# Etapa 49 · PATCH24 · ACCEPTED_GREEN

Fecha de adjudicación: 2026-12-13. SHA probado `eb13d1974d0c4a6cd85d0b186f731648a268a758`, base `ee221344c9cad0fb25e67e68a0ddda68745302c2`. Blob DUT `986fedf5b1bc17ee5634e193e6fe7eacd2d69515`, SHA-256 `58c9b6fc12015d3c3e590bc82d0869d7f23088634a9ad5f867a351e3ea9a0dba`. Reversión independiente del delta reproduce los bytes de la base, blob `83bbf2d431b9b5a915ac2570a0862a114741e167`, SHA-256 `57e8d847ccf938a2135ab6d7c323e117f177491217f8ba719887f4d89d3fd6d3`.

[Ejecución 49001304160](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49001304160), intento 1, [trabajo 150718503030](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49001304160/job/150718503030), nombres 150718454932 y semántica 150718455204: SUCCESS. Se leyeron los registros brutos y se cotejaron SHA, etapa, identidad, blob, salida de Native y digest de subida. [ZIP 16627988444](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49001304160/artifacts/16627988444): 2440138 bytes, SHA-256 `7b0a79acd2dd17ca58468dc02d84ced3c1de9d0cc985a445697124d5303b80cd`, CRC 2935/2935, manifiesto 2934/2934 sin entradas omitidas. 1414 comandos con código 0 y resultado correcto, 1358 salidas de valores cotejadas con stdout bruto; los i32 negativos se interpretan por sus bits cuando corresponde. Matriz de 56 fuentes y 56 registros comprobada por blob contra ambos árboles Git y su matriz fija.

Se recontaron de forma independiente las continuaciones por estados de usos, se verificó el rango inverso de los 44 tejidos y se reconstruyó el legado diario por rotación. Se cotejaron con las salidas nativas los 1316 días, los 41 reemplazos y las tres coincidencias del legado; las 13 palabras del cierre anterior son de rango equivocado. Tres casos de 252 días incluidos. Las seis guardas por tejido y la reserva sintética pasan: desplazamientos 124,125,137 conservan 5208,5250,5754 tras escribir en el bloque; filas A y B y arena separadas. Cota de memoria 680858068 bytes frente al techo de 805306368; no constituye una ejecución de un tejido de 5778 días. La consulta única a sello 32 y la conservación de respuesta y dirección se verificaron estáticamente en el punto de llamada; el contraste usa entradas sintéticas y no afirma una prueba pública completa. No se modificó el DUT durante la adjudicación.

| Regresión histórica | Ejecución | Trabajo | Artefacto | Bytes | SHA-256 | CRC | Manifiesto |
|---|---|---|---|---|---|---|---|
| PATCH01 | 49001304138 | 150718453857 | 16627972341 | 97551 | c2debb4c09c98f553da0942cbba5c58f94ce118ef3323a025f889ae2016a4602 | 70/70 | 69/69 |
| PATCH02 | 49001304127 | 150718453466 | 16628635147 | 184468 | 7bdab82f39bd8edddb94635537653850c10b23a03425ff77d47942cdf30251ab | 78/78 | 77/77 |
| PATCH03 | 49001304125 | 150718453760 | 16627319533 | 104314 | e9b264e5c4b8f9bec2aeca8dda2c5d71d69ce57d54c1d5b8508409e5ae5d5962 | 94/94 | 93/93 |

Los tres registros de trabajo y los ZIP se verificaron por separado, con identidad de la ejecución y manifiestos completos: 104 comandos y 96 salidas de valores. Los resultados históricos no se confunden con los del candidato. Ninguna ejecución repetida.

Siguiente etapa canónica: 50 / DISCOVERY25, sin afirmar que exista un fallo histórico en el resolvedor actual. B09 independiente; sin main, fusión ni publicación.
