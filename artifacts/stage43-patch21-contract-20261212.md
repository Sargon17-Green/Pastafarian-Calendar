# Etapa 43 · PATCH21

Base aceptada `85c00a1eb190f8aec67711920dfe05c8e1d0c90e`. PATCH21 y anexo §14. Usar la familia de composiciones positivas tanto para el recuento inicial como para los sufijos que determinan la posición lexicográfica. Si no queda corte obligatorio, elegir K−1 de G−1 posiciones. Fijar un corte interno que falta deja K−2 de G−2 posiciones disponibles. Se conserva la validación de prefijos, la imposibilidad de cruzar sin visitar y el orden de elección anterior. Verificar la reversibilidad exacta del cambio.

Exigir 92 recuentos libres y filtrados, 865 rangos, centinelas y 29 pruebas de pertenencia con siete puertas interiores. Preservar las regresiones de salsa con su traza una sola vez, caché, recorridos, desempate, límites y la cadena anterior. Matriz 56+56 y tres pruebas históricas separadas.

WABT 1.0.34 y WasmKit 0.1.6. Cada comando de prueba tiene un límite de 30 s y 1 GiB de espacio de direcciones. Verificar en el SHA probado la ejecución, los trabajos, los registros, la identidad del ZIP, el digest, los CRC, el manifiesto y las salidas brutas. Pendiente de adjudicación. B09 independiente. Sin cambios en main, fusión ni publicación.
