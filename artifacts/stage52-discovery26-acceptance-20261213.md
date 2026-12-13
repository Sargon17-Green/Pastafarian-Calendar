# Etapa 52 — DISCOVERY26: rojo reconstruido aceptado

Fecha: 2026-12-13. El DUT aceptado de PATCH25 ya excluye la apertura y conserva el cierre; no se atribuye un fallo real ni se revierte la corrección. La sonda usa los registros independientes de la etapa 36 y conserva el buscador real por copia reversible, con tres sustituciones de suministro y una sola mutación de comparación entre la ruta correcta y la reconstruida. Se conserva el diagnóstico de PATCH18.

- SHA probado `ec996c5706c8beab44b1a3618e152edf9b14ece6`, blob DUT `9136d131f72cb43abebedbdda13aed4e10e53b5d`, SHA-256 `1f3f557e8e7a951da5cc51c1c09dc1a0ec4a717f72f4b1afd056f3de36bd6e15`. Matriz fijada blob `25c1d4f53c90b72a1f32295c979765d0afdfdc91`.
- [Ejecución 49099895462](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49099895462), trabajo 151035446601, intento 1: success. Verificación de nombres 151035380232 y semántica 151035380385: success. ZIP 16670186614, 117245 bytes, SHA-256 `48c4687fa897e202d8f9ac13a06d1319345a149f6793eb1674574f5d439c0f1d`; 109/109 CRC y 108/108 entradas del manifiesto. Identidad proyecto/rama/SHA/ejecución/intento y registro crudo comprobados.
- 49 comandos correctos, 45 salidas nativas, 1755 valores contrastados individualmente mediante un segundo oráculo por búsqueda binaria de cierres ordenados; 56+56 registros y fuentes retenidos. Nueve años contiguos, cinco campos, pasos, pertenencia y conservación del objetivo. 41 controles coinciden. Cuatro divergencias reconstruidas:
  
| Objetivo | Año legado | Año correcto |
|---:|---:|---:|
| -15070673 | 4997 | 4996 |
| -15064992 | 4998 | 4997 |
| -15061829 | 4999 | 4998 |
| -15057703 | 5000 | 4999 |

La igualdad durante el avance ya pertenece al cierre del anterior y no produce divergencia. Este ensayo no es generación pública completa de años: utiliza suministros fijados y validados por el oráculo propio, sin tocar producción. Regresión de PATCH25 preservada por identidad de blob; no se repite sin cambios.

**Adjudicación:** ACCEPTED_EXPECTED_RED_RECONSTRUCTED. LAST_COMPLETED_STAGE=52. Se abre PATCH26 únicamente. Mantener recorrido de PATCH18, expresar literalmente el límite <= en retroceso y verificar el intervalo autoritativo (apertura,cierre]. B09 independiente.
