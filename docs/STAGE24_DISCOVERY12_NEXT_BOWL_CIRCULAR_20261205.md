# Stage24 / DISCOVERY12 — NEXT_BOWL_CIRCULAR

## Frozen plan and question

The frozen 55-stage plan at commit 0c2bad7393f4d66b77f884520f8ab6f5025feedd, docs/CALENDAR_55_STAGES.csv row 24, defines DISCOVERY12_NEXT_BOWL_CIRCULAR with expected evidence EXPECTED_RED_AND_LIVE_LEGACY_PATH.

The discovery question is whether the live legacy AskBowl query path consistently uses the circular successor of a queried bowl in the order latched at visible drop 46, including the final-to-first wrap. Stage23 already accepted the production latch and twelve-stir state integration; this stage exercises the downstream live legacy AskBowl path and makes the circular dependency observable in the answer stream.

## Frozen baseline and scope

Baseline branch HEAD: 63b84ef29d864cdd029e4ea7f70e2542c00f6ac3.
Production source blob: 8287cb532c8fb7ee675c67f2fde15465267ccd39.
Live test oracle blob: cccddafdf05bc2eb409b060e6f873331b9e24d49.
Accepted Stage23 independent Python oracle blob: d8cf22bfee8b2ca9b4a6a426db4b95c2e805ae69.

Discovery-only scope: add a Native probe, independent Python oracle, runner, workflow, and this contract. Do not modify production source, NormativeOracle.pas, BigInt.pas, Stage23 accepted code, or the frozen plan. No Stage25 patch, main, merge, release, or publication.

## Live legacy path

For each of the twelve Stage20 frozen date-pair scenarios:

1. Reconstruct the production pre-stir state and drop-46 order.
2. Apply the accepted production PostStir12 transition and compare the resulting six bowls and retained order with the live legacy NormativeOracle.Sauce result.
3. For all six queried bowl IDs, call the production NextBowlInSauceState and the live legacy NormativeOracle.NextBowlInDrop46Order.
4. Call the live legacy NormativeOracle.AskBowl with fixed Seal=1. Record the first answer and direction step.
5. Check invalid bowl IDs 0 and 7 are rejected by both the production next-bowl API and the live legacy AskBowl path.

## Independent oracle

The independent Python verifier uses Python integers, the Stage23 accepted independent post-stir transition, and the frozen Stage20 canonical pre-stir bowls. It independently derives the drop-46 permutation, circular successor, AskBowl first answer, and direction step. It does not import or execute Pascal code.

For queried bowl b, circular successor n, final bowls B, and Seal=1:

First = Save((B[b] + Seal + 181)^2 + 179*B[n] + Seal)

DirectionNumber = Save((First + Seal + 194)^2 + 193*First + 197*B[6])

DirectionStep = +1 when DirectionNumber is odd; otherwise -1.

## Expected-red control

The negative control deliberately replaces the circular successor with a linear clamp: at the final position it points to the same bowl instead of wrapping to position one. This is a diagnostic wrong alternative, not a claim that the live legacy implementation fails.

Frozen-corpus expected contrast:
- 72/72 correct circular successor queries and 72/72 AskBowl streams match the independent oracle.
- The linear-clamp control differs on 12/72 next-bowl queries and 12/72 first answers; it changes the direction step on 9/72 queries.
- Full wrong-stream result: 12 expected RED and 60 coincidental MATCH.
- Both production and live legacy invalid-ID controls reject 0 and 7.

## Acceptance gates

- FPC 3.2.2 Native exit 0 with finite time and memory limits.
- 12 scenarios, 72 queries, 72/72 production next-bowl matches, 72/72 live legacy AskBowl matches, 72/72 final-bowl comparisons, 12/12 retained drop-46 orders.
- Independent Python verification with the exact 12 RED / 60 MATCH linear-clamp contrast and zero unexpected mismatches.
- 2/2 invalid-ID rejections for both production and legacy paths.
- Exact changed-path and source-lock checks; no production or accepted Stage23 source changes.

Initial implementation status: IMPLEMENTED_NATIVE_PENDING. Stage24 is not accepted until the exact-SHA Native run, independent differential, expected-red control, and artifact audit complete.
