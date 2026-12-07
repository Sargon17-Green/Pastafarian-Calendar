# Stage05 / PATCH02 — aceptación Native (2026-12-07)

Proyecto PC-BRANCH-WAT-SPANISH. Candidato exacto c763005335d65696cba058906758ee7221ce15af, árbol 1806d448e096af711e785d35df487dc5efb13f04, padre 0bdd1d059e71a69ba9368ac9530f0cb9f7c0bc9f. Comparación ahead 1 / behind 0, ocho archivos. Fuente WAT blob eec2dcfb608bf6ac8947e226fd9a47e279800d9e; padre blob 875bab3f93288c16a77880f6de2f1b3ea6f54006. Diferencia inspeccionada: +8/-1, oldDayTag intacto, único cambio semántico day_count_wide. Sufijos de sondas idénticos byte por byte, prefijos exactos de los respectivos módulos. No se ejecutó otra vez ningún gate.

## Evidencia exacta

Tres pushes naturales, attempt 1, completed/success en el SHA indicado; logs de los cuatro jobs ejecutados leídos. Los ZIP se descargaron y se recalcularon SHA256, CRC y cada entrada SHA256SUMS independientemente.

| Gate | Run / job | Artifact / bytes | SHA256 | CRC / manifest |
| --- | --- | --- | --- | --- |
| PATCH02 | 47714088707 / 146286197645 | 16014308437 / 133385 | c9e7c397fa2a0198fe1970ed8a6abbb1a50cee45a221ea67a84f9a1ca9884dba | 75/75; 74/74 |
| PATCH01 | 47714088470 / 146286196864 | 16014292281 / 96500 | 67e3b226191e1cdea946becd44fd62e65dd851abc18da7695ff73d4f24a8a20c | 69/69; 68/68 |
| Canonical/production | 47714088515 / 146286197283 + 146286334772 | 16015095510 / 56466 | e0e957ab6c4b2d96ecfc4f49041d550de92596bda7027e4b2b3dcf00af8bab18 | 12/12; 11/11 |

- PATCH02: 32 comandos exit 0; stderr vacío; 28 stdout i32 cotejados con cálculo independiente de enteros para los siete pares (F=-15055671, M=2^127-1, tag histórico 2*abs(d-F), normativo +1 para d>=F, distancia +1, SAVE y dirección). Legacy 4 RED esperados, 3 controles GREEN, siete coincidencias legacy; wrapper 7/7 GREEN y cuatro divergencias legacy. Identidad SHA/run/attempt exacta.
- PATCH01: 30 comandos exit 0; stderr vacío; 28 stdout i32 cotejados con cálculo modular y longitud limbs base 2^30; 3 RED históricos, 4 controles, wrapper 7/7 GREEN. Fuente misma que PATCH02, padre histórico blob 6139ce8dab95ed36dc403541b114785d47904d1d, sonda prefijo fuente exacta. Recibo reverse_diff_exact y overlay_removal_exact true.
- Producción: identidad SHA/árbol exacta, WASM 28979 bytes SHA256 8615341b1c541c925a3e455226d28e6825a40d76f7e03f60c9b85660f71b1fff recalculado; cinco campos 5/5 contra boundary-expected; hashes de palabras completas recalculados a partir de los vectores oracle little-endian u32, 89700 bytes acumulados; guards/pre-result/reuse true cinco casos, stderr vacío. Native exit0, 21.635078712 s, RSS muestreado 344813568/1073741824, watchdog180 s. Oracle 4.739896 s, RSS207724544, AS805306368. Scope ABI i64 único uso, no afirmación general de amplitud arbitraria.
- Stage01: árbol Git recursivo no truncado, matriz 56/56 source blob y 56/56 record blob exactos, 14 módulos; evidencia retenida, no 56 nuevas invocaciones. Oracle blob 5793a3a9e310f6515d33fd86362324ba0f577a34 intacto. Canonical verify success, jobs ajenos skipped.

Stage05/PATCH02 ACCEPTED_GREEN; LAST_COMPLETED_STAGE=5. Stage02 conserva su clasificación reconstruida no original. Stage06 todavía no abierto; recuperar su contrato exacto antes de cualquier cambio. Sin main/merge/release/dispatch duplicado.
