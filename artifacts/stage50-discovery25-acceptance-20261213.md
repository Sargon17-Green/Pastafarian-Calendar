# Etapa 50 · DISCOVERY25 · ACCEPTED_EXPECTED_RED_RECONSTRUCTED

Fecha de adjudicación: 2026-12-13. SHA probado `cc349f37a6a92bdc17a215fc2be389a68cdf07c0`; base aceptada `6e652e48944d9d28a97521619dd794776af858bd`; DUT `986fedf5b1bc17ee5634e193e6fe7eacd2d69515`, SHA-256 `58c9b6fc12015d3c3e590bc82d0869d7f23088634a9ad5f867a351e3ea9a0dba`, idéntico byte por byte al probado en PATCH24. La etapa 50 añadió solo arnés, matriz, contrato, disparador y marcador.

[Ejecución 49098857407](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49098857407), intento 1, trabajo 151032176801 SUCCESS; nombres 151032110114 SUCCESS y semántica 151032110346 SUCCESS. [ZIP 16670116095](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49098857407/artifacts/16670116095), 247043 bytes, SHA-256 `b1751752a283eac5b5c914fce112f0d315e2482d27f290fe0bc4bdf9b6e884dc` coincide con registro de subida, metadatos y bytes descargados; CRC 75/75, manifiesto 74/74, identidad exacta. WABT 1.0.34, WasmKit 0.1.6. Los 32 comandos tienen salida 0, registros correctos y stderr vacío; 28 salidas nativas (5258 valores) leídas del stdout bruto y comparadas con el oráculo. Blob de matriz fija `45a70a69f6985773eed2349ff2ef436eff7e7d1a` cotejado con Git; arnés verificó los 56+56 blobs y controles fijados. La sonda conserva el prefijo completo del DUT y añade solo funciones QA al módulo temporal.

Reconstrucción independiente por decremento de cuotas interiores y recuento directo de apariciones (no por búsqueda binaria del arnés); se verificaron también las posiciones elegidas, aperturas/cierres ordenados y longitudes. Resultado:

| Tejido | Días | Meses | Objetivos | Divergencias del legado | Coincidencias |
|---|---:|---:|---:|---:|---:|
| Contiguo | 252 | 3 | 252 | 168 | 84 |
| Alternado | 252 | 3 | 252 | 251 | 1 |
| Desigual | 252 | 3 | 252 | 251 | 1 |
| Máximo | 5778 | 47 | 111 | 110 | 1 |
| Total | | | 867 | 780 | 87 |

Los cinco campos del resolvedor real coinciden con el oráculo para todos los objetivos; la estimación antigua ejecutada en la sonda devuelve el desplazamiento anual y difiere en 780. Acierto de caché real verificado, arrays intactos y 13 centinelas por grupo, incluidos límites con signo. Es un rojo reconstruido, no un fallo actual del DUT. No se afirma generación completa del año extremo ni reutilización de la API pública. No se alteró producción ni se repitió PATCH24; se conservan sus evidencias. Siguiente: PATCH25, restaurar la ejecución real del legado histórico y sobrescribirlo con el conteo inclusivo ya correcto; comprobar llamada real, delta reversible, cinco campos y regresiones.
