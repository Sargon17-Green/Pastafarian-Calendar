# Stage21 / PATCH10 — Acceptance record

**Status: ACCEPTED GREEN.**

## Tested source and CI

- Repository: Sargon17-Green/Pastafarian-Calendar
- Branch: SQL+தமிழ்
- Tested source SHA: 725605dcf46a2e35aca6aaefe1447ca3f2bac8b5
- Stage21 canonical workflow run: 47532152769
- Job: 145711523488 — completed SUCCESS
- PostgreSQL / psql: 17.12
- Reference exit: 0
- Candidate exit: 0
- The same candidate run executed Stage01–20 regressions; all required gates passed.
- Canonical Names Lock: run 47532152453, job 145711522363 — SUCCESS.
- Supplemental Stage01 Native run: 47532152519, job 145711522880 — SUCCESS. The separate artifact records 52/52 ordinary assertions and 4/4 isolation assertions. This is not a separate Stage21 Native run.

## PATCH10 implementation

The isolated candidate adds exactly one production-namespace function:

pastafari_sql_tamil.snapshot_pending_bowl_stir_patch10(numeric[],numeric,integer,numeric[],integer[],numeric[])

It uses the original bowl input as an immutable read snapshot for all six positions. Each computed write is stored in a pending array keyed by physical bowl ID. The pending array is write storage only; it is not used for id/prev/next reads. The final bowl array is returned after position 6.

The accepted Stage20 independent PL/pgSQL oracle supplies the frozen-snapshot trace, six writes, and final bowl array. The Stage21 reference workflow reruns the Stage20 fixture and oracle before exporting the Stage21 expected CSVs. No Stage21 candidate call is used by the oracle.

## Measured results

| Dataset | Rows | Snapshot candidate matches oracle | Stage20 legacy final/trace RED | First candidate-vs-legacy divergence |
|---|---:|---:|---:|---:|
| Synthetic permutations | 720 | 720/720 | 720/720 | Position 2 in every row |
| Frozen real drops | 184 | 184/184 | 184/184 | Position 2 in every row |

The Stage20 legacy function remained unchanged and matched its accepted mutable-legacy oracle for every row. The Stage21 candidate matched snapshot trace, writes, and final bowls for every row. Candidate order and pours also matched PATCH09 for all 904 rows.

An independent post-run CSV audit compared order, pours, read IDs, trace, writes, final bowls, and the Stage20 legacy outputs. It found zero field mismatches across all 720 synthetic and 184 frozen-real rows.

## Acceptance gates

- Stage01–20 regression chain: PASS.
- Stage20 mutable-legacy behavior preserved and still expected-RED: PASS.
- Stage21 snapshot trace / write vector / final bowls: 720/720 synthetic and 184/184 real: PASS.
- PATCH09 order and pours: 720/720 and 184/184: PASS.
- Every row's first candidate-vs-legacy trace divergence at position 2: PASS.
- Repeated invocation exact: PASS.
- Invalid inputs and array bounds: PASS.
- Previous production function definitions unchanged: PASS.
- Exactly one new production function; SQL, IMMUTABLE, STRICT: PASS.
- Frozen snapshot read scope and pending-write-only semantics: PASS.
- Stage20 legacy function unchanged: PASS.
- PATCH11 absent: PASS.

## Artifact integrity

Stage21 artifact:
- Artifact ID: 15937238407
- Size: 2,509,518 bytes
- SHA-256: 062d94ee12e9562c4cc604062f5625ca3803a26985e0382a315291848033181a
- ZIP entries / CRC: 64/64
- Per-file SHA-256 manifest: 63/63 verified
- Source SHA-256 entries: 189
- Stage20 source Git locks: 7/7
- Stage21 source Git locks: 7/7

The downloaded ZIP passed CRC testing. All 63 entries in the per-file manifest were independently rehashed with zero failures. The Stage21 expected and actual CSVs were independently compared row by row.

Supplemental Stage01 Native artifact:
- Artifact ID: 15938126871
- Size: 1,393 bytes
- SHA-256: b5a1d2a7bc70993c0f8937af5fcceac4ee641aad5553c3c1371b82ba08c6ffb7
- ZIP entries / CRC: 3/3

## Change boundary and next stage

The Stage21 commit changed only isolated Stage21 artifacts and its dedicated workflow. No production sql/ source changed. No main-branch write, merge, publication, or release was performed.

**Next: Stage22 / DISCOVERY11 — DROP46 order overwritten by post-stir order memory.** The measurable discovery contract is 46 drop rounds followed by 12 post-stirs, with 58 writes to one overwritable general order-memory location. The final source is STIR_12; the legacy query reads that overwritten memory rather than a latched DROP46 order. The required expected-RED surface is exactly three probes at positions 1, 2, and 6, with zero matches. No separate orderAt46 latch or PATCH12 next-bowl logic is introduced. Preserve PATCH00–10 and all Stage01–21 regressions; use an independent SQL/Python oracle. This is discovery only, not the fix.
