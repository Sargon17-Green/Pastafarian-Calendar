# Etapa 14 · DISCOVERY07 · ACCEPTED_EXPECTED_RED_RECONSTRUCTED

SHA probado `2dc8551f57cad493bd6c56d42032133bb3d490bf`. [Ejecución 48987953007](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48987953007), intento 1, [trabajo 150676117080](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48987953007/job/150676117080). [Artefacto 16621739410](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48987953007/artifacts/16621739410), 84599 bytes, SHA-256 `e9a2fcd5453728872860ac1b91ede82c4f365a3f643ce1c6ee7a580235ae4c83`.

Verificación de nombres 150675674278, semántica 150675674554 (111/111) y sonda concluyeron con éxito. Registros comprobados para los tres trabajos. WABT 1.0.34 y WasmKit 0.1.6. Se descargó el ZIP, se comprobó el digest contra el registro y los metadatos, CRC 27/27, manifiesto 26/26, identidad y ocho comandos con salida 0 y stderr vacío. Sonda reversible y motor exacto c24c36b5a02e7d17e58ad943737d7d56c057e516. La matriz Stage01 conserva 56 fuentes y 56 registros. Permanecen las regresiones de la etapa 13 sobre este mismo motor.

Las trazas reinterpretadas contra la matriz congelada dan once lecturas correctas del motor, diez filas desplazadas en la reconstrucción y una salida de tabla en g=11 (32820). El control físico cero contiene [3,5,7,11,1]. Los cuatro centinelas y las 64 palabras por ruta permanecieron intactos. La zona contigua mostró cinco ceros. No constituye una fila de la tabla. No hubo trampas ni uso de un tipo de piedra inválido.

Lo descubierto fue la incompatibilidad de la lectura directa con la tabla sin reserva inicial. El motor aceptado usaba g−1 y no exhibía ese fallo. Se acepta la divergencia reconstruida. Queda habilitada la etapa 15 con el índice directo y la reserva física del anexo.

B09 independiente. Sin cambios en main, fusión ni publicación.
