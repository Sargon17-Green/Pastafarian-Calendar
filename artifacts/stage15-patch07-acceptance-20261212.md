# Etapa 15 · PATCH07 · ACCEPTED_GREEN

SHA probado `738bf2eb2c49a734cbfa934184eb26c28fe9f401`. [Ejecución 48988443601](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988443601), intento 1, [trabajo 150677341660](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988443601/job/150677341660). [Artefacto 16622333478](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48988443601/artifacts/16622333478), 356997 bytes, SHA-256 `e9cc51c6a8a0d398de4c817ea37d6b75962f2938712517be497f417c075f6dd8`.

Blob 7da1cc7dadc220440c128c67f3a576a51467be28, SHA-256 0351ed0856188ce39b1bed6b4fd54b5ddb15a55b7a11d7a47f29661b02d747e4. Los dos cambios se revierten al motor de la etapa 14. La antigua fila física g−1 ha quedado exactamente en g. Se conserva la expresión de acceso directo de la reconstrucción y se protege el índice cero de su uso como molienda.

Los trabajos de verificación 150677230887, semántica 150677231164 (111/111) y prueba específica concluyeron con éxito. WABT 1.0.34 y WasmKit 0.1.6. Comprobados registros, digest, CRC 299/299, manifiesto 298/298, identidad y bytes. Seis comandos propios y 129 de regresión terminaron con salida cero y stderr vacío. Once filas correctas por índice directo, ninguna salida de tabla, cinco ceros en la reserva, cuatro centinelas y 64 palabras intactas. Matriz 56+56. Se releyeron las 96 salidas básicas, 138 de historial, 21 ocultas, 28 coeficientes y 138 visibles del nuevo motor. Un primer recálculo auxiliar usó por error la propia piedra en el término lineal. Se corrigió la auditoría con la piedra vecina que prescribe la recurrencia simultánea. Las 138 gotas recalculadas coinciden con las salidas originales, sin lanzar otro ensayo ni modificar el oráculo de CI.

| Regresión histórica | Ejecución | Trabajo | ZIP | SHA-256 | CRC | Manifiesto |
|---|---|---|---|---|---|---|
| PATCH01 | 48988443590 | 150677230156 | 16622667264 | aad3df1553396c75659816869bfd290d3fc61becd9a4cd56d140b91f2c3b49a5 | 70/70 | 69/69 |
| PATCH02 | 48988443609 | 150677230202 | 16621779816 | 5ee3a50141cf0b6f6a1a5043d9cc49428e806dcc5a1642f1633cdf31b4b15d7a | 78/78 | 77/77 |
| PATCH03 | 48988443581 | 150677230027 | 16622722530 | a018ae0dc82b06eed0730ec3d46be5887ec0422c43abfd4f1c5b28336f6ef91f | 94/94 | 93/93 |

Las tres ejecuciones históricas del mismo SHA verificaron su selección de fuente contra el ancla 2471be3a6c1475c8e8293eb93add7efc22c1d91c, blob a3b0f1be457613f13336400279a4b701e8fbc101. Identidad, logs, 104 comandos y 96 salidas históricas comprobados por separado. Los errores de preflight de la etapa 13 siguen registrados en sus ejecuciones originales. Prosigue DISCOVERY08.

B09 independiente. Sin cambios en main, fusión ni publicación.
