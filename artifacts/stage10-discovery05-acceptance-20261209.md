# Aceptación de la etapa 10 — descubrimiento 05

Fecha: 2026-12-09. PC-BRANCH-WAT-SPANISH. Aceptación RED esperado dentro del contrato acotado.

Candidato de descubrimiento e86147dce9d64fcb5dcf1830db4b2db239f34aa9 y HEAD de conciliación 358c0608463410e73977aa63e08f886da03bfb4c comparten el blob WAT 8fab85ae4465902523aab72122e2116ad6f1aeea. Comparación Git: un commit, cuatro rutas (tres flujos y un informe), sin cambio de producción ni oráculo. El informe stage10-discovery05-regression-routing-20261209.md conserva el recibo de ejecución 48169088399, artefacto 16220951887, SHA256 907174ee44dedf3d5ff7f913d3b7452b61263e446045abd4adad6c345010943f: 1404 enteros exactos, cuatro modelos 21/21, 18 divergencias y 3 controles, cuatro centinelas, 56+56 bloqueos Stage01; 22 comandos exit0. Evidencia previa conservada, no repetida.

## Conciliación de regresiones

Tres ejecuciones naturales intento 1 con HEAD exacto, trabajos y registros leídos. ZIP descargados y recalculados:

| Reparación | Ejecución / trabajo / artefacto | Bytes | SHA256 | CRC / manifiesto |
|---|---|---:|---|---|
| 01 | 48176249931 / 147866921077 / 16226220360 | 97550 | 2f3c41fe94173533fc385b2f5a043d77f143747f01459bf632b45047c61779cc | 70/70; 69/69 |
| 02 | 48176250009 / 147866921984 / 16224901457 | 184465 | be023340ca078e63d55de189a92564acaf6dc0e610f184192cef95e735faf537 | 78/78; 77/77 |
| 03 | 48176250035 / 147866921234 / 16223819830 | 104308 | d65898910f81c30fecb23300a641e5b84ace44ec113b75c6680dd5cc00bf210e | 94/94; 93/93 |

Los tres alcance.txt e identity.txt coinciden exactamente: REGRESION_HISTORICA_NO_DUT_ACTUAL, SHA actual 358c0608463410e73977aa63e08f886da03bfb4c, blob actual 8fab85ae4465902523aab72122e2116ad6f1aeea, ancla 2471be3a6c1475c8e8293eb93add7efc22c1d91c, blob histórico a3b0f1be457613f13336400279a4b701e8fbc101, intento 1. Cobertura exacta de manifiestos, 104/104 comandos exit0, stderr vacío, 96/96 salidas i32 originales contrastadas con expectativas recalculadas desde los vectores congelados. PATCH01: 3 RED/4 controles, 7/7 envoltura; PATCH02: 4 RED/3 controles, 7/7 envoltura; PATCH03: 7 RED/3 controles, 10/10 reparación, otras cuatro cuentas exactas 10/10. Diferencias inversas y retirada de sondas exactas según resúmenes. No se atribuyen a DUT actual.

Ejecución canónica 48176250044, trabajos 147866922682 y 147866923295: éxito, registros leídos, 111 casos nativos y 83 oráculos independientes; sin artefacto, demás trabajos omitidos. Regresiones Stage04/06/08/09 retenidas del recibo aceptado 48146803804, artefacto 16208703696 (SHA256 569eb4f87f43cf420fa49a7018f0b4ec62f10f5bf9c84576ce750eda4379bb5f). No se alegan nuevas ejecuciones de estos cuatro controles.

Se satisface el contrato stage10-discovery05-hidden-contract-20261208.md. Stage10 aceptada como RED esperado, no como calendario normativo ni validación integral del DUT. Stage02 conserva su calificación reconstruida. Stage11/PATCH05 siguiente: recuperar y fijar contrato exacto de reparación, conservar defecto de escritura histórica y corregir acceso 8-k conforme al original, verificar también coeficientes; no cambiar política ni publicar. Sin merge/main ni repetición de DISCOVERY05.
