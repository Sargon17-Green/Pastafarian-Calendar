# Stage14 Discovery07 — grind table indexing

PROJECT_ID: PC-BRANCH-FORTRAN-ENGLISH

Stage14 is DISCOVERY 07. Stage15 is the separate PATCH 07 and is not implemented here.

Original specification: 06-implementation-prompt.md lines 708–711 (Patch07), 1914–1962 (normative visible-grind table and consumer loop), 3621–3678 (sentinel form in the exact spaghetti pseudocode), and 1003–1014 (Discovery procedure).

## Accepted prerequisite

- Stage13 Patch06 is accepted as ACCEPTED_NATIVE_PATCH, bounded to hidden-history routing.
- Tested Stage13 source: 81f32e63f120fc8846c2b31d1a0586645aff7bf4.
- Stage13 acceptance record commit: afe993f6996e1381eb71c0f2b936e5b65c397dc9.
- Stage13 Native run/job/artifact: 47413276779 / 145324197031 / 15882928285.
- Stage13 artifact SHA-256: 6284dd33c017e86831d00e73a8791636b7440472c21824f46ed711f499da3772.
- Stage13 source modules and tests are pinned and must remain unchanged.

## Normative table

The independent specification has eleven rows, requested by grind index 1 through 11:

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

## Discovery07 legacy contract

The historical assumption under investigation stores those eleven rows in a zero-based Fortran table with bounds 0:10, with no sentinel. The legacy consumer still requests grind indices 1:11 unchanged.

Consequences under GNU Fortran with bounds checking:

1. Request g=1 reads physical row 2, not normative row 1.
2. Requests g=1..10 read normative rows 2..11; all ten records diverge from the requested normative row.
3. Request g=11 is outside the declared upper bound 10 and must terminate with the checked bounds diagnostic.
4. The probe must not reach its completion marker.

Inputs: integer grind sequence 1..11.

Observable outputs: declared table bounds, ordered records for successful lookups, native exit code, stdout, and stderr.

Independent oracle: Python integer/tuple transcription of the eleven normative rows above. It must verify the exact ten-row shift, the missing eleventh result, and the checked 11 > 10 bounds failure. It does not import or parse the Fortran table.

Expected Discovery result: EXPECTED_RED consisting of 10/10 shifted rows plus the final checked out-of-bounds request. The Native workflow succeeds only when this exact wrong behavior is reproduced and independently identified.

## Explicit exclusions

- Do not add a sentinel row at index 0.
- Do not change the consumer's 1..11 loop.
- Do not normalize or clamp indices.
- Do not implement Patch07; its sentinel row and corrected 1..11 mapping belong to Stage15.
- Do not implement the complete visible-drop recurrence.
- Do not modify Stage13, its accepted history routing, or any earlier stage source/test.

The probe is compiled with -std=f2018 -Wall -Wextra -fcheck=all. The workflow bounds compilation and execution to 30 seconds and 1 GiB address space, records exact source identity, preserves per-process stdout/stderr/exit, verifies a SHA-256 manifest, and uploads the evidence archive.
