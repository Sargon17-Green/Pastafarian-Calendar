# Etapa 28 · DISCOVERY14 · ACCEPTED_EXPECTED_RED_RECONSTRUCTED

SHA probado `38c7f06f6c55c4a3d21ffa90fb0e0d72ecb073e0`. [Ejecución 48993091676](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48993091676), intento 1, [trabajo 150691967847](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48993091676/job/150691967847). [Artefacto 16623999700](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48993091676/artifacts/16623999700), 163467 bytes, SHA-256 `c06c2f85215f683ab91165fe2adcad079205b6b13dd0bee1649db5ca8577f480`.

Blob 33dd85cf8d540bbee34e8362c2bb70c6816be52d. Se verificaron los registros de nombres 150691920197, semántica 150691920571 (111/111) y ejecución nativa. ZIP descargado e identidad y resumen SHA-256 cotejados. CRC 286/286, manifiesto 285/285. Se comprobaron las salidas de 138 comandos y la matriz 56+56.

Se acepta el diagnóstico reconstruido. Al aplicar solo el prefijo corto a N>M se observaron 94 límites cero. Cada respuesta del anillo es positiva. Basta ese testigo para descartar la ruta corta en esos casos sin ejecutar una búsqueda imposible. El despachador actual ya elige correctamente en los 134 casos, con 40 controles cortos y 94 amplios. Coinciden los 20 rechazos amplios, los dos recorridos adicionales desde el cuenco 4 a través del sello 32, el cursor, la potencia, las cifras comprobadas, las entradas y los centinelas. Los dos recorridos integrados forman parte de los 134 casos. No se observó fallo del despachador.

Al auditar el ZIP se corrigió en el verificador externo la condición de minimalidad para N=1, que por definición comienza con una posición. Se releyó el mismo ZIP, sin repetir la ejecución ni ajustar el oráculo o el DUT. La auditoría recompuso las cifras en orden inverso y calculó directamente la distancia de rechazo. Continúa PATCH14.

B09 independiente. Sin cambios en main, fusión ni publicación.
