# Etapa 55 · Auditoría independiente en curso

Base `72b7bc08d6147319d55eb99968263711bf4e20be`. Rigen el §14 (55 requisitos de cobertura, 14 grupos de auxiliares y 15 propiedades de fiabilidad) y los 35 invariantes del §15. Se mantiene la prohibición de modificar producción excepto ante un defecto demostrado. No cabe aceptar con un defecto pendiente, una comprobación sintética presentada como conversión real o un resultado fuera de presupuesto. La decisión 8 solo se aplica al terminar. B09 conserva su tratamiento independiente.

## Fallo de la caminata

Módulo exacto del ZIP 16672278486 en la ruta publica/calendar_production.wasm, compilado desde el objeto `e32aac476c91a8f1bc40ac21888e448eaf0fc23e`. Ejecución local con Node 24.24.0, límite de 180 s y 1 GiB de RSS muestreada, sin concurrencia. Véase el [registro](stage55-limite-20261213.json). La primera consulta de largo recorrido se detiene por una trampa en w_alloc desde previous_year_wide. Tiempo 141,336 s, RSS máxima muestreada 42065920 bytes. El estado permanece en 1. Las seis lecturas posteriores se rechazan. No se entrega respuesta parcial.

El intervalo reservado a enteros amplios mide 48999936 − 48000000 = 999936 bytes. Cada paso guarda una tabla de 3840 bytes además de sus enteros. Sin liberación caben como máximo 260 tablas, incluso ignorando el resto. Con días de cálculo −15055671 y objetivo −16655671 se requieren al menos 276 pasos por el techo anual de 5778 días. Es imposible resolver el caso con el uso actual del montón.

El oráculo separado de la rama generó secuencialmente 379 registros, desde 5000 hasta 4622, y reconstruyó el tejido por orden de día. Resultado esperado [4622, 8, 220, 14, 19]. Tiempo 5,660 s, RSS 91222016 bytes, con 90 s de CPU, 120 s de reloj y 768 MiB. La prueba no recibe valores del motor.

## Condiciones de reparación

Conservar los cinco campos de cada año antes de recuperar temporales y verificar ambas direcciones, sin saltos. No aumentar los límites. Exigir el mismo caso público, el tejido completo, trazas independientes de las transiciones, consultas de integración y regresiones del nuevo objeto. La recuperación de temporales se distingue de la reducción de costes del recorrido. No sustituir el orden de las operaciones de la referencia. Tras resolver este defecto faltará completar los demás requisitos, incluidos años 1, 0 y −1, aislamiento, fallos recuperables y revisión lingüística.
