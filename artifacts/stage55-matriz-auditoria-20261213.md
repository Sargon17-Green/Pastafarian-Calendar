# Etapa 55 · Matriz de la auditoría

Las referencias a rutas de resultados se entienden dentro del artefacto del [informe de fiabilidad](stage55-fiabilidad-resultado-20261213.md). La carpeta de las regresiones de los auxiliares es `regresiones/regresion24/`. Una inyección permite probar una frontera aunque no se haya descubierto una fecha que la produzca. Se distingue expresamente ese alcance de las conversiones públicas.

## Diferenciales del §14.1

| Requisitos | Alcance y comprobación | Evidencia |
|---|---|---|
| 1–3 | Día de la fundación, días adyacentes, dos consultas que la cruzan en sentidos opuestos. Contraste de toda la estructura. | cercanas.json y referencia.json |
| 4–5 | Resto ordinario y corrección de cero, vecinos de M, 2M, acarreo y diferencias de signos. | regresiones/distancia/division.json y regresiones/basicas |
| 6–8 | Permutaciones en ambos extremos y sucesor circular al consultar la última vasija. | orden, vertidos, sucesores y captura |
| 9–14 | Dos sentidos y clases de rechazo en el anillo corto desde 1 hasta M, incluidos tamaños que no lo dividen. | parche13 y tests/stage26_discovery13.py |
| 15–17 | M+1, M², M²+1 y cifras adicionales. | parche14 y tests/stage28_discovery14.py |
| 18–20 | Las preguntas de puertas se forman por separado para ±1 y ±2. Se verifica también la propagación de acarreo. | parche15 y tabla |
| 21–25 | Longitudes 252 y 5778, rechazo individual de 5779, 5780 y 5781. Límite antes de seleccionar. | parche16, parche17 y parche23 |
| 26–30 | Apertura, primer día, puerta interna, cierre y cálculo en puerta interna. | regresiones/publica, cercanas.json, regresiones/casos.jsonl y parche21 |
| 31–36 | Auxiliares de composición y nombres para 6–17 chuletas y 3–47 meses. Límites de 4 y 123 días. | parche21, parche22 y parche23 |
| 37–41 | Tejido completo e intercalado, recuentos de familias, límites de almacenamiento, nombres sin repetición y apariciones separadas hasta el día consultado. | regresiones/regresion24, regresiones/parche25 y consultas completas |
| 42–44 | Conversiones reales en 5000, 5001 y 4999 con los tres tejidos. | regresiones/publica/native.stdout.jsonl |
| 45–47 | Se requieren tres conversiones públicas independientes con signo. | [Informe de años con signo](stage55-signo-20261213/README.md) |
| 48–50 | Caché fría, reutilización interna comprobada y dos días de cálculo para el mismo número de año. | fiabilidad.json, cercanas.json y parche19 |
| 51–54 | Correspondencia biyectiva por grupo, representación externa, cuatro órdenes de registro y conservación de los índices. | nombres.json y tests/stage55_catalogo.mjs |
| 55 | Revisión lingüística del módulo activo y de los textos incorporados. Los registros originales y las pruebas fijadas conservan su procedencia. | Revisión de comentarios y comparación binaria |

## Auxiliares del §14.2

Las 14 familias se contrastan en las siguientes capas. Las referencias a la implementación independiente proceden solo de la propia rama.

| Familia | Control |
|---|---|
| Piedras | Copia simultánea y tabla fijada, comparación de la salsa completa |
| Gotas ocultas | Almacenamiento inverso y posiciones lógicas iniciales en regresiones/gotas |
| Gotas visibles | Predecesores a distancias 1, 3 y 7 y fila centinela en regresiones/gotas y orden |
| Rondas de vasijas | Las 46 rondas en rondas y los vertidos por posición en vertidos |
| Orden de cada gota | Permutaciones y orden capturado en orden y captura |
| Vasijas tras la agitación | Doce pasos y conservación del orden de la gota 46 en captura |
| Flujos de respuestas | sucesores, parche13 y parche14 |
| Intervalos de puertas | parche15 y tabla |
| Familias anuales | Límites, desempates, recorrido y traza en parche16, parche17, parche18 y regresiones/distancia |
| Composiciones | parche21 y particiones completas de las consultas |
| Rangos de nombres | parche22 y contraste con catálogo por índice |
| Longitudes de mes | parche23 y contraste completo con el oráculo combinatorio |
| Recuento y reconstrucción de tejidos | Matrices del parche 24, enumeración independiente de 140 palabras y comparación día a día |
| Tupla de cinco campos | 867 objetivos en regresiones/parche25, límites públicos, fundación y recorrido a 4622 |

## Fiabilidad del §14.3 e invariantes del §15

- A–C y 19–21. Registro y métricas están fuera de los datos normativos. Se comparan registros activados y desactivados, contadores precargados y consultas con y sin entrada residente.
- D–F y 22–26. La reserva precede al cálculo. Los reintentos comparan los datos de la fase y la marca del montón. Al agotar el presupuesto se rechaza la instancia. Una discrepancia de validación provoca una trampa. La copia comprobada no se usa para inventar una respuesta.
- G–H y 20, 26, 28. El estado es local a la instancia y no hay memoria compartida. Se comparan instancias separadas y alternadas. Las repeticiones internas se distinguen del segundo uso público, que se rechaza.
- I–K y 27–30. No hay iteración no ordenada en las decisiones. Las banderas se fijan en el inicio y se verifican después. No hay importaciones, reloj, generador aleatorio ni texto en la ruta de producción. La selección depende de índices y valores enteros.
- L–O y 22–26. Solo el estado público 2 permite leer un resultado. Las corrupciones ensayadas no confirman la estructura. La recuperación reintenta la misma operación antes de cualquier cambio de sus datos. Las rutas antiguas y nuevas viven en el mismo módulo, sin acceso a un oráculo.
- Los invariantes 1–18 se revisan por las familias anteriores, las preguntas de estructura respecto al primer día del año en parche20, el descarte de la estimación en parche18, la caminata secuencial y el contraste de la tupla completa. Los invariantes 31–35 abarcan el catálogo fijado, los índices, las pruebas de presentación y la revisión lingüística.
