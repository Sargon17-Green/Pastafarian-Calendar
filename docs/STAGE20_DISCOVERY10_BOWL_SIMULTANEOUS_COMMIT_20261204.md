# Stage20 / DISCOVERY10 — BOWL_SIMULTANEOUS_COMMIT

## Frozen plan and scope

The frozen 55-stage plan at commit 0c2bad7393f4d66b77f884520f8ab6f5025feedd, docs/CALENDAR_55_STAGES.csv row 20, defines DISCOVERY10_BOWL_SIMULTANEOUS_COMMIT with expected evidence EXPECTED_RED_AND_LIVE_LEGACY_PATH. This discovery does not implement a production patch or change the accepted Stage19 implementation.

## Source audit and production boundary

The current production module src/PastafariCalendar.pas contains the accepted Stage17/Stage19 APIs BowlOrderForDropValue and NextBowlInDrop46Order. It does not contain a production bowl-state transition procedure. The canonical existing bowl-state reference is test/NormativeOracle.pas::ApplyVisibleDropsToBowls.

Accordingly, this discovery makes a precise distinction:

- The live production path exercised on every visible drop is the unchanged Stage19 order mapping and next-bowl lookup API.
- The normative snapshot-commit behavior is read from and cross-checked against NormativeOracle.ApplyVisibleDropsToBowls.
- The sequential-commit behavior is a deliberately seeded, test-only adapter in test/Stage20BowlCommitAdapters.pas. It is not production code and is not a claim that a historical production defect existed.

No source module, NormativeOracle.pas, Stage18/Stage19 test, fixture, or accepted Stage19 artifact is changed.

## Measurable transition contract

For each of 12 deterministic calculation/target-day pairs, the independent oracle and Native probe construct the same normative counts, 46 stone rows, seven hidden drops, 46 visible drops, and six initial bowl states. The pairs are offsets from the frozen foundation day and cover equality, both directions, near-foundation values, signed large values, and signed-64 boundary-scale values.

The ordered (calculation offset, target offset) corpus is: (0,0), (0,1), (1,0), (0,-1), (-1,0), (-3,7), (7,-3), (123456789,-987654321), (-10^18,10^18), (10^18,-10^18), (2^63-1,2^63-2), and (-2^63+1,-2^63+2). Each actual day is FoundationDay plus its offset.

For visible-drop event i:

1. Resolve the six-bowl permutation from Visible[i] using the Stage19 production BowlOrderForDropValue API. The permutation must equal the independently enumerated normative permutation.
2. Freeze Old := Bowls at the beginning of the event.
3. Compute the pours from that event-start snapshot:
   - Pour[1] = Save(Visible[i]^2 + Stones[i][WHEAT] * Old[Order[1]] + 3*i)
   - Pour[2] = Save(Visible[i]^2 + Stones[i][BARLEY] * Old[Order[2]] + 5*i)
   - Pour[3] = Save(Visible[i]^2 + Stones[i][SALT] * Old[Order[3]] + 7*i)
   - Pour[4] = Pour[5] = Pour[6] = 0.
4. For each permutation position p, with b = Order[p], prev = Order[Wrap1(p-1,6)], and next = Order[Wrap1(p+1,6)], compute:

   S = Old[b] + 2*Old[prev] + 3*Old[next] + Pour[p] + Visible[i] + Stones[i][StirStone[p]]

   New[b] = Save(S*S + 5*Old[prev]*Old[next] + i*p)

5. Commit all six New[b] values together after all positions have been calculated.

The seeded expected-RED adapter changes exactly one semantic point: it retains the same order, event-start Pour, constants, and arithmetic, but commits Bowls[b] immediately at each position. Later positions therefore read values already written during the same event. No other input or formula is mutated.

Save(x) = 1 + ((x - 1) mod M), where M = 170141183460469231731687303715884105727.

## Independent oracle and corpus

docs/stage20_bowl_simultaneous_commit_oracle.py is a standalone Python-integer implementation. It independently computes day counts, work counts, stone recurrence, hidden/visible drops, initial bowls, factorial-unrank permutations, snapshot transitions, and seeded sequential transitions. It does not import or execute Pascal code.

The Native probe:

- Calls NormativeOracle.ApplyVisibleDropsToBowls and requires its final six-bowl state to equal the snapshot trace's final state (72/72 final cells across the corpus).
- Calls the unchanged Stage19 production order and next-bowl APIs for all 552 visible drops and all six queried bowl IDs (3,312 checks).
- Emits every one of the 3,312 per-event/per-bowl snapshot and seeded values, plus exact input rows and canonical final-state rows.

Independent expected classification, calculated before Native execution:

| Measure | Expected |
|---|---:|
| Scenarios | 12 |
| Visible-drop events | 552 |
| Bowl-state comparisons | 3,312 |
| Stage19 next-bowl API checks | 3,312 |
| Seeded expected-RED | 3,300 |
| Seeded expected-MATCH | 12 |
| Unexpected outcomes | 0 |
| Canonical final-state agreement | 72/72 |

Each scenario independently predicts 275 RED and one MATCH; all six final bowl values differ between the snapshot and sequential paths. The 12 matches are expected coincidences, not failures.

## Acceptance gates

1. Static scope guard pins the parent, exact changed-path set, production source blob, and normative oracle blob; it rejects changes to production, NormativeOracle, and Stage18/Stage19 files.
2. FPC 3.2.2 Native compilation with range and overflow checks; bounded memory and finite CPU/wall time.
3. Exact byte comparison of Native inputs, all 3,312 trace rows, and 72 canonical final-state rows against the independent Python oracle.
4. Exact expected-RED/MATCH totals and zero unexpected outcomes.
5. Exact agreement with NormativeOracle.ApplyVisibleDropsToBowls on all 72 final cells.
6. Preserve the accepted Stage19 code and test files byte-for-byte; the Stage20 Native probe exercises both production Stage19 APIs on all 3,312 current-SHA checks. The previously accepted Stage19/Stage18 exact-SHA evidence remains attached to Stage19 SHA 4de54b236393c894157bb689aab17e7015f79ffa; its old runner is not replayed against a later SHA because its own scope guard is pinned to the Stage19 parent.
7. Run the established prior-accepted-stage regression runner on the Stage20 SHA. Stage01/02/03 and Canonical Names Lock are separately triggered by the commit's tracked DEVELOPMENT_STAGE.md/test changes.
8. Review completed run, job, raw log, exact SHA, uploaded artifact, ZIP CRC, strict UTF-8, and internal SHA-256 manifest before Stage20 acceptance.

No merge, main-branch change, release, or publication is included.
