# Stage 6 — DISCOVERY03: historical distance between day tags

Status: CLOSED_EXPECTED_RED on exact HEAD 9d12944f78bed5f667cc13c0a6f4de87cadc5901. Discovery 03 is accepted; Patch03 was a separate Stage 7.

## Canonical contract

The canonical implementation prompt defines stage ordinal 6 as DISCOVERY 03. Its historical defect is:

    oldDistance(c,t) = abs(dayTag(c) - dayTag(t))

The next stage, PATCH 03, is separately defined to replace a divergent legacy value with chronological distance and then add one. Therefore Stage 6 must expose the old tag-distance behavior without applying that correction.

The normative appendix defines the inclusive distance as:

    distance(c,t) = abs(t-c) + 1

The relevant canonical source was checked directly:
- 06-implementation-prompt.md, lines 668–684: Patch 03 legacy and correction.
- 06-implementation-prompt.md, lines 956–964: ordinal 6 is DISCOVERY 03 and ordinal 7 is PATCH 03.
- 06-implementation-prompt.md, lines 930–1049: each Discovery adds the current legacy defect, connects it to a real route, adds a regression, and preserves all earlier regressions.
- 06-implementation-prompt.md, lines 1767–1803: normative distance is inclusive chronological distance.

## Input and output contract

Inputs:
- calculationDay: arbitrary-precision signed Chapel bigint.
- targetDay: arbitrary-precision signed Chapel bigint.

For each input day d, the Stage 5 Patch02 route supplies its corrected day tag:
- d < FOUNDATION_DAY: 2 * abs(d - FOUNDATION_DAY)
- d >= FOUNDATION_DAY: 2 * abs(d - FOUNDATION_DAY) + 1

The Stage 6 production route must obtain both tags from separate real makePatch02Context calls. It must not calculate the tag through a copied formula in production and must not import NormativeOracle.

Output:
- discovery03CalculationTag: Patch02 tag for calculationDay.
- discovery03TargetTag: Patch02 tag for targetDay.
- discovery03LegacyOutput: absolute difference between those two tags.
- status discovery03Only and phase stoppedAtDiscovery03Boundary.

The returned context records that both Patch02 contexts passed their status and phase checks. Trace and metrics remain observational: production routing never reads them back to decide whether to proceed; tests inspect them independently. The legacy function accepts tags, not raw days, so its semantics are explicit.

## Isolated architecture

- Add src/LegacyDistance.chpl with only oldDistance(abs(tag difference)).
- Add Discovery03 phase/status and output fields to MonsterContext.
- Add Discovery03Dispatcher and makeDiscovery03Context.
- makeDiscovery03Context constructs two independent Patch02 contexts, validates each by status and phase, and dispatches only their corrected tag outputs to oldDistance.
- Branch traces and metrics are never read by production control flow; the tests assert both contexts' traces and metrics as observational evidence.
- Existing Bootstrap, Discovery01, Patch01, Discovery02, and Patch02 routes remain unchanged.
- No Patch03 module, adapter, correction, or normative fallback is added.
- Normative chronology is used only in tests and the independent Python audit.

## Measurable Native regression

The directed matrix contains 42 cases:
- Six local boundary/control pairs around FOUNDATION_DAY, each tested in both directions.
- Five arbitrary-precision pair families at 257, 300, and 521 bits, each tested in both directions.
- Both negative and positive sides, same-day controls, and reversed pairs are included.

Independent arithmetic predicts:
- 26 cases where oldDistance differs from abs(targetDay-calculationDay)+1.
- 16 controls where the values coincide.
- Reversal symmetry for all 21 unordered pairs.

The Chapel regression verifies:
- Both real Patch02 contexts were accepted.
- Both tags match an independently written test formula.
- The production result is exactly the legacy tag difference.
- The new route ends at the Stage 6 boundary.
- Prior route traces and metrics remain intact; the new metric appears only on the new route.
- The exact 42/26/16 counts are observed.

The Native regression executable is expected to exit 1 after printing the exact marker STAGE_06_DISCOVERY_03_EXPECTED_RED=CONFIRMED and the specified historical-divergence reason. The shell gate treats only that exact exit-plus-marker combination as expected RED and returns 0. Any compile error, timeout, missing marker, other exit code, invariant failure, or arithmetic mismatch fails the gate.

A separate Python audit recomputes every record using Python integers and the canonical foundation day, checks all 42 rows, checks reverse-pair symmetry, and confirms 26 divergences plus 16 controls.

## Acceptance gates

1. Chapel 2.10.0 Native compilation succeeds.
2. Stage 1 through Stage 5 regressions remain green: 51 + 27 + 115 + 48 + 77 = 318 checks, zero failures.
3. Stage 6 Native executable exits 1 only for the exact expected historical divergence; its runner exits 0 only after verifying that condition.
4. Independent Python audit passes 42/42 and confirms 26 divergences, 16 controls, and reversal symmetry.
5. Canonical names lock passes on the exact tested HEAD.
6. Run, job, logs, artifact, source SHA/tree, exit codes, and artifact manifest are retained and independently auditable.

Stage 6 acceptance is not a production-correctness claim: the expected RED is the intended historical Discovery state. Stage 7/Patch03 is not part of this contract and must not be implemented in the same stage.

## Exact-head acceptance evidence

- Run: 47415289854; Native job: 145329252627; all three workflow jobs completed SUCCESS.
- Exact checkout: 9d12944f78bed5f667cc13c0a6f4de87cadc5901.
- Stage 1–5: 318/318, zero errors.
- Stage 6: 42/42; 26 chronology divergences; 16 controls; exact expected-red marker; Native exit 1 and runner exit 0.
- Artifact: 15885235877; API digest SHA-256 f1e26aa6c93ffd287e187396f905f6f5bb8a0249b15c90a80a86e77ce5a4a977; CRC/manifest 7/7 verified.
- Stage 7 was accepted separately; it is not folded into this Stage 6 contract.
