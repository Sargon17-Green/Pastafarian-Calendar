# Stage 19 — PATCH09: position-to-bowl aliases

## Source contract

The authoritative branch-local implementation prompt, revision 3, defines PATCH09 as:

`bowlAlias[position] = order[position]`

Every legacy-position bowl read used by a pour must resolve through that alias. The fixed-ID reader from Stage18 remains intact as the historical discovery path.

## Input and output

- Input is the accepted Stage18 context for the first visible drop (`i=1`), with the validated Stage17/08 permutation order, six initial bowls, and the original stone row.
- Build all six aliases, one for each position 1–6.
- For positions 1–3, compute the corrected pours through `oldBowls[bowlAlias[position]]`:
  - `SAVE(drop² + wheat * aliasedBowl(1) + 3*i)`
  - `SAVE(drop² + barley * aliasedBowl(2) + 5*i)`
  - `SAVE(drop² + salt * aliasedBowl(3) + 7*i)`
- Positions 4–6 remain zero.
- Preserve Stage18's fixed-ID output and all earlier context. Stage19 adds one trace entry and two metrics, and stops at its own boundary.
- This stage does not add snapshot/pending writes or stirring; those belong to later stages.

## Acceptance oracle

A separate Python oracle independently recomputes the visible drop, rank, lexicographic order, initial bowls, and all six alias/pour outputs for the four inherited date pairs and the two rank endpoints (0 and 719).

Required exact coverage:
- 36/36 aliases equal the canonical order.
- 18/18 active pours equal the independently computed aliased-bowl result.
- 18/18 inactive positions equal zero.
- Stage18's fixed-ID path remains unchanged and retains its 13 divergences and 5 active agreements.

## Execution limits

- Chapel compiler 2.10.0.
- Compile timeout 240 seconds.
- Native timeout 60 seconds.
- Virtual-memory cap 4 GiB.
- Two Native worker threads per locale.

## Acceptance and next stage

Stage19 is accepted only on the exact source HEAD when all Stage1–18 regressions pass, Stage19 Native exits 0 with the GREEN marker, the independent Python differential passes, canonical names lock passes, and the retained artifact's CRC and manifest verify. Stage20 DISCOVERY10 may begin only after this acceptance. No main, merge, or release is authorized.


## Acceptance — 2026-12-05

Stage19 PATCH09 is accepted on code HEAD `d5f2c51da54a01fdd0397431485efd67b6b26630`, tree `5f1fe2a96b9dfe85d9b5ec3ccf4d5dc9b4cfdc36`.

- CI run `47529699606`; all Stage1–19 execution steps completed successfully on the exact code HEAD.
- Stage19 Native step 38 completed success: 165 checks, Native exit 0, runner exit 0, Chapel 2.10.0.
- Independent Python differential: 36/36 aliases, 18/18 active pours, 18/18 zero positions; Stage18 scar preserved (13 divergences, 5 agreements).
- Canonical names lock and verify job completed success.
- Artifact `15935874934`, SHA-256 `d277c8a80e7b6d3e78a8b9c3d23c93b84e8f30a24a4ecfcb7c56a0aab35e1147`; CRC 9/9; manifest 7/7.
- The enclosing Native job and workflow remain `in_progress` only on the separate non-gating research-only tail. No overall workflow success is claimed; this does not invalidate the completed Stage1–19 acceptance gates.

Stage20 DISCOVERY10 is next. Before implementation, recover the exact probe fixture and expected-red scope from the authoritative project contract; do not guess. Stage21 PATCH10 snapshot/pending logic remains out of scope. No Stage6 acceptance, main, merge, or release.
