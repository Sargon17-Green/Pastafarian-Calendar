# Stage16 / DISCOVERY08 — PERMUTATION_RANK_BASE

**Authorization:** explicit project-owner approval on 2026-12-04 for this Stage16-only seeded experiment.

**Classification:** isolated, deliberately seeded test-only legacy adapter. This is not evidence of a historical defect and must not be described as one.

## Normative contract

- Six distinct bowl identifiers: \`1..6\`.
- Lexicographic permutation ordinals are one-based: \`1..720\`.
- The zero-based unrank primitive accepts exactly \`0..719\`.
- Correct adaptation is \`unrank0(oneBasedOrdinal - 1)\`.
- Drop mapping is \`rank1 = ((dropValue - 1) mod 720) + 1\`, where modulo is the nonnegative remainder in \`0..719\`.
- \`test/NormativeOracle.pas\` remains unchanged and is the existing Pascal normative reference. Its blob is pinned by the runner.
- The independent Python oracle enumerates all permutations lexicographically using \`itertools.permutations\`; it does not reproduce the factoradic unrank implementation.

## Deliberately seeded mutation

\`test/Stage16SeededLegacy.pas::Stage16SeededBowlOrder\` validates the one-based input domain \`1..720\`, then deliberately passes that ordinal unchanged to the strict zero-based primitive. The missing \`-1\` is the only mutation.

Expected classification:
- Ordinals \`1..719\`: return the next lexicographic permutation; 719 seeded RED rows.
- Ordinal \`720\`: the zero-based primitive rejects rank 720; one expected range rejection.
- Corrected control \`unrank0(n-1)\`: 720/720 GREEN.
- No seeded MATCH rows and no unexpected outcomes.

## Bounded corpus and independent checks

1. Direct rank corpus: all 720 ordinals, including anchors \`1, 2, 120, 121, 719, 720\`.
2. Drop mapping corpus: 9 complete blocks × 720 values = 6,480 values. The quotient set is \`-3..3\`, \`10^35\`, and \`-10^35\`; this exercises negative, zero, positive, and very large signed inputs.
3. Invalid boundaries: seeded wrapper \`0\` and \`721\`; raw zero-based unrank \`-1\` and \`720\`; corrected control \`0\` and \`721\`; normative ordinal \`0\` and \`721\`. All eight must reject.
4. Native output is compared byte-for-byte with independently generated Python TSVs. Python independently checks every permutation, mapped rank, and order.
5. The Native probe exits \`1\` only for the deliberately observed seeded RED contract. The runner accepts that exit only together with exact counts, empty stderr, exact TSV verification, and the independent oracle summary.

## Scope protection

- No production source change.
- No change to \`NormativeOracle.pas\`.
- No Stage15 evidence is rewritten; Stage15 is re-run as an exact-current-SHA accepted-stage regression.
- Stage01/02/03 and the repository's existing accepted-stage/Canonical Names Lock workflows remain part of the push verification.
- Stage16 remains NOT ACCEPTED until the exact-SHA Native job, artifact, independent verification, prior-stage regressions, and Names Lock are reviewed.
- No Stage17 implementation, main/merge, or release is authorized by this decision.
