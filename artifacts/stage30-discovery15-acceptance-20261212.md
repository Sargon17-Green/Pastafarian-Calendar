# Etapa 30 · DISCOVERY15 · ACCEPTED_EXPECTED_RED_RECONSTRUCTED

SHA probado `3e899e34a3029791b220ef817999ac790fc1a60d`. [Ejecución 48993784441](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48993784441), intento 1, [trabajo 150694155221](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48993784441/job/150694155221). [Artefacto 16624618315](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48993784441/artifacts/16624618315), 93754 bytes, SHA-256 `55be04dfa9d054c3313cf156a2aec8c7eebfde18a72df71ec1d8817533aa0d0e`.

Blob 12cce730aeb97c61f975d4bbf1c6b6db86cf1b91. Se verificaron los registros de nombres 150694124153, semántica 150694124578 (111/111) y ejecución nativa. ZIP descargado e identidad y resumen SHA-256 cotejados. CRC 70/70, manifiesto 69/69. Se comprobaron las salidas de 30 comandos y la matriz 56+56.

Los 26 días de consulta y los 26 intervalos reales coinciden con el oráculo. El modelo reconstruido F+|paso| se desvía en los 13 pasos negativos y coincide en los 13 positivos. Para +1 se obtiene 345 y para −1 se obtiene 503. También se verificaron la representación de cero, los índices de ambos sentidos, la conservación de las entradas y la recuperación del puntero de memoria. Se confirma el diagnóstico reconstruido y se conserva la implementación que ya usaba ambos signos.

La [primera ejecución fallida](stage30-discovery15-signo-20261212.md) se debió a la interpretación externa de −1. Se compararon los dos ZIP. Fuentes del DUT y de la sonda, los dos binarios, la matriz y stdout del primer caso son idénticos. La corrección cambió únicamente la codificación esperada del signo en el comparador. Continúa PATCH15.

B09 independiente. Sin cambios en main, fusión ni publicación.
