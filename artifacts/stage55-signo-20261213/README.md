# Etapa 55 · Tres años con signo

Ejecución local de la interfaz exacta en Node 24.24.0. Base 93fde10e1804a5522806433a717a6bdeec8af51b. Se extrajo publica.wasm del [archivo 16673726625](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49107312792/artifacts/16673726625) después de cotejar la identidad del envío, el trabajo, el registro, el ZIP y su manifiesto. El módulo tiene SHA-256 b4e434f371d18d71786853e4514ef78b68f583a7c9ec15ed010b1d9daea2f63d. Los tres procesos se ejecutaron en serie con una instancia nueva, un límite de 180 s, 1 GiB de RSS muestreada y 256 MiB de espacio antiguo de Node.

| Año | Día objetivo | Registros visitados | Cinco campos | Días del tejido | Segundos del proceso | Pico en bytes |
|---|---|---|---|---|---|---|
| 1 | −36375996 | 5000 | 1, 6, 1448, 6, 58 | 4617 | 89,919 | 185212928 |
| 0 | −36380976 | 5001 | 0, 8, 188, 29, 55 | 5343 | 87,424 | 263598080 |
| −1 | −36385574 | 5002 | −1, 1, 865, 43, 30 | 3853 | 78,379 | 159338496 |

El día de cálculo fue −15055671. Cada consulta terminó con código 0 y salida de errores vacía. El supervisor conservó identidad, duración, pico y estado en los recibos. El contraste incluye el registro final, los cinco campos, las dos listas de nombres, la partición, las longitudes y cada día del tejido. Se comprobó la cantidad de pasos del motor. La lista íntegra de 5002 registros de referencia pertenece al oráculo, no a una traza del motor para esos tres objetivos.

La [referencia](referencia.json) se generó antes de las consultas mediante tests/stage55_fechas.py en modo signo. Su SHA-256 es 2d021b98314b99741dbbf1fc7b4a211585fe05f839969b5c43428ae4562c81f9. La comprobación usó tests/stage55_presupuesto.py y tests/stage55_consultas.mjs. Es una prueba nativa del WAT con auxiliares de QA en Python y JavaScript. Queda pendiente resolver la admisibilidad de estos auxiliares a efectos del §2 del documento de implementación. El registro del límite anterior se conserva por separado.
