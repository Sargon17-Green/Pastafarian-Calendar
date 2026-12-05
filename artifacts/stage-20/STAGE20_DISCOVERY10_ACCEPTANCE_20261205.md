# Stage20 / DISCOVERY10 — Acceptance record

**Status: ACCEPTED — expected RED observed.**

## Tested source and workflow evidence

- Repository: \`Sargon17-Green/Pastafarian-Calendar\`
- Branch: \`SQL+தமிழ்\`
- Tested source SHA: \`20d059aa7de9d9374f955b5d627adbf739ceb259\`
- Stage20 workflow run: \`47530368402\`
- Stage20 job: \`145705947874\`
- PostgreSQL / psql: \`17.12\`
- Reference exit: \`0\`
- Candidate exit: \`0\`
- The same run executed the Stage01–19 regression chain; all gates passed.
- Canonical Names Lock run \`47530368387\`, job \`145705947573\`: SUCCESS.
- Supplemental Stage01 Native PostgreSQL run \`47530368381\`, job \`145705947835\`: SUCCESS. Its separate artifact reports ordinary assertions 52/52 and isolation assertions 4/4. This is not a separate Stage20 Native run.

The initial diagnostic run \`47530010466\` was not accepted: its baseline fixture referenced the candidate-side table name rather than the baseline table name. The reference log identified the missing relation \`discovery09_permutation_expected\`. The fixture was corrected to read \`discovery09_synthetic_expected\`, and an explicit trace-divergence gate was added. No result from the failed run is counted as acceptance evidence.

## DISCOVERY10 contract implemented

The candidate adds exactly one production-namespace function:

\`pastafari_sql_tamil.legacy_in_place_bowl_stir_probe_discovery10(numeric[],numeric,integer,numeric[],integer[],numeric[])\`

It preserves the legacy sequential mutation for positions 1–6. At each position it reads the current B[id], B[prev], and B[next], calculates the stir value, and immediately writes the resulting value to B[id]. Later positions therefore observe earlier writes in the same stir. The function returns the six-step read/write trace, write vector, and final bowl array.

The independent PL/pgSQL oracle lives only in \`baseline_ref\` under \`pastafari_sql_tamil_test\`. It computes both the mutable legacy path and a frozen-snapshot/pending comparator. The candidate does not use the test schema, a frozen snapshot, or pending writes. PATCH10 remains absent and reserved for Stage21.

Inputs are the accepted Stage18 old-bowl state, raw drop, stir index, five-stone vector, PATCH08 order, and PATCH09 pours. The candidate independently reobtains order and pours through the accepted PATCH09 function; the test checks them against the frozen reference values.

## Measured results

| Dataset | Rows | Candidate equals mutable legacy oracle | Legacy final differs from snapshot | Trace differs | First trace divergence |
|---|---:|---:|---:|---:|---:|
| Synthetic permutations | 720 | 720/720 | 720/720 | 720/720 | Position 2 |
| Frozen real drops | 184 | 184/184 | 184/184 | 184/184 | Position 2 |

The first differing trace position is 2 in both datasets: position 1 has no earlier write to observe; position 2 is the first point at which the mutable path can read a value written at position 1.

The post-run independent CSV audit compared every row and found zero mismatches for order, pours, read IDs, trace, write vector, and final bowls: 720/720 synthetic and 184/184 frozen-real. This audit is supplemental to, not a replacement for, the SQL oracle and CI gates.

## Acceptance gates

- Stage01–19 regression chain: PASS.
- Stage18 DISCOVERY09 expected-red and Stage19 PATCH09 GREEN: PASS.
- Stage20 fixture: 720/720 synthetic and 184/184 frozen-real: PASS.
- Stage20 oracle: 720/720 synthetic and 184/184 frozen-real: PASS.
- Stage20 candidate order and pours: 720/720 and 184/184: PASS.
- Stage20 candidate trace, six writes, and final state equal the mutable legacy oracle: 720/720 and 184/184: PASS.
- Expected RED measured against frozen snapshot: 720/720 synthetic and 184/184 real, both first diverging at position 2.
- Repeated invocation exact: PASS.
- Invalid inputs and array bounds: PASS.
- Previous production function definitions unchanged: PASS.
- Exactly one new production function; SQL, IMMUTABLE, STRICT: PASS.
- Production route scope: PASS.
- PATCH10 absent: PASS.

## Artifact integrity

Stage20 artifact:

- Artifact ID: \`15936803715\`
- Size: \`1,412,352\` bytes
- SHA-256: \`4127f8afe96161184fecdcae0ef3563ae7f79f8b1d17817c0bc82b12fbe456b0\`
- ZIP entries / CRC: \`59/59\`
- Per-file artifact manifest: \`58/58\` verified
- Source SHA-256 entries: \`177\`
- Stage20 Git source locks: \`7/7\`

The downloaded ZIP was tested; no CRC errors were found. The artifact's per-file SHA-256 manifest was independently checked with zero failures. The Stage20 actual and expected CSVs were independently compared row by row.

Supplemental Stage01 Native artifact:

- Artifact ID: \`15936863747\`
- Size: \`1,387\` bytes
- SHA-256: \`9736619e0392a899f45a259a68f9006706091472fdac45a5b2d9cd80dd8b862c\`
- ZIP entries / CRC: \`3/3\`

## Change boundary and next stage

Only isolated Stage20 artifacts and its dedicated workflow were added/updated. No production \`sql/\` file changed. No main-branch write, merge, publication, or release was performed.

**Next: Stage21 / PATCH10.** Implement the frozen old-bowl snapshot and a pending value per physical bowl ID; calculate all six writes from the frozen snapshot and commit them only after position 6. Keep the Stage20 mutable-legacy path and its expected-RED regression intact. Re-run the independent 720 synthetic and 184 frozen-real checks together with Stage01–20 regression gates.
