# Stage 17 — PATCH 08: normalize one-based order before zero-based unrank

PROJECT_ID: PC-BRANCH-CHAPEL-UKRAINIAN  
Base HEAD: c5e1dfd793a30353bd17f88687fbd2b43f0f246c  
Status: IMPLEMENTED_CI_PENDING

## Canonical patch chain

Preserve the exact three-step chain; do not algebraically collapse it:

```text
oneBased = regularMod(drop-1,720)+1
legacyRank0 = oneBased-1
order = oldPermutationUnrank0(legacyRank0)
```

The zero-based legacy unranker remains unchanged and continues to accept only 0..719. Patch08 changes only the caller's rank normalization.

## Production route

`makePatch08Context -> Patch08Dispatcher -> patchedOrderFromDrop`, entered only from the accepted Stage16 Discovery08 expected-red context. It records the raw drop value, one-based order number, normalized zero-based rank, and resulting six-ID permutation separately.

## Acceptance gate

- Chapel 2.10.0; compile timeout 240 s; Native timeout 60 s; VM cap 4 GiB.
- Stage1–16 regression steps and canonical names lock pass on the exact source HEAD.
- Four fixed day pairs reuse the accepted Stage15 first visible-drop values.
- Exactly 4/4 one-based order numbers lie in 1..720; exactly 4/4 legacy ranks lie in 0..719.
- Exactly 4/4 returned orders are permutations of IDs 1..6 and match `NormativeOracle.permutationUnrank1(oneBased)`.
- Independent Python audit recomputes visible drops, the explicit modulo/one-based/zero-based chain and factoradic permutations; it imports no Chapel code.
- Stage16 raw-rank expected-red evidence remains preserved; Stage15 sentinel and Stage12/13 history remain unchanged.
- Production modules do not import `NormativeOracle`; Native exit 0; runner exit 0; source HEAD/tree, compiler, logs, differential output, exit codes and SHA-256 manifest retained.

## Boundaries

Stage17 applies only the rank normalization chain. It does not alias or reorder bowl contents, pour, stir, or implement later stages. Stage18 DISCOVERY09 follows only after acceptance. No main, merge or release.
