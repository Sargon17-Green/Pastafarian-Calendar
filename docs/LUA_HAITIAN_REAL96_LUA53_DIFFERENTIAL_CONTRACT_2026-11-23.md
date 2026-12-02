# Lua Haitian real96 frozen rank differential — QA-only gate

PROJECT_ID: `PC-BRANCH-LUA-HAITIAN`
Branch: `Lua+Kreyòl-ayisyen`
Date: 2026-11-23
Frozen predecessor: `7bac3d896c332976cde5e97f6527b84084ce95b2`
Existing real-count source blob: `df7a6d31714d111a93aced5ccb74a55c09fd78b1`
Frozen independent Python fixture blob: `96cdc8a766220b05bea2f34b5977aedd821b1985`

## Purpose and boundary

This is **not** Stage56, production composition, normative weaving, fullDate, merge, main or release. The accepted Lua5.3 *count-only* run (45087322675, job 137408816059, artifact 14781275883) attested the real 47-month, 5294-day vector: the 8654-digit total hashes to `e3d498d39d6b4dfc401a85b8d9135ff1089a81ace85565ac5dcb123870c09f34`. Full canonical run 45087322675 is `completed/failure` because a **different**, old, expensive real-year interval discovery ran out of CPU. Never rerun that job without new evidence.

The independent Python oracle and three locked witnesses were already frozen before the Lua implementation, in commit `9f38a405095ff87bf8e340a95ee37a7ace3e8136`. Do not regenerate this JSON as a way of passing the test.

## Contract

**Input:** `test/lua_haitian_real96_prefix_differential_qa.lua` receives `real` and an output TSV path. The exact attested 47-multiplicity vector is source-locked by its CSV SHA-256 `9c623663a0d48455634df29749e1034a322a412a1898d7b24a77c2e29d708154`. Prefix length is 96; ranks are one-based `FIRST=1`, `MIDDLE=floor((N+1)/2)`, `LAST=N`.

**Output:** Exactly three TSV lines in that order, each with tag, comma-separated 96 zero-based labels, positive decimal residual rank, positive decimal suffix count. Lua also emits small exhaustive/guard and resource receipt markers; no production API.

**Mechanism:** Pure Lua5.3 base-10^9 limb arithmetic with exact signed-64-bit row-normalized multiplication. Exact recurrence: `T(a,q) = T(a,q-1) + C(q+n[a]-2, n[a]-2) * T(a+1,q+n[a]-1)`; prefix remaining count equals a multinomial factor for already-open, non-exhausted labels times `T(opened,remaining-open-labels)`. The general rank chooser verifies the sum of all disjoint candidate branch cardinalities equals the remaining suffix cardinality; extreme ranks use direct smallest/largest nonzero candidate traversal, reducing unnecessary candidate evaluations. Each row-multiplication intermediate is bounded by `(BASE-1)^2 + 2*(BASE-1) = BASE^2-1 < 2^63`; `mulsmall` and `divsmall` intermediates are bounded below 2^53. Decimal limbs are emitted as nine digits.

**Independent comparison:** `test/lua_haitian_real96_differential_verify.py` compares exact ASCII prefix CSV bytes, 96-label bounds, all SHA-256 digests/lengths and residual edges against the pre-frozen Python fixture. It rejects noncanonical decimal strings and overlarge transcripts. Four mutated transcripts must be rejected. Six small domains are exhaustively enumerated with a distinct full-word permutation oracle: `(2,2), (3,2), (2,2,2), (2,3,2), (3,3), (2,2,2,2)`. The Lua module must reject rank 0, rank N+1, an overlength prefix, and four malformed vectors.

**Limits:** 47 labels, at most 6000 days, exactly 96 real prefix positions, at most 15,000 candidate branch evaluations per witness, total execution up to 600s wall/570s CPU/786432 KiB virtual memory in the focused workflow. Truncation, timeout, nonzero exit, nonempty stderr, fixture/source mismatch or failing comparison are **FAIL**, never expected-red/PASS.

**CI:** Reusable single `workflow_call` `.github/workflows/lua-haitian-real96-prefix-differential.yml` has SHA-locked source and fixture blobs, Lua5.3 syntax check, actual source HEAD, bounded execution, independent verifier, stdout/stderr/exit and resource checks, and raw ZIP artifact containing manifest, exact TSV, receipt and SHA256SUMS. The workflow is not evidence until an actual exact-SHA run/job/log/artifact is inspected. This QA gate does not bless a complete stage.

## Evidence and disposition

Commits with `[skip ci]` for isolation: initial code `dfe42635c73f5d98ceb00857e4ef2a0fd021a431`; optimized source `c6821e55cd467396aede74a8f9e6795c317c75af`, blob `3de016cedd67bfacd5c1bcb1678f2c694e575e2a`; verifier `2b8cd9b5f483dea1e6a43798901c6e00b8edad02`, blob `54efb6ee61f1fe0b2987b8255fad17134db98aba`; reusable workflow `d2eb2c751977cfdbc2dbcff0ae74a8002e908f81`.

Local LuaTeX (Lua 5.3 compatible) six exhaustive small domains / 41 exact ranks / 18 rank rejects / 4 malformed vectors PASS. FIRST and MIDDLE real prefixes and residual/suffix hashes matched frozen Python fixture in local evaluation; LAST and automated all-3 comparison pending at contract authoring, so **no real96 complete PASS claim**. No new GitHub Native/CI run claimed.

NEXT: Finish resource-bounded real96 local differential and verify all three; ensure canonical single workflow_call wiring; only then judge exact-SHA focused Native run by job logs and artifact SHA/CRC/manifest. Normative weaving/fullDate remain NOT_RUN.

## 2026-11-23 extreme-rank branch pruning (QA-only, source-lock revision)

The original extreme-LAST loop recomputed exact suffix cardinalities for every structurally legal next label. This is unnecessary: after any legal transition, append the remaining copies of already-open labels in increasing label order, then the still-unopened labels in order. This constructs at least one completion obeying increasing first and last occurrences, hence every structurally legal candidate has positive suffix cardinality. FIRST can choose the first legal label and LAST the last legal label; compute only the chosen branch's suffix count to update the one-based residual rank. A zero-cardinality assertion guards the constructive invariant. The non-extreme MIDDLE rank still checks the complete disjoint partition of all candidates.

Independent exhaustive model check (JavaScript, separate from Lua source): six tiny multiset domains `(2,2), (3,2), (2,2,2), (2,3,2), (3,3), (2,2,2,2)`; 141 unique reachable nonterminal prefixes, 176 structurally legal next transitions, 0 without a valid complete word. This is *static independent model evidence*, not a Lua5.3 run, CI pass, Native pass or complete three-witness differential. The focused workflow's source-blob lock was updated in the same commit; no canonical run was dispatched, and the unrelated CPU-aborted historical experiment was not repeated. Pending NEXT remains exact-SHA stock Lua5.3 focused job, full transcript, verifier and artifact integrity review.

## 2026-11-25 bounded Windows evidence and exact active-branch ratios

Windows v003 HANDOFF run 20261125T170142Z_fc88dfba SHA256 b257368059ec42b80490005ee0f0a8116936c7be50a92f2c7cbc654068b880ca: ZIP CRC 25/25, manifest 24/24, exact old HEAD 75634dc1e6df6983b1ed3b24bbfdd82b4c14ddba. Stock Lua5.3 small suite 41/41, 18 rank rejects, 4 vector rejects; FIRST exact frozen prefix/residual/suffix hash matched (8477 digits). WALL_CAP 600.11s, CPU 513.984375s, job commit 367544 KiB, exit 124. MIDDLE/LAST and full verifier not reached; Linux RLIMIT_AS not tested. Job accounting reported TotalProcesses=2 despite ActiveProcessLimit=1; unexplained, do not relax process-count acceptance.

QA-only optimization: define S_i as cumulative remaining multiplicities of active labels through i. Decrementing active label j changes its binomial factor by (r_j-1)/(S_j-1) and later factors by (S_i-r_i)/(S_i-1). The first active label closing at r_j=1 has S_j=1 and factor 1 disappears. The common suffix-row factor is T(opened,q-1). Each individual ratio is exact after multiplication because its old factor is present. Traverse active labels backwards to share transformed later factors. Opening a new label retains direct suffix computation; middle rank still sums every legal branch and compares against current cardinality. No change to DP recurrence, BigInt base, fixture, verifier, count source, caps or extreme-rank algorithm.

Local LuaTeX-compatible Lua selftest: 122 active-ratio vs direct cardinality checks and all 41 original exhaustive ranks, 18 rank rejects, 4 malformed vectors. Synthetic 47-label vector lengths 8..12 repeating, total 467, 96 prefixes: old and new all three TSV witnesses byte-identical; measured 1.60s vs 0.52s wall on same environment (one run each, not production timing). Actual 5294-day optimized run NOT_RUN. New source marker ACTIVE_RATIO_DIRECT=PASS checks=122; CI exact lock updated and Python isolated invocation. No Stage56, main, merge, production composition or fullDate. No canonical dispatch; [skip ci] avoids unrelated legacy rerun. NEXT exact new source Native bounded test, same frozen oracle and all four mutations.

## 2026-12-02 V004 Native timeout; exact integer convolution candidate (QA only)

V004 user ZIP SHA256 `55f406fc499799eb1c8db405ad07c741b7aa361885608621c191747fc6095e7e`: CRC 34/34, manifest 33/33, source blobs independently 6/6 at `1d06985dfa03934bed1de9ba2201b53a51cd3ef7`. Stock Lua5.3.6 122 active ratios, 41 small ranks, 18 rank rejects, 4 vector rejects PASS; real mode started, exit124, no real96.tsv, empty resource.txt, verifier NOT_RUN, cleanup PASS. Not accepted. No blind repeat.

Change only multiplication normalization in the QA candidate. Base 10^7 preserved; integer convolution sums coefficients then normalizes once per output limb. Operand cap 4096 limbs, coefficient plus carry < 4096*10^14 < 2^63; supported 6000-day/47-label counts fit well within the limb cap. Lua 64-bit integer semantics required. Candidate blob `09f4a5f865fbeca3ce9942b625dc4d962fd7d4ea`, SHA256 `d800954e0960f29bf75f7bedbd97a61b87bee6e543f747a06ba5f138eb8df513`. Local LuaTeX-compatible selftest unchanged (122/41/18/4), Python integer multiplication oracle 105/105 including 8654-digit operands. Synthetic 47-label vectors 467 and 937 days with 96 prefixes, all three old/new TSV witnesses byte-identical: SHA256 `d27a795e8bd52811aa069bc5f59dff6e3e88e3e84aa0f5d9e4efc9a528c9d8e7` and `b40c1938be6c2fa5b2d69353f9e4e26327fc5685b1dd7eea4f16d7162a26f034`. Single local timing samples 0.457/0.311s and 1.741/1.016s old/new, not Native or a full real prediction. GNU time outside timeout preserves failure resource receipt; local sleep control exit124 with metrics. All original 600s wall/570s CPU/786432KiB virtual memory, oracle, recurrence, count source, verifier and rank constraints unchanged. Next one new-source bounded stock Lua5.3 exact-SHA test, verify all three frozen witnesses and four mutations. No production/main/merge/FullDate/normative weaving.


## 2026-12-02 V005 Native timeout and V006 exact base-10^9 multiplication

V005 exact artifact `PC_LUA_HAITIAN_REAL96_NATIVE_20261202_184129_31508.zip`, SHA256 `3333dc7e77a7015e8b6182d2ad361a00f5d5841d2b8be6cebae64358422d4bbe`: CRC 34/34, SHA256SUMS 33/33, no unlisted entries; runner SHA256 `7c01cef067d7cefce7a647423ad60664bacb61332dc4553b718bade0c4dd2000`. Live branch and all six locked blobs match commit `9bff6ab0d3351f87066ab9f818b5b8333494a63d`. Stock Lua 5.3.6 syntax and small checks pass (122 active ratios, 41 exhaustive ranks, 18 rank rejects, 4 vector rejects). REAL96 started but timed out: exit 124; wall 600.35s, user 583.02s, sys 14.78s, combined CPU 597.80s, peak RSS 178832 KiB; no transcript/verifier; cleanup PASS. The measured CPU exceeded the 570s cap despite the previous `ulimit -t` wrapper; V005 is NOT_ACCEPTED. RSS is not a substitute for virtual-memory measurement.

V006 changes only the QA arithmetic implementation, the exact source lock/workflow and this contract. BigInt base is now 10^9. Multiplication uses row-normalized exact integer products; at each inner step, `x = out[k] + a[i]*b[j] + carry`, with each component bounded so `x <= (10^9-1)^2 + 2*(10^9-1) = 999999999999999999 < 2^63`. This requires a signed 64-bit integer Lua 5.3 runtime. `mulsmall` and `divsmall` intermediate values remain below 2^53; decimal serialization pads each lower limb to nine digits. The 4096-limb guard and all project caps remain unchanged.

Independent local test evidence (not Native): LuaTeX 1.18.0's Lua 5.3-compatible runtime completed the exact 5294-day, 47-label REAL96 calculation in 53.13s wall / 52.30s user / 1.09s sys, peak RSS 321772 KiB. It emitted FIRST/MIDDLE/LAST; the pre-frozen independent Python verifier returned `FROZEN_REAL96_LUA53_DIFFERENTIAL=PASS 3/3 SHA256+DECIMAL+96_CSV` and `MUTATION_REJECTS=PASS 4/4`, with empty verifier stderr. Separately, 105 independent BigInt multiplication cases (including 1000-limb operands) also matched Python arbitrary-precision integer products exactly. These local results demonstrate the candidate is promising, but do not replace the required stock PUC Lua 5.3.6 Native run.

Resource enforcement is tightened without raising any cap: V006 requires `prlimit`, performs a one-second CPU hard-limit control expected to terminate with signal exit 137 or 152, and launches the actual run under `prlimit --cpu=570:570 --as=805306368:805306368` with the existing 600s wall timeout. The reusable workflow uses the same limits and captures verifier stderr. The CPU and address-space caps, source vector, recurrence, rank-evaluation cap, frozen fixture, independent verifier, and production boundary remain unchanged.

NEXT: one Windows/Ubuntu-24.04 WSL Native execution on the exact V006 commit and source locks. Require stock Lua 5.3.6, CPU-limit preflight PASS, complete resource receipt within 600s wall/570s CPU/786432KiB virtual address space, three frozen witnesses and four mutation rejects, empty stderr, and clean workspace. No V005 rerun; no FullDate, normative weaving, production, main or merge.
