# Etapa 50 — DISCOVERY25

Base aceptada: `6e652e48944d9d28a97521619dd794776af858bd`. DUT intacto: blob `986fedf5b1bc17ee5634e193e6fe7eacd2d69515`.

## Fuente
Se recuperó el texto de 06-implementation-prompt.md, líneas 904–908, 1005–1006, 2993–3008, 4429–4432 y 4591–4625. La estimación vieja es tDay − yearFirstDay + 1. El resultado correcto es el recuento de apariciones del identificador del mes hasta el objetivo incluido. No se presume igualdad de bytes con la fuente histórica. El resolvedor real ya cuenta apariciones; el legado ausente se reconstruye solo en la sonda, no se revierte el DUT ni se afirma un fallo real de producción.

## Puerta experimental
Cuatro tejidos sintéticos válidos: tres de 252 días (contiguo, alternado y longitudes 6/123/123) y uno de 5778 días con 47 meses. Se verifican todas las posiciones de los tres primeros y vecinos de aperturas, cierres, puertas y centro en el máximo. Se fijan 867 objetivos, 780 divergencias reconstruidas y 87 coincidencias en la matriz previa. Los nombres son identificadores sintéticos distintos; fechas y años incluyen cero, negativos y valores grandes con signo. Se inyecta únicamente una estructura validada y se usa el acierto de caché real con guardia; se invoca el resolvedor real y se cotejan sus cinco campos, el legado WAT, los vectores intactos y trece centinelas por grupo. No constituye generación de un año extremo ni repetición de la API de instancia única.

Oráculo independiente por listas de posiciones e índice de inserción, contrastado con matriz fijada antes de la ejecución. Compilar y validar DUT y sonda por separado. WasmKit 0.1.6/WABT 1.0.34; límites del arnés de 30 s por comando y 1 GiB, CI de 12 min. Matriz 56+56 y pins comprobados. Se conserva el cierre probado de PATCH24 con el mismo blob; no repetir sus 1414 comandos sin cambios de producción. Auditoría posterior del ZIP, registros crudos, SHA, identidades y manifiesto antes de aceptar. PATCH25 sigue sin abrir. B09 independiente.
