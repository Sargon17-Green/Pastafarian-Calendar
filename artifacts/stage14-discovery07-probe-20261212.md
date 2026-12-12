# Etapa 14 · Hipótesis de la tabla de molienda

Se confirmó el texto de 06-implementation-prompt.md, versión 3, líneas 709–711, 969–970 y 3621–3666. El anexo conserva un índice directo, reserva la fila cero con cuatro ceros y NONE, y usa las filas 1 a 11. Es una verificación textual de los fragmentos pertinentes. La copia previa al parche es una reconstrucción aislada. La etapa 14 conserva los bytes del motor de la 13.

## Hipótesis y criterio de refutación

Se suponía que el índice de molienda podía usarse directamente en la tabla física sin una reserva inicial. La sonda extrae de $build_visible el inicio, condición de salida, cálculo de dirección, cinco lecturas e incremento del bucle. En la segunda copia sustituye solo la expresión g−1 por g. El código de prueba WAT recoge todas las filas en variables locales, sin consumir las piedras. La comparación externa coteja la matriz congelada con los primos y tipos del anexo y las direcciones devueltas por las dos copias.

Se exige exactamente una salida por encima del segmento, en g=11, límite exclusivo 32820. La marca 777777 ocupa los campos omitidos de la traza con indicador 0. No es un coeficiente ni una lectura. Una exportación separada observa las cinco palabras vecinas, sin decidir su valor. Se comprueban también el índice físico 0, las diez divergencias con filas desplazadas, las once filas correctas, la terminación con g=12, cuatro marcas y la igualdad de las 64 palabras de 32592 a 32847 en ambas rutas. Una trampa, una discrepancia imprevista o una salida incompleta impiden la aceptación.

Se mantienen los controles de fuente, matriz 56+56 y regresiones verificadas de la etapa 13 en el mismo blob. Se compilan y validan el DUT y la copia instrumentada. Se utiliza la puerta de recursos de la etapa 12, con 30 s y 1 GiB de espacio de direcciones por comando de prueba. WABT 1.0.34 y WasmKit 0.1.6. Pendiente de ejecución y adjudicación independiente del ZIP. B09 independiente.
