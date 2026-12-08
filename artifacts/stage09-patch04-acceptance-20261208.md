# Aceptación de la etapa 9 — reparación 04

Fecha: 2026-12-08. Proyecto PC-BRANCH-WAT-SPANISH. Rama WAT+Español.

**Aceptada con resultado verde dentro del contrato acotado.** Candidato exacto 242015e57ed7dae4c885aaf8485b12c0d8d14f43. Árbol 5098247d57f86675d2b53a222a698b74e4f5af2e. La ejecución natural 48146803804, intento 1, concluyó con éxito; trabajos 147762859710 (bloqueo canónico), 147762859961 (semántica Stage02) y 147762860511 (reparación y regresiones). Se leyeron los registros de los tres trabajos.

## Evidencia independiente

- Artefacto 16208703696, 883439 bytes, SHA-256 recalculado 569eb4f87f43cf420fa49a7018f0b4ec62f10f5bf9c84576ce750eda4379bb5f. CRC 472/472, manifiesto 471/471, SHA-256 del manifiesto dcd0e06424bd619f69473835779166865025b191ad6b37df7e7b5792902dec6f. Identidad exacta del proyecto, SHA, ejecución e intento.
- Blob WAT candidato recalculado 1caa54554edd12c5db994ea4a0cddbc85f347599; padre y fuente histórica Stage08 80661f1bebb2a13032ce7ae12397c10a805a48f9. Se comprobó el ejecutor Stage08 2c828567cadc3e45b96c8faeffa0aab9cc9a466f y el oráculo b8f7327cfe5f7cd064e66d38a9bb6780250f2c4d en el ancla corregida 1178ec9001e48d56a9868936ffff91fa2c7288bd. El blob del oráculo también coincide con el ZIP.
- Recálculo separado en Python: 460/460 valores del oráculo, 224 divergencias. Salidas originales i32 187/187 coinciden con los registros y expectativas; 207/207 comandos con código 0; todos los archivos stderr vacíos.
- Prueba específica: 230/230 normativos, 230/230 legado, 225/225 instantáneas, semilla 5/5, módulo 1/1, centinelas 8/8. El registro acredita compilación, validación, reversión exacta, conservación del legado y ruta de producción. Límite por comando 30 s y 1 GiB de espacio de direcciones (no RSS).
- Regresiones históricas Stage03–08: 197/197 comandos; en Stage08 230/230 legado, 6 coincidencias normativas, 224 divergencias en 45 filas, 6/6 centinelas. Se utilizaron instantáneas históricas, no el candidato Stage09. Semántica canónica Stage02: trabajo satisfactorio; 111 casos nativos aprobados, comprobaciones independientes ejecutadas.

## Alcance

Se acepta Stage09 según el contrato artifacts/stage09-patch04-contract-20261207.md. No se declara una nueva prueba integral de calendario ni disponibilidad general. Stage02 sigue aceptada por reconstrucción, no por procedencia histórica original. No se modifica producción, oráculo, flujo de trabajo ni ramas ajenas. Stage10 no abierta: recuperar el contrato original de DISCOVERY05 antes de implementar.

Fuentes: https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48146803804 y https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48146803804/artifacts/16208703696
