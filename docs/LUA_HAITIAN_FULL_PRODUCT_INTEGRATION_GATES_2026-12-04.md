# Lua + Kreyòl-ayisyen — full-product integration and release gates

PROJECT_ID: PC-BRANCH-LUA-HAITIAN
OWNER_DECISION: OPTION_3_APPROVED_2026-12-04
WORK_BRANCH: work/lua-haitian-full-product-20261204
BASE_SOURCE_SHA: 02c0489360fcdd7f3060652ef870c2dbaffb2c0d
STATUS: IMPLEMENTATION_IN_PROGRESS / NOT_ACCEPTED
PRODUCT_RELEASE: NOT_READY

## 1. Scope and preserved boundaries

The owner approved the full-product scope on 2026-12-04, with progressive advancement after measurable acceptance gates and no additional ceremonial approvals for routine engineering work.

This authorization covers:
- the complete internal date-calculation pipeline, including the twelve final bowl stirs named `postStir12`;
- full year selection from Year 5000, forward/backward year traversal, cutlet structure and naming, month lengths, month weaving and month naming;
- the production `calendarDateSpaghetti(calculationDay,targetDay)` integration;
- compatibility, adversarial QA, Native/CI evidence preparation and a release-readiness review.

It does not authorize an actual merge to main, a release tag, publication, or deployment. Those remain separate release actions.

### Semantic correction: postStir12 is not a sixth date field

`postStir12` is an internal transformation of the six-bowl state after the 46 visible drops. It is not a component of the public date. The normative public date remains exactly five fields, in order:
1. year number;
2. cutlet name;
3. day within the cutlet;
4. month name;
5. day within the month.

No sixth date field is added by this work. The internal six-bowl state and the drop-46 permutation remain implementation state.

### Existing acceptance and holds

- POST441 remains accepted within its documented scope.
- REAL96 V007 remains accepted as `QA_ONLY_REAL96`; it is not FullDate or normative-weaving acceptance.
- Stage55 and its source/evidence remain historical accepted baseline; this work does not relabel or rerun Stage55.
- Issue29 remains open with `STOP_NEW_NATIVE_SOAK_DISPATCH=true`. No new Native soak, broad caller, or CI dispatch is allowed while that hold remains. The owner’s Option 3 scope decision does not silently clear this execution hold.
- The original `Lua+Kreyòl-ayisyen` branch is not used for development commits because its push workflow invokes the broad branch-specific Native matrix. Work is isolated on the branch named above. No PR or merge is opened by this contract.
- No resource limit may be increased merely to obtain a pass. A timeout or memory cap is evidence of an unresolved resource boundary, not permission to retry indefinitely.

## 2. Gate map

The gates are ordered dependencies. A later gate cannot compensate for an earlier failure.

| Gate | Scope | Minimum measurable acceptance |
| --- | --- | --- |
| P01 | postStir12 and production sauce composition | Six frozen six-bowl vectors match an independent arbitrary-precision Python implementation and the normative Lua oracle; exact twelve rounds; SAVE range; immutable input; A/B/A determinism; invalid shapes/ranges rejected; production sauce matches normative bowls and drop-46 order on three fixed input pairs |
| P02 | Gate stream and Year 5000 | Two feasible Year-5000 witnesses; exact gate gaps and candidate ordering; eight open/open+1/close/close+1 boundary probes; exact reference agreement |
| P03 | Adjacent-year traversal | At least two forward and two backward transitions; intervals contiguous and non-overlapping; each target belongs to exactly one year; year number and gate indices exact |
| P04 | Cutlet structure | Two independently constructed year witnesses; 6..17 cutlets; positive gate-interval lengths; exact coverage without gaps/overlap; required calculation-day gate respected; unique catalog names; first/last boundary probes |
| P05 | Month structure and weaving | 3..47 months; each length 4..123; lengths sum exactly to year length; every year day assigned once; first and final occurrences preserve month order; month occurrence ordinals exact; unique catalog names |
| P06 | Five-field date API | At least 12 distinct calculation/target pairs covering equal, earlier, later, negative-day and year-edge cases; exact five-field comparison with frozen normative outputs and independent checks; no partial output on error |
| P07 | Compatibility and isolation | Existing public probes remain callable; legacy source blobs unchanged; A/B/A, repeated calls, interleaving and error recovery pass; no global state leakage |
| P08 | Resource and supported input domain | Explicit safe integer window; bounded year-step count; finite timeout and memory ceilings; exact overflow rejection; no float-based comparison or silent truncation |
| P09 | Native acceptance | Stock Lua 5.3 syntax and test execution on the exact implementation SHA; exit 0; empty stderr; complete logs, checksums and evidence package |
| P10 | CI identity and workflow parity | A separately authorized, isolated workflow for the exact source SHA; completed job/log/artifact evidence; no broad caller; verify source and workflow blob locks |
| P11 | Release-readiness review | All P01-P10 accepted; documented API/compatibility, known limits, changelog, reproducible build/test evidence and artifact manifest; product release still NOT_READY until a separate release decision |

### Resource policy

The existing REAL96 bounded-QA ceiling is preserved as the initial outer safety boundary: 570 CPU seconds, 600 wall seconds and 786432 KiB address space. These values are ceilings, not a claim that FullDate will fit them. The earlier FullDate matrix's 60-second per-case / 600-second suite budget remains a tentative test budget. Any measured inability to meet the ceilings is reported as RESOURCE_UNSUPPORTED or NOT_EVALUATED. No silent increase or unbounded retry.

## 3. P01 implementation contract

The internal postStir12 transformation performs exactly 12 iterations. For each stir number (s=1,ldots,12):

1. Snapshot the six old bowl values.
2. Compute `saved = SAVE(sum(old) + 149*s)`.
3. Compute the one-based permutation rank `((saved-1) mod 720)+1`, then lexicographically unrank the permutation of bowl IDs 1..6.
4. For each position (p), let `id` be that permutation entry, and `prev` / `next` its cyclic neighbors:
   `x = old[id] + 3*old[prev] + 5*old[next] + saved + s + p^2`.
5. Assign:
   `new[id] = SAVE(x^2 + 7*old[prev]*old[next])`.

All arithmetic is exact BigInt arithmetic. Every input and output bowl is in the SAVE range [1,M], where M is the fixed modulus in the normative oracle. The input is exactly six dense bowl IDs; malformed, missing, extra, non-integer, or out-of-range bowls fail closed. The implementation copies the input and does not mutate or alias it.

Production files added/changed in this workstream:
- `src/post_stir_12.lua`: isolated implementation.
- `src/spaghetti.lua`: `postStir12Spaghetti` and `sauceSpaghetti` integration wrappers.
- `test/post_stir_12_tests.lua`: production/normative differential, frozen vectors, state and invalid-input checks, and three sauce parity witnesses.
- `test/post_stir_12_independent.py`: separate arbitrary-precision Python reference and six frozen vectors.

## 4. Current P01 evidence ledger

At the time this contract was written:

- Independent Python reference recomputation: PASS 6/6 vectors, 12 rounds each, 36/36 outputs within [1,M].
- Local Lua 5.4 integer-stub control harness: PASS 5 vectors, A/B/A repeat, input immutability and three invalid-input rejects. This is synthetic control-flow evidence only.
- Local Lua 5.4 execution of the production `post_stir_12.lua` algorithm with arbitrary-precision BigInt arithmetic and the exact SAVE rule: PASS 6/6 frozen vectors, A/B/A determinism, input immutability, output range and 5/5 invalid-input rejects. The temporary harness used a minimal `monster_base` import stub and invoked only the legacy remainder / SAVE paths; it is not stock Lua 5.3 Native evidence or an exact-SHA production environment receipt.
- Local sauce-wrapper control with a synthetic, shape-accurate 46-drop context: PASS six bowl outputs and six drop-order IDs. This validates wrapper control flow only; it is not end-to-end production sauce parity.
- Actual `test/post_stir_12_tests.lua`: NOT_RUN.
- Production `sauceSpaghetti` versus normative `Oracle.sauce`: NOT_RUN.
- Stock Lua 5.3 syntax/native: NOT_RUN.
- CI: NOT_DISPATCHED.
- FullDate, year selection, cutlets, month structure and weaving: NOT_ACCEPTED.

The independent Python vectors are frozen in the test source. The Lua test additionally compares the production implementation against the normative oracle; neither test imports the Python result into production.

## 5. Execution order and stop conditions

1. Complete P01 source review, Python self-test and exact fixture audit.
2. Run the bounded production/normative sauce differential only when a permitted Lua runtime is available; do not call this Native acceptance unless it is stock Lua 5.3 on the exact source SHA with the full receipt.
3. Proceed to P02 only after P01 is accepted.
4. Implement P03-P06 in dependency order. The month-weaving implementation must use exact polynomial-state counting/unranking; the prior vector-state oracle is not an acceptable production substitute for the real 47-month case.
5. Complete P07-P08 before any Native/CI request.
6. Do not dispatch Native soak or CI while Issue29's general hold remains. The owner scope approval does not revoke that hold.
7. Do not update main, merge, publish, tag, or claim release readiness until P01-P10 have exact-SHA evidence and the hold has been separately resolved.

## 6. Stage and baseline accounting

Stage55 remains the last accepted historical stage. This contract records a new full-product workstream and its gates without retroactively changing Stage55 or marking any new stage accepted. Stage numbering and `DEVELOPMENT_STAGE.md` will be updated only when the first new gate is ready to be formally opened with its exact source/evidence boundary; this is not an approval dependency for ordinary implementation work on the isolated work branch.
