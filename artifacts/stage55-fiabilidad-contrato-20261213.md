# Etapa 55 · Fiabilidad y coste de la consulta al año 1

El [recorrido de 378 años](stage55-recorrido-resultado-20261213.md) está verificado. Sigue pendiente la etapa 55. La primera consulta del grupo con signo se sometió al mismo límite por proceso. Para el año 1, c = −15055671 y t = −36375996, el WASM público de 49106234850 llegó al límite de 180 s en Node 24.24.0, RSS muestreada 42815488 bytes, sin salida. Véase el [recibo](stage55-tiempo-anio-1-20261213.json) del supervisor de tests/stage55_presupuesto.py, que salió con 124. No se atribuye una respuesta errónea al motor ni se extrapola ese resultado a los demás años.

El oráculo de tests/stage55_fechas.py con el argumento signo empleó 53,544 s y 197873664 bytes, generando 5002 registros. SHA-256 del JSON reproducible `2d021b98314b99741dbbf1fc7b4a211585fe05f839969b5c43428ae4562c81f9`. Los primeros 379 coinciden con el recorrido previo. Las consultas a los días −36375996, −36380976 y −36385574 tienen como referencias [1,6,1448,6,58], [0,8,188,29,55] y [−1,1,865,43,30]. Se deben ensayar por separado con el WASM exacto verificado. No se permite dar por bueno el año por la sola generación de referencias.

## OPTIMIZACIÓN

El nuevo objeto 99beef71d31d35dc0d4d815f127496e5c4da4f0f cambia solo la aritmética interna de la división euclídea. El cálculo del resto ordinario sigue en oldRemainder, incluido el caso cero antes de pasar por SAVE. Se mantiene el orden de todas las operaciones del calendario, sus preguntas, sus reintentos y las dos rutas binarias anteriores. Para M = 2^127 − 1 y dividendos de hasta 254 bits se emplea una división por cifras de base 2^127.

## EQUIVALENCIA

Al escribir n = a·2^127 + b con 0 ≤ a,b ≤ M, resulta n = aM + (a+b). El par inicial es (a,a+b). Cada corrección aumenta el cociente en uno y resta M del resto, conservando el dividendo. Como a+b ≤ 2M bastan dos correcciones. El resto final pertenece a [0,M), lo que determina de forma única cociente y resto. Se entregan ambos a la ruta histórica sin alterar ninguna regla de selección.

## CASOS LÍMITE

Prueba local contra divmod de Python, 100844 entradas, con 50483, 50359 y 2 dividendos para cero, una y dos correcciones. Se incluyen todos los vecinos de potencias de dos dentro del dominio, acarreo entre palabras y las esquinas superiores. Se exige además la comparación WAT contra el algoritmo histórico y BigInt, la consulta a 4622, las cinco consultas de integración, matrices y regresiones del nuevo objeto.

## SEGURIDAD

La suma es menor que 2^128 y el cociente no supera 2^127+1. Se propagan acarreo y préstamo entre palabras de 64 bits. Se comprueba el noveno miembro antes de seleccionar la ruta. Los demás divisores y tamaños regresan al camino previo. No cambian el techo lineal de 768 MiB, los 180 s y 1 GiB de RSS muestreada por proceso, ni los 120 s de reloj, 90 s de CPU y 768 MiB del oráculo. Las consultas se ejecutan en serie.

## Pruebas de fiabilidad

Seis consultas sin instrumentación cubren fundación, días contiguos, puerta interior y dos cruces. Se contrastan cinco campos, registros, partición, nombres, longitudes y tejido. Se exigen dos instancias alternadas, controles de acceso y rechazo de reutilización. El catálogo nativo congelado se compara con las 64 entradas por índice, en cuatro órdenes de inserción externos. La presentación no participa en el cálculo.

Solo en una copia reversible se inyectan reservas fallidas antes de modificar datos. Se comparan las entradas de cada reintento, incluidos los enteros vivos, se alternan registro y métricas, se prueba la caché interna con el mismo año y diferentes días de cálculo y se exige una trampa sin resultado ni confirmación al agotar intentos o dañar copias de validación. La interfaz pública continúa siendo de un solo uso.
