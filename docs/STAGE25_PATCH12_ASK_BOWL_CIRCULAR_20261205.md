# Stage25 / PATCH12 — NEXT_BOWL_CIRCULAR

## Frozen plan and baseline

The frozen 55-stage plan at commit 0c2bad7393f4d66b77f884520f8ab6f5025feedd, docs/CALENDAR_55_STAGES.csv row 25, defines PATCH12_NEXT_BOWL_CIRCULAR with expected evidence LEGACY_RETAINED_AND_FULL_REGRESSION_GREEN.

Baseline branch HEAD: 9adc99edd82cbbfff338e7179b7f73979ad0f65f.
Pre-patch production source blob: 8287cb532c8fb7ee675c67f2fde15465267ccd39.
NormativeOracle.pas remains locked at cccddafdf05bc2eb409b060e6f873331b9e24d49.

## Production API

Add TPastafariAnswerStream with First: TBigInt and DirectionStep: Integer (-1 or +1).

Add AskBowlInSauceState(Sauce, QueriedBowlId, Seal). It must use NextBowlInSauceState, which follows the retained OrderAtDrop46 circular order, then compute:

First = Save((Sauce.Bowls[QueriedBowlId] + Seal + 181)^2
              + 179*Sauce.Bowls[NextBowl] + Seal)

DirectionNumber = Save((First + Seal + 194)^2
                       + 193*First + 197*Sauce.Bowls[6])

DirectionStep = +1 when DirectionNumber is odd; otherwise -1.

Invalid bowl IDs must be rejected through the existing NextBowlInSauceState range check. The function must not recalculate or replace the drop-46 order.

## Acceptance corpus and independent oracle

Use the twelve frozen Stage20 date-pair scenarios, all six queried bowl IDs per scenario, and fixed Seal=1. The Native probe compares production AskBowlInSauceState against the live legacy NormativeOracle.AskBowl path and checks all six post-stir bowl values and the retained order.

The independent Python-integer oracle reconstructs the twelve-round bowl state using the accepted Stage23 integer transition, derives the circular successor from visible drop 46, and independently computes First and DirectionStep. It does not execute or import Pascal code.

The accepted Stage24 diagnostic negative control is retained: replacing circular wrap with a linear clamp at the final order position must produce 12 RED and 60 coincidental MATCH; direction differs on 9 queries.

## Regression strategy

The Stage25 runner re-executes the accepted Stage23 and Stage24 Native probes and independent oracles on the patched production source. Separate existing workflows rerun Stage19/Stage14 prior regressions, Stage20, Stage21, earlier source-dependent stages, and canonical Names Lock. NormativeOracle.pas, BigInt.pas, Stage23 oracle, Stage24 oracle, and the accepted Stage23/24 probes remain unchanged.

## Scope exclusions

No AnswerAt, ChooseRankShort, or Stage26/Stage27 work in this patch. No change to NormativeOracle.pas, BigInt.pas, frozen plan, main, merge, release, or publication.

Initial implementation status: IMPLEMENTED_NATIVE_PENDING. Stage25 is not accepted until exact-SHA Native, Stage23/24 regressions, independent differential, full prior-stage CI, and artifact audit complete.
