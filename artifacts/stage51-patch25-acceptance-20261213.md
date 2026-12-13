# Etapa 51 — PATCH25: aceptación verde

Fecha: 2026-12-13. Etapa 50 aceptada por rojo reconstruido; no se atribuye un fallo histórico al DUT previamente correcto. El cálculo antiguo se ejecuta en la ruta efectiva y luego se sobrescribe por el recuento inclusivo de apariciones; se conserva la gestión del montón y la identidad de las otras operaciones. No se altera el orden normativo del cálculo.

## Identidad y evidencia

- Candidato probado: `46079a7abe7842abaf801f43658be8f7562858ce`; blob de producción `9136d131f72cb43abebedbdda13aed4e10e53b5d`; SHA-256 `1f3f557e8e7a951da5cc51c1c09dc1a0ec4a717f72f4b1afd056f3de36bd6e15`.
- Ejecución [49099231574](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49099231574), trabajo 151033330955, intento 1: éxito. Trabajos de comprobación y semántica 151033282063 y 151033282394: éxito. Artefacto 16670256969: 2.947.287 bytes, SHA-256 `1a7ebcd1c3060f11d51a32f1cf23068312f535cf2ad7f6d1c93bd039fbe3d430`. CRC 3068/3068; manifiesto 3067/3067. Identidad comprobada contra la ejecución y el trabajo; contraste de salidas brutas.
- 1476 comandos correctos; 1414 conjuntos de salida y 97142 valores cotejados; 56/56 fuentes y 56/56 registros de la matriz. 867 objetivos; 780 divergencias del cálculo antiguo y 87 controles coincidentes. 56 grupos normales y de traza, 10516 valores; oráculo independiente de la etapa 50. 867 comprobaciones de la llamada real al cálculo antiguo, separadas de la llamada de control. Se mantiene la regresión de 44 tejidos y 1316 días, con 41 sustituciones y 13 cierres.
- Las estructuras de prueba son sintéticas; esta aceptación no equivale a una generación pública completa del año máximo ni a la aceptación final de producción.

## Reparación del encaminamiento histórico

Las ejecuciones 49099231536, 49099231562 y 49099231518 fallaron antes de su prueba histórica por la ausencia del nuevo blob en las listas explícitas. No se declaran verdes. Corrección `b94e1f597ece0292bebdaa3bd80a4fd949663cfa` limitada a las tres listas y documentación, con idéntico blob del DUT; no se repitió la ejecución específica ya válida ni se relajaron controles. Véase `artifacts/stage51-patch25-enrutamiento-historico-20261213.md`. Ejecución canónica de control 49099387949: éxito.

| Regresión histórica | Ejecución | Trabajo | Artefacto | Bytes | SHA-256 | CRC/manifiesto |
|---|---:|---:|---:|---:|---|---|
| PATCH01 | 49099387878 | 151033776640 | 16670390609 | 97547 | c031f96d66aa56cab257a9ccf578090e9499bf23480aa129f857eaa5a0428140 | 70/70; 69/69 |
| PATCH02 | 49099387887 | 151033776602 | 16669623080 | 184464 | 6bb03863242c12e96e5271196cfd1995e98355bb8774535598d73b0623ce763c | 78/78; 77/77 |
| PATCH03 | 49099387902 | 151033776915 | 16669523116 | 104309 | ee48fb4ec8b440ed7288116712d03665030602320d458f8a0e9b03134cff0ef4 | 94/94; 93/93 |

Las tres regresiones verdes verificadas por registros, artefactos, CRC, manifiestos e identidad; 104 comandos, 96 salidas brutas. Su DUT histórico es `2471be3a6c1475c8e8293eb93add7efc22c1d91c`, blob `a3b0f1be457613f13336400279a4b701e8fbc101`, no el candidato de la etapa 51.

**Adjudicación:** ACCEPTED_GREEN. LAST_COMPLETED_STAGE=51. Se abre únicamente la etapa 52, DISCOVERY26. No se altera B09 ni se realiza fusión, publicación o cambio en main.
