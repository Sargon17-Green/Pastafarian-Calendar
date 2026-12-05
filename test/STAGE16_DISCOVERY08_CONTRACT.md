# Stage16 Discovery08 contract — zero-based permutation rank observation

PROJECT_ID: PC-BRANCH-FORTRAN-ENGLISH

Status: Discovery only. The accepted predecessor is Stage15 Patch07. Stage16 must preserve and measure the legacy behavior; it must not implement Patch08.

## Source basis and explicit derivation

The original implementation prompt defines:
- Stage16 as Discovery08 and Stage17 as Patch08.
- \`oldPermutationUnrank0(rank0)\` as lexicographic factoradic unranking of six items, with a zero-based rank in \`0..719\`.
- Patch08's corrected conversion chain as \`oneBased = regularMod(v - 1, 720) + 1\`, then \`legacyRank0 = oneBased - 1\`, then \`oldPermutationUnrank0(legacyRank0)\`.

The discovery prompt does not spell out the defective caller expression separately. The minimal measurable legacy interpretation implied by Patch08's explicit correction is therefore:
\`legacyRank0 = regularMod(v, 720)\` — the one-based drop residue is passed directly to the zero-based unranker without subtracting one. The normative rank is \`regularMod(v - 1, 720)\`. This is a call-site offset, not a defect in lexicographic factoradic unranking itself.

For every integer \`v\`, these residues differ by one modulo 720, so a bijective unranker must return a different permutation. This contract makes that derivation explicit rather than silently treating it as an established historical observation.

## Measurable contract

**Input**
- A signed arbitrary-precision \`BigInt v\`, representing a drop value.
- A zero-based rank \`rank0\` in the closed range \`0..719\`.

**Legacy output**
- \`legacyRankFromValue(v) = bi_mod(v, 720)\`, using Euclidean modulo with positive divisor.
- \`oldPermutationUnrank0(rank0)\` returns the lexicographic permutation of \`[1,2,3,4,5,6]\` at zero-based factoradic rank \`rank0\`.
- \`legacyOrderFromValue(v)\` composes those two legacy operations. No \`v-1\` correction is allowed in the Fortran discovery module.

**Independent normative oracle**
- Construct all 720 permutations with Python \`itertools.permutations(range(1,7))\`.
- The corrected comparison rank is \`(v - 1) % 720\`, equivalent to the original prompt's \`oneBased = regularMod(v - 1,720)+1; legacyRank0=oneBased-1\`.
- For each input, verify the legacy output equals the permutation at \`v % 720\` and differs from the normative permutation at \`(v - 1) % 720\`.

## Required tests and acceptance gates

1. Exhaustively exercise drop values \`1..720\`; require 720/720 exact legacy rank/permutation outputs and 720/720 expected divergences.
2. Exercise signed and arbitrary-precision edges: \`0\`, \`-1\`, \`-720\`, \`721\`, \`720\`, a large positive integer, a large negative integer, and a second large positive integer; require 8/8 exact Euclidean residues and divergences.
3. Exercise unrank bounds \`-1\` and \`720\`; both must return status 1 and an all-\`-1\` output vector.
4. The independent oracle self-test must prove 720 unique permutations, lexicographic order, identity at rank 0 and reverse order at rank 719 (10/10 assertions).
5. Checked GNU Fortran compile, Native probe exit 0, empty stderr, independent oracle exit 0, and complete artifact manifest are required.
6. The Python oracle must not import, parse or execute any Fortran source. It may only run the compiled probe and compare its output with its independent permutation table.

## Scope exclusions

- Do not implement the Patch08 correction, \`orderPatchFromValue\`, or any \`v-1\` conversion in production Fortran.
- Do not integrate the complete visible-drop recurrence, bowl-mixing sequence, or twelve post-stirs.
- Do not change Stage13, Stage14 or accepted Stage15 source, contracts, tests or acceptance records.
- Stage16 acceptance is \`ACCEPTED_NATIVE_OBSERVATION\`, not a Patch acceptance. Stage17 Patch08 is the next correction stage.
