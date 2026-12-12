# Etapa 33 · PATCH16

Base aceptada `0180815b7a92c3182886f367f6f48a567912548f`. Mantener LEGACY_YEAR_MAX=5781 y ejecutar su comprobación sin modificarla. Todo candidato que la supera queda rechazado. Los restantes pasan por REAL_YEAR_MAX_PATCH=5778 antes de guardar o contar. Así se admite por la cota superior exactamente hasta 5778 en el año siguiente, anterior y 5000. No ampliar ventanas, índices, grupos, almacenamiento, tejido ni dominio válido.

Comprobar que la constante antigua solo aparece en la regla de legado y las tres salidas del bucle invocan el filtro antes del cómputo o la selección. Invertir el cambio para comprobar todos los bytes restantes. Contrastar 34671 comparaciones con la matriz de DISCOVERY16. Conservar las 26 consultas de puertas, cuatro acarreos y la cadena completa de regresiones de selección y motor del candidato, además de 56+56 y pruebas históricas independientes.

WABT 1.0.34 y WasmKit 0.1.6. Cada comando de prueba tiene un límite de 30 s y 1 GiB de espacio de direcciones. Verificar en el SHA probado la ejecución, los trabajos, los registros, la identidad del ZIP, el digest, los CRC, el manifiesto y las salidas brutas. Pendiente de adjudicación. B09 independiente. Sin cambios en main, fusión ni publicación.
