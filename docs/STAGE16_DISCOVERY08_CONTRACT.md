# Stage 16 — DISCOVERY 08: raw zero-based permutation rank

PROJECT_ID: PC-BRANCH-CHAPEL-UKRAINIAN  
Base HEAD: 40378eef2b9596a6b837d10e5e8679e280c11083  
Status: CLOSED_EXPECTED_RED

## Canonical source contract

The six bowl IDs are `[1,2,3,4,5,6]`, with 720 lexicographically ordered permutations. The legacy function `oldPermutationUnrank0(rank0)` is valid only for zero-based ranks 0..719 and performs factoradic unranking. Discovery08 preserves that function and exposes the caller's raw input `dropValue-1` without applying the Patch08 normalization.

The mandatory Patch08 chain, not implemented in this stage, is:

```text
oneBased = regularMod(drop-1,720)+1
legacyRank0 = oneBased-1
order = oldPermutationUnrank0(legacyRank0)
```

The `v-1 ... +1 ... -1` sequence is intentionally not algebraically collapsed.

## Production route

`makeDiscovery08Context -> Discovery08Dispatcher -> legacyOrderFromDrop -> oldPermutationUnrank0(dropValue-1)`, entered only from accepted Stage15 Patch07. It uses the Stage15 visible-drop value for i=1. The zero-based unranker itself is tested at both valid boundaries: rank0=0 and rank0=719.

The safe adapter records an invalid rank as `outOfRange=true, hasOrder=false` instead of allowing an uncontrolled bounds failure. It does not normalize, modulo-reduce, or manufacture an order.

## Acceptance gate

- Chapel 2.10.0; compile timeout 240 s; Native timeout 60 s; VM cap 4 GiB.
- Stage1–15 regression steps and canonical names lock pass on the exact source HEAD.
- Valid zero-based boundary ranks 0 and 719 match the normative one-based ranks 1 and 720.
- Four fixed day pairs reuse Stage15's accepted first visible-drop value.
- Exactly 4/4 raw ranks equal `dropValue-1`, are greater than 719, and produce no permutation.
- Independent Python audit recomputes the Stage15 visible-drop value, raw rank, invalid-domain condition and normalized-domain diagnostic; it imports no Chapel code.
- Production modules do not import `NormativeOracle`; Stage15 sentinel and Stage12/13 history remain unchanged.
- Native exit 1 is expected only after the exact expected-red marker; runner exit 0; source HEAD/tree, compiler, logs, differential output, exit codes and SHA-256 manifest retained.

## Boundaries

Stage16 adds only DISCOVERY08 and the raw zero-based legacy unrank route. It does not apply modulo normalization, change the unrank algorithm, create a bowl alias, pour or stir bowls. Stage17 PATCH08 applies the explicit normalization chain. No main, merge or release.


## Attempt 1 adjudication

[2026-12-05 | STAGE16_ATTEMPT1_COMPILE_ONLY_FAILURE] Code HEAD cf8dbd52a045a3f691b41ce80bea7f5dfe284f2d; run47509873628; Native job145642466301 FAILURE at Stage1 compile preflight. Exact error: src/LegacyPermutationOrder.chpl:39 syntax error near 'in', caused by Chapel reserved loop identifier `index`. Stage1 Native tests and Stage16 Native NOT_RUN; no expected-red claim. Artifact15928108764 SHA256 981fbcb51011182d2576ab6a3b6699c7d069037846c0c1e48bab5bcd3a4c5804; CRC PASS; 3 members. Fix: rename loop variable to shiftPos; use typed bigint boundary constants and explicit output flags. Stage16 remains IMPLEMENTED_CI_PENDING.


## Acceptance evidence

Exact code HEAD `c5e1dfd793a30353bd17f88687fbd2b43f0f246c`; tree `cf7dda73cf20505f23457ac470f16be347dfd9e9`; run `47510067363`. Native job `145643069061` completed Stage1–16 execution steps successfully; Stage16 execution and artifact-upload steps both COMPLETED/SUCCESS. Verify job `145643069305` and GMP research job `145643069314` completed SUCCESS. The Native job remained IN_PROGRESS on later research-only steps at adjudication time.

Stage16 Native: Chapel 2.10.0; 38 checks; Native exit 1 with the exact expected-red marker; runner exit 0. The two valid unrank boundaries (rank0=0 and rank0=719) matched the normative oracle. Independent Python audit recomputed all four Stage15 visible-drop values, verified raw `dropValue-1` ranks are out of range in 4/4 cases, and verified the Patch08 normalized domain is valid in 4/4 cases.

Artifact `15928721806`, SHA256 `9f0b349d9f8ce0933731fd1203db9e6ecb1b5fa5a21884cb46d3bb11795e523b`; ZIP CRC PASS; manifest 7/7. Stage16 is CLOSED_EXPECTED_RED. Stage17 PATCH08 is the next stage.
