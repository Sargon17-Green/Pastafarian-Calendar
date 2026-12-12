# Etapa 29 · PATCH14

Base aceptada `0a298b43a80c7bdae82f65ec7a27a9e8c1754ef5`. Conservar sin cambios el selector corto y la condición de despacho para N≤M. Identificar la vía ya existente para N>M como wideDetour y sustituir solo su epílogo aritmético equivalente por la llamada a biasedLegacyPick después del rechazo. Las cifras se obtienen una vez en orden de pesos crecientes. El bucle de rechazo avanza en el anillo amplio. Verificar el cambio reversible y la vía corta byte por byte.

Exigir las 134 entradas fijadas de DISCOVERY14 con 94 amplias, 20 rechazos amplios y dos integraciones con el sello 32. Conservar bajo el mismo candidato las 156 entradas cortas, incluidos los testigos inversos que deben devolver 922, y la cadena de regresiones anterior completa. Registros de control 56+56. Mantener independientes los tres trabajos históricos. Sin cambio en el dominio del motor ni en su límite de recursos.

WABT 1.0.34 y WasmKit 0.1.6. Cada comando de prueba tiene un límite de 30 s y 1 GiB de espacio de direcciones. Verificar en el SHA probado la ejecución, los trabajos, los registros, la identidad del ZIP, el digest, los CRC, el manifiesto y las salidas brutas. Pendiente de adjudicación. B09 independiente. Sin cambios en main, fusión ni publicación.
