# Etapa 48 · DISCOVERY24 · ACCEPTED_EXPECTED_RED_DUT

SHA probado `c14eb41eeaa0c355cdc5afba532516eee9e44a3a`. [Ejecución 49001050292](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49001050292), intento 1, [trabajo 150717684197](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49001050292/job/150717684197). [Artefacto 16628062782](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49001050292/artifacts/16628062782), 123873 bytes, SHA-256 `a7423e416765a6dab8d6f73837b4952c9f29ecd7ec4e96c2f90a601c408c244c`.

Blob 83bbf2d431b9b5a915ac2570a0862a114741e167. Se verificaron los registros de nombres 150717642633, semántica 150717642936 (111/111) y ejecución nativa. ZIP descargado e identidad y resumen SHA-256 cotejados. CRC 108/108, manifiesto 107/107. Se comprobaron las salidas de 49 comandos y la matriz 56+56.

Se acepta el diagnóstico rojo. La hipótesis diaria reconstruida conserva todos los cupos, pero devuelve 24 tejidos ilegales y 17 legales de rango equivocado. Acierta en 3 controles. Independientemente, el motor real falla el orden cronológico del anexo A §19 en 13 de 44 casos, incluidos los tres de 252 días. Con longitudes (4,4,4), primera respuesta 651 y paso +1, N=1301, pide 651 y devuelve 641. Se comprobaron los 1316 días, las seis guardas por fila y ambos rangos por inversión. El cierre por subconjuntos que también modelaba el oráculo histórico no puede certificar el orden de los sufijos. Los registros anteriores se conservan con su alcance original.

En el extremo de 5778 días se midió el solapamiento entre las reservas de las filas y la zona de metadatos. El desplazamiento sintético 125 pasó de 5250 a 1 al escribir en el bloque de rangos. Esto demuestra el alias en memoria, sin atribuirle una fecha real. PATCH24 debe eliminarlo, separar las reservas, mantener el orden diario hasta el último día y permitir el legado solo por igualdad completa.

B09 independiente. Sin cambios en main, fusión ni publicación.
