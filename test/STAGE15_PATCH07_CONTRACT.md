# Stage15 Patch07 — sentinel-preserving grind table

PROJECT_ID: PC-BRANCH-FORTRAN-ENGLISH

Original specification: 06-implementation-prompt.md lines 708–711 (Patch07), 1914–1962 (normative visible-grind table and unchanged 1..11 consumer loop), 3621–3678 (exact sentinel pseudocode), and 1013–1057 (Patch procedure).

## Accepted prerequisite

- Stage14 Discovery07 is accepted as ACCEPTED_NATIVE_OBSERVATION.
- Tested Stage14 source: b6867159a346884eb906f665a6f0f3c1be4c8cd6.
- Stage14 tree: 19d2c9b5934ed36d3fc03ff692b8262da487e5f6.
- Stage14 acceptance record: test/STAGE14_DISCOVERY07_ACCEPTANCE.md.
- Stage14 Native run/job/artifact: 47505888565 / 145632875508 / 15927062874.
- Stage14 artifact SHA-256: 9c59de0d2f045617ce26205df855c8c1af5997112a17005b4390389738920cce.
- Stage13 Patch06 remains accepted at tested SHA 81f32e63f120fc8846c2b31d1a0586645aff7bf4; Stage13 source and tests remain immutable.

## Patch07 contract

The Stage14 discovery07_grind_table module remains unchanged, including its historical table with bounds 0:10, its legacy lookup function, and the Stage14 expected-red probe.

Add a separate patch07_grind_table adapter with one fixed table of bounds 0:11:
- index 0 is a permanent sentinel row (0,0,0,0,STONE_NONE);
- indices 1..11 contain the eleven normative grind rows in their exact canonical order;
- the historical consumer loop remains grind=1..11 and indexes the same number directly;
- the sentinel is retained and is never consumed as a real grind.

Normative real rows:

| Grind | a | b | c | d | Stone kind |
|---:|---:|---:|---:|---:|---|
| 1 | 3 | 5 | 7 | 11 | WHEAT |
| 2 | 5 | 7 | 11 | 13 | BARLEY |
| 3 | 7 | 11 | 13 | 17 | SALT |
| 4 | 11 | 13 | 17 | 19 | BITTER |
| 5 | 13 | 17 | 19 | 23 | RED |
| 6 | 17 | 19 | 23 | 29 | WHEAT |
| 7 | 19 | 23 | 29 | 31 | BARLEY |
| 8 | 23 | 29 | 31 | 37 | SALT |
| 9 | 29 | 31 | 37 | 41 | BITTER |
| 10 | 31 | 37 | 41 | 43 | RED |
| 11 | 37 | 41 | 43 | 47 | WHEAT |

## Implementation boundary

- src/patch07_grind_table.f90 adds the sentinel-preserving adapter and exposes exact table lookup and bounds.
- Reuse the existing GrindRow type and stone-kind constants; do not duplicate or alter the Stage14 module.
- test/stage15_patch07.f90 explicitly observes bounds 0:11, the sentinel at index 0, and the unchanged consumer loop 1..11.
- The test does not implement the visible-drop recurrence or any other later-stage algorithm.

## Independent oracle and measurable gates

The Python oracle independently transcribes the sentinel and eleven normative tuples; it does not import, parse, or generate data from the Fortran source.

Required observations:
- declared bounds exactly 0:11;
- sentinel exactly 0|0|0|0|0|0;
- exactly eleven real rows, in order, for consumer indices 1..11;
- every row's five fields exactly equal the independent normative tuple;
- completion marker present, Native exit 0, and Native stderr empty.

Oracle self-test: 12/12. Native output must match the complete ordered expected-line list exactly. Compile with GNU Fortran -std=f2018 -Wall -Wextra -fcheck=all; compile and oracle execution are bounded to 30 seconds and 1 GiB address space. Preserve source commit/tree/parent/ref, source hashes, compile log/exit, Native stdout/stderr/exit, oracle self-test, oracle result, resource record, manifest, and artifact.

The push workflow runs Stage15 only after the same-push Stage14 Native job succeeds and the exact-SHA Stage13 job remains skipped. Canonical Names Lock's 8/8 required jobs are also required before Stage15 acceptance. A Stage15 Native PASS alone is not a complete stage acceptance.

## Explicit exclusions

- Do not remove or alter the Stage14 legacy 0:10 table.
- Do not delete the sentinel or move real rows away from 1..11.
- Do not change the consumer loop from 1..11.
- Do not clamp, normalize, or shift grind indices.
- Do not implement the complete visible-drop recurrence.
- Do not alter Stage13 or any earlier accepted stage.
- Do not mark Stage15 accepted until the exact new-SHA Native job, artifact, independent oracle, and required canonical gates are verified.
