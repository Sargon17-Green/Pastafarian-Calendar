# Etapa 55 · Balance de verificación del 13 de diciembre de 2026

La auditoría final sigue sin aceptar. El último hito registrado es la [integración de la etapa 54](stage54-integracion-aceptacion-20261213.md), posterior a [PATCH26](stage53-patch26-acceptance-20261213.md). Se conserva su historial de aceptación técnica. No equivale a una dispensa de los requisitos de procedencia de las pruebas.

## Identidad del motor

Envío 7d84eeec35b9f1918d8b3eef498ce3f26da539bd, padre 93fde10e1804a5522806433a717a6bdeec8af51b. Cambiaron quince comentarios del motor, incluidas tres frases completas en inglés heredadas. Ninguna instrucción cambió. El objeto de src/calendar_production.wat pasó de 99beef71d31d35dc0d4d815f127496e5c4da4f0f a b659260723e0848f23a2ef451211d5b178fb9a67. El nuevo SHA-256 de la fuente es ca22cb60bd2190fba95a02e65c19c0b5ec0ec202871b4a83225c47456e86e2da.

[Comprobación 49108190321, trabajo 151061627221](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49108190321/job/151061627221). Primer intento del envío a WAT+Español. Se verificaron también los trabajos 151061594409 y 151061594617. [Archivo 16673543802](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49108190321/artifacts/16673543802) de 113749 bytes, SHA-256 6e656bbbf82567cbb210fc802e74e728c5ae37b60da50621aaa2cfb5a97da02a. Registro, identificación del envío, CRC 7/7 y manifiesto 6/6 comprobados. WABT 1.0.34 compiló las dos fuentes con símbolos y validó ambos módulos. La comparación binaria se hizo también contra el archivo publica.wasm de la prueba de fiabilidad. Las tres copias tienen el mismo SHA-256.

`b4e434f371d18d71786853e4514ef78b68f583a7c9ec15ed010b1d9daea2f63d`

Esta última verificación acredita identidad binaria. No se volvieron a contar las consultas anteriores como ejecuciones nuevas. El resumen de las regresiones automáticas históricas figura a continuación. Sus identidades separan el objeto histórico a3b0f1be457613f13336400279a4b701e8fbc101 del objeto de producción actual. Se verificaron los registros, los identificadores, los ZIP y sus manifiestos.

| Etapa | Ejecución | Trabajo | Archivo | SHA-256 | Archivos del manifiesto |
|---|---|---|---|---|---|
| 03 | [49108190249](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49108190249/job/151061593441) | 151061593441 | 16673618322 | 73bff0d04825362f8b77dd750a3d912044966ce30dde04d175f9ede9c5c47bdf | 69 |
| 05 | [49108190239](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49108190239/job/151061593260) | 151061593260 | 16672959641 | d12c9f720a0c51ee04fb6ef86f520a304a52a5502d255aa35bad1fcbd9200ced | 77 |
| 07 | [49108190232](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49108190232/job/151061593341) | 151061593341 | 16673608321 | 4fb8993025d95d65a4020666c81a0beabc29eca5ccbaaaa15b104effbdd22943 | 93 |

## Alcance de la evidencia

- [Fallo inicial del montón](stage55-auditoria-20261213.md) y [reparación](stage55-recorrido-resultado-20261213.md). Se verificó cada uno de los 379 registros del recorrido a 4622.
- [Pruebas de fiabilidad](stage55-fiabilidad-resultado-20261213.md) y [datos](stage55-fiabilidad-datos-20261213.json). Los ensayos de fallos inyectados corresponden exclusivamente a la copia instrumentada.
- [Años 1, 0 y −1](stage55-signo-20261213/README.md). Tres instancias nuevas del módulo exacto con los resultados y los tejidos de 4617, 5343 y 3853 días contrastados. Cada proceso terminó antes de los 180 s con menos de 1 GiB de RSS muestreada. No es una cota universal para todos los días de tipo i64.
- [Matriz de cobertura](stage55-matriz-auditoria-20261213.md). Se distinguen conversiones reales, pruebas de auxiliares, revisión estática y ensayos de inyección.
- El caso de la fundación del arranque histórico fija literalmente 949 en tests/normative_foundation_structure_integrated.wat. La prueba actual de la puerta −1 devuelve 503 y la conversión pública para c = t = −15055671 devuelve [5000,10,503,20,56]. La [investigación previa](stage02-b03-28-year-native-differential-results-20261205.md) ya documentó una diferencia de alias en la aritmética histórica. No se usa la antigua constante como oráculo de la versión presente. No se afirma que una sola causa explique todas las diferencias entre los dos ejemplos.

## Decisión sustantiva pendiente

El §2 del documento 06-implementation-prompt.md exige WAT también para arneses, generadores, oráculos y programas auxiliares. La práctica posterior de esta rama incluyó Python para producir y verificar referencias, preparar cambios y supervisar recursos, y JavaScript en Node para ejecutar el módulo y contrastar resultados. Se siguió esa práctica en esta entrega. El motor, sus enteros y el catálogo ejecutable están íntegramente en WAT sin importaciones. Las pruebas no se presentan como un proceso realizado exclusivamente en WAT. Tampoco se han traducido registros históricos sellados.

No se localizó una excepción expresa que resolviera esa diferencia. Las decisiones 11 y 13 eliminan pausas administrativas y no modifican por sí solas el §2. Se requiere determinar si se admiten para esta rama los auxiliares externos ya empleados, con el motor íntegramente en WAT, o si se exige reconstruir en WAT las pruebas afectadas antes de la aceptación. En este último caso se debe conservar el historial como evidencia complementaria y registrar el alcance que sea necesario revalidar. No se ha declarado la aceptación final, iniciado la preparación de entrega de la decisión 8, alterado B09 ni efectuado fusión o publicación.

## Decisión 23 del propietario — alcance de los lenguajes auxiliares (2026-12-13)

La aclaración es general para todas las ramas: se permite utilizar otros lenguajes, generadores de código, modelos lingüísticos, arneses y oráculos independientes para preparar, probar y verificar. El conversor mismo y todos los cálculos de conversión de producción deben estar íntegramente en el lenguaje de la rama, WAT en este caso. No se permite ejecutar otro lenguaje para realizar una parte de la conversión. Esta decisión prevalece sobre la interpretación anterior de §2 y de las dos condiciones de lenguaje de §24; no modifica las demás condiciones, la independencia de las pruebas, el orden normativo ni la lengua humana. No se exige repetir pruebas válidas únicamente por la lengua del auxiliar. Se conserva la procedencia real de Python y Node, sin afirmar retrospectivamente que toda la preparación se hizo en WAT.

### Comprobación independiente realizada al aplicar la decisión

Se descargaron los ZIP originales 16673543802 y 16673726625. SHA-256 respectivamente 6e656bbbf82567cbb210fc802e74e728c5ae37b60da50621aaa2cfb5a97da02a y bcac800c6cfd761ec3e9425d7bbc0e47bcacf14bdfd8c6c1d69ae5cb04bd21b6. CRC 7/7 y 3229/3229; manifiestos 6/6 y 3228/3228 con correspondencia exacta de nombres. Se verificó por separado la identidad de los archivos actual.wasm, anterior.wasm y publica.wasm, 38522 bytes cada uno, SHA-256 b4e434f371d18d71786853e4514ef78b68f583a7c9ec15ed010b1d9daea2f63d. El objeto Git recalculado de actual.wat, 256469 bytes, es b659260723e0848f23a2ef451211d5b178fb9a67, idéntico al objeto del árbol de producción. El análisis de las secciones binarias comprobó que no existe sección de importaciones: cero funciones, memorias, tablas o globales importados. La exportación calendar_date es la función 245 del módulo. Los cinco lectores de resultados son funciones 248–252. Las comprobaciones fueron de lectura y no ejecutaron ni repitieron una conversión.

Se resuelve el impedimento de procedencia lingüística. Esta comprobación no constituye por sí sola la aceptación de la etapa 55: adjudicar los criterios restantes de §§14, 15 y 24, incluidas las capas históricas y las pruebas de años con signo, antes de registrar la aceptación independiente y aplicar la decisión 8. No se cambia la fuente de producción, B09, main ni se autoriza fusión o publicación.
