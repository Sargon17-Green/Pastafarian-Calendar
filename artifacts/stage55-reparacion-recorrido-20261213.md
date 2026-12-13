# Etapa 55 · Reparación de la caminata anual

Base a80a87f0fd36e47d91953a705388b3e50b12b515. El [fallo reproducido](stage55-auditoria-20261213.md) mostró que el espacio temporal se acumulaba durante el retroceso. Antes de la trampa ya habían transcurrido 141,336 s para un recorrido incompleto. Este candidato corrige dos costes del mismo camino. La aceptación de la auditoría sigue pendiente.

## OPTIMIZACIÓN

Se reservan cinco enteros amplios persistentes antes de marcar el montón. Tras cada generación se copian y comparan los cinco componentes del año antes de restablecer la marca. Se conservan la fundación, cada vecino y las condiciones de apertura y cierre. En la división de un natural de hasta 254 bits por M se guardan el cociente y el resto en dos palabras de 64 bits cada uno, con propagación de acarreo y préstamo. Se mantiene la división original para los demás casos.

## EQUIVALENCIA

Los cinco valores copiados conservan signo, longitud y miembros significativos. El registro exterior no apunta al espacio recuperado. Por inducción, cada nueva búsqueda parte del mismo año que si se hubiera retenido toda la historia. El oráculo registra cada año independientemente.

En cada paso de la división descendente, el prefijo ya leído satisface p = qM + r con 0 ≤ r < M. El bit b produce 2p + b mediante el mismo doble y la misma comparación con M. Si 2r + b ≥ M, se resta M una vez y se incrementa el cociente doblado. Siempre 2r + b < 2^128 y el máximo cociente es (2^254 − 1)/(2^127 − 1) = 2^127 + 1. Los cinco miembros de 30 bits de salida se normalizan. No se elimina ningún bit, año, agitación, gota ni rechazo.

## CASOS LÍMITE

Se exigen divisiones contra la ruta anterior y BigInt, incluidos cero, vecinos de M, 2M y potencias de dos a ambos lados del umbral, más 1024 entradas deterministas. La interfaz exacta debe pasar las cinco consultas de integración con centinelas y los tres tejidos. Para c = −15055671 y t = −16655671 se exigen los cinco campos [4622, 8, 220, 14, 19], el tejido entero y las métricas. Solo en una copia instrumentada se observan además los 379 registros consecutivos del oráculo. Se verifican también las matrices y las regresiones de las etapas anteriores para el nuevo objeto.

## SEGURIDAD

Cinco miembros ofrecen 150 bits, por encima del intervalo de los dos días i64 y sus vecinos. Se comprueban capacidad y separación de las áreas. El espacio de observación empieza en 47000000 y termina antes de 48000000. Se conserva el techo de 768 MiB de memoria lineal, sin aumentar el montón. Procesos nativos secuenciales de hasta 180 s y 1 GiB de RSS muestreada. Oráculo largo limitado a 90 s de CPU, 120 s de reloj y 768 MiB. Los tres trabajos históricos conservan su motor fijado. El objeto autorizado adicional solo identifica al candidato. No hay cambio de interfaz ni de política.
