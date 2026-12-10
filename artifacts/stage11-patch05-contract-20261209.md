# Contrato de Stage11 / PATCH05 — adaptación de almacenamiento oculto y coeficientes

Fecha: 2026-12-09. Proyecto: `PC-BRANCH-WAT-SPANISH`. Rama: `WAT+Español`.

**Estado de la implementación:** Stage11/PATCH05 aceptada tras adjudicar el commit `58b47aab1d8afa7e08d968f033fc27d0b7ff0760`, basado en `c6c657aaae386193392eb1cc31b406a645fcaaf7`. La ejecución Native `48664766727`, trabajo `149574872324`, terminó en `SUCCESS`; el artefacto `16463692914` se descargó y verificó con SHA-256 `293319b0e7db44e17b147c9d08756978072b91368341bc0c20e7a2e028648f55` y manifiesto `26/26`. El gate semántico canónico separado de Stage02, trabajo `149574795017`, también terminó en `SUCCESS` (111 Native + 83 oráculos BigInt). La procedencia de B09 permanece independiente y sin cambios. Stage12 no se abre.

## 1. Identidad y línea base

- HEAD base: `c6c657aaae386193392eb1cc31b406a645fcaaf7`.
- Blob base de `src/calendar_production.wat`: `8fab85ae4465902523aab72122e2116ad6f1aeea`.
- Fixture congelado de Stage10: `artifacts/stage10-discovery05-hidden-expected-20261208.json`.
- Blob del fixture: `666c3e89df4a4a310185e1bb103f9b71d39a1b7f`.
- El contrato se deriva del `06-implementation-prompt.md`, sección de PATCH05 y pseudocódigo `coeffForHidden(k)`.

No se permite sustituir el HEAD base por un SHA histórico distinto. El runner detiene la preparación si la rama remota ya no apunta exactamente al HEAD indicado.

## 2. Defecto legado que debe conservarse

El almacenamiento físico de las siete gotas está invertido: las posiciones físicas contienen `hidden7, hidden6, …, hidden1`. La tabla física de coeficientes también conserva las siete filas en orden inverso. El acceso directo `$hidden(k)` interpreta el índice físico como si fuera la cercanía lógica, y la lectura directa de la fila `k` de coeficientes aplica la fila equivocada.

La inversión física es parte del legado deliberado. No se debe invertir el array ni reescribir la función legacy `$hidden`.

## 3. Reparación PATCH05

Añadir dos adaptadores, manteniendo intactos los datos físicos y el acceso legacy:

1. `$hidden_patch(k)` devuelve `$hidden(8-k)`. `k` es el índice lógico de cercanía, de 1 a 7.
2. `$hidden_coeff(k)` calcula la fila legacy de una base 1: `row = 8-k`; el desplazamiento de bytes es `(row-1)*16`, es decir, `(7-k)*16`, desde la base `32000`.

Cambiar el constructor para que use `$hidden_coeff(k)` al cargar los cuatro coeficientes y `$hidden_patch(k)` en las cuatro operaciones sobre la gota actual. En `$prior`, conservar sin cambios la rama visible `slot>=1`; para `slot<=0`, usar `$hidden_patch(1-slot)`.

Deben permanecer intactos:

- la definición de `$hidden`;
- los bytes del bloque de datos de coeficientes en `32000`;
- el orden físico inverso de las siete celdas;
- el cálculo de piedras y cuentas;
- el oráculo normativo y los módulos ajenos al alcance.

## 4. Oráculo independiente

`M = 2^127-1` y `SAVE(x)=1+((x-1) mod M)`, con resto euclídeo.

Las siete filas de piedras se regeneran desde la semilla `[17,29,43,71,101]` mediante el contrato de instantánea de PATCH04. La tabla normativa de coeficientes, para `k=1..7`, es:

| k | a (objetivo) | b (distancia) | c (conexión) | d (dirección) |
|---:|---:|---:|---:|---:|
| 1 | 3 | 4 | 6 | 8 |
| 2 | 5 | 7 | 10 | 12 |
| 3 | 7 | 10 | 14 | 16 |
| 4 | 9 | 13 | 18 | 20 |
| 5 | 11 | 16 | 22 | 24 |
| 6 | 13 | 19 | 26 | 28 |
| 7 | 15 | 22 | 30 | 32 |

Para cada `k`:

```text
x = SAVE(cuenta_accion
       + a[k]*cuenta_objetivo
       + b[k]*cuenta_distancia
       + c[k]*cuenta_conexion
       + d[k]*cuenta_direccion
       + suma_de_las_cinco_piedras[k])
para g=1..7, con tipos [1,2,3,4,5,1,2]:
    x = SAVE(x*x + 3*x + piedra[k][tipo[g]] + g)
```

El test vuelve a calcular las piedras, coeficientes y resultados con enteros arbitrarios de Python y comprueba que el fixture congelado coincide con ese recálculo. No usa resultados de otra rama ni código de otra implementación.

## 5. Puerta Native

La puerta `tests/stage11_patch05_hidden.py` exige:

- checkout limpio en `WAT+Español`, con `HEAD^` igual al HEAD base exacto;
- blob base exacto y fixture exacto;
- definición legacy `$hidden` y bloque físico de coeficientes idénticos a la base;
- compilación y validación del DUT y del probe temporal con WABT;
- ejecución con WasmKit 0.1.6;
- tres vectores congelados: 21/21 gotas lógicas exactas, 21/21 lecturas `prior` exactas, 21/21 posiciones físicas inversas conservadas y 28/28 coeficientes exactos;
- cuatro centinelas intactos, cuentas y piedras sin mutación, y ruta visible de `prior` conservada;
- cada comando con límite de 30 segundos y espacio de direcciones de 1 GiB; código de salida cero y `stderr` vacío.

El probe se añade únicamente a una copia temporal del WAT. No se añaden exportaciones ni sondas de QA a producción. Además, se comprueba la matriz histórica Stage01 fijada en `artifacts/stage02-stage01-regression-matrix-20261206.json`: 56 fuentes y 56 registros deben conservar exactamente sus blobs; no se repiten sus ejecuciones aceptadas.

## 6. Aceptación y límites

Un PASS de compilación, un PASS del probe local o un estado `queued` no aceptan Stage11. La adjudicación exige ejecución, trabajos, registros, SHA exacto y artefacto íntegro. El gate semántico canónico de Stage02 es independiente y debe adjudicarse por separado; no convierte por sí solo Stage11 en aceptada.

Antes de ejecutar la puerta: `PATCH05_NATIVE=PENDING_EXECUTION`; después de un Native PASS y antes de adjudicar todos los registros: `PATCH05_NATIVE=PASS_PENDING_ADJUDICATION`. En ambos casos `PATCH05_ACCEPTANCE=NOT_ACCEPTED` hasta la adjudicación completa. No abrir Stage12, no fusionar a `main`, no publicar ni modificar ramas protegidas.
