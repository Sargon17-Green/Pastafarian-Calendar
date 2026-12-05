# Stage17 Patch08 contract — one-based drop residue to zero-based permutation rank

PROJECT_ID: PC-BRANCH-FORTRAN-ENGLISH

Status: implementation of the explicit Patch08 correction after accepted Stage16 Discovery08. Stage17 changes only the drop-value-to-rank conversion. It must reuse the accepted lexicographic zero-based unranker and preserve the Stage16 legacy observation unchanged.

## Normative conversion

For every signed arbitrary-precision drop value v, using Euclidean modulo with positive divisor 720:

1. oneBased = regularMod(v - 1, 720) + 1, with oneBased in 1..720.
2. rank0 = oneBased - 1, with rank0 in 0..719.
3. orderPatchFromValue(v) = oldPermutationUnrank0(rank0).

Equivalently, rank0 = regularMod(v - 1, 720). The implementation keeps the two-step one-based conversion explicit so the corrected boundary is auditable.

Stage16's legacyRankFromValue(v) = regularMod(v,720) and legacyOrderFromValue are immutable accepted observations. Do not alter src/big_integer.f90, src/discovery08_permutation_unrank.f90, the Stage16 contract, test, oracle or acceptance record. Put Patch08 in a separate module.

## API

- patchOneBasedFromValue(value): returns the one-based residue as integer(int64) in 1..720.
- patchRank0FromValue(value): returns the corrected zero-based rank as integer(int64) in 0..719.
- orderPatchFromValue(value, rank0, order, status): returns the corrected rank and calls the accepted oldPermutationUnrank0Checked; success status is 0 and the order is a permutation of [1,2,3,4,5,6].

## Inputs, outputs and independent oracle

Input is a signed arbitrary-precision BigInt. The independent Python oracle builds the 720 lexicographic permutations using itertools.permutations(range(1,7)); it must not import, parse or execute Fortran source. It may only execute the compiled Native probe and compare its output to the independently built table.

For each input, the oracle checks:
- one-based value equals ((v - 1) % 720) + 1;
- zero-based rank equals oneBased - 1;
- Native order equals the permutation at the corrected rank;
- Native order differs from the Stage16 legacy permutation at v % 720.

## Required tests and acceptance gates

1. Exhaustively exercise v=1..720: one-based values 1..720, zero-based ranks 0..719, exact normative outputs 720/720, and legacy divergence 720/720.
2. Exercise these signed and arbitrary-precision edge values: 0, -1, -720, 721, 720, a large positive integer, a large negative integer, and a second large positive integer. Require exact Euclidean one-based/rank results and corrected orders 8/8.
3. Confirm the accepted zero-based unranker still rejects ranks -1 and 720 with status 1 and an all--1 vector.
4. Independent oracle self-test: 720 unique permutations, lexicographic order, identity at rank 0, reverse at rank 719, and corrected one-based boundaries; 10/10 assertions.
5. Checked GNU Fortran compilation, Native exit 0, empty stderr, oracle exit 0 and complete artifact manifest are required.
6. Preserve Stage16's legacy module and its exact accepted-source pins. Stage17 must be a separate conversion module; no Stage01 recurrence or visible-drop integration.

## Scope exclusions

- Do not change the accepted Stage16 legacy behavior or its source/test/contract/oracle.
- Do not implement the full visible-drop recurrence, bowl mixing or twelve post-stirs.
- Do not claim full Stage01 acceptance.
- No merge, main-branch update or release.
