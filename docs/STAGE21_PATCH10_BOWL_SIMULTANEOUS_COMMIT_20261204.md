# Stage21 / PATCH10 — BOWL_SIMULTANEOUS_COMMIT

## Frozen plan and scope

The frozen 55-stage plan at commit 0c2bad7393f4d66b77f884520f8ab6f5025feedd, docs/CALENDAR_55_STAGES.csv row 21, defines PATCH10_BOWL_SIMULTANEOUS_COMMIT with expected evidence LEGACY_RETAINED_AND_FULL_REGRESSION_GREEN.

Stage20 established a deterministic, independently checked snapshot-commit contract. Stage21 adds that contract to the production PastafariCalendar unit. It does not alter the accepted Stage19 order mapping or next-bowl functions, and it does not move the test-only sequential seeded adapter into production.

## Production API

The production addition is ApplyVisibleDropsToBowls in src/PastafariCalendar.pas, operating on the existing production input types TCompletedVisibleHistory and TStoneSnapshotTable. It introduces TPastafariBowls and a 46-event state trace. It mutates the caller's bowl state to the final state and returns the order at drop 46 plus every post-event state.

For each visible-drop event i:

1. Resolve Order with the unchanged production BowlOrderForDropValue(Visible[i]).
2. Freeze Old := Bowls before calculating any bowl in this event.
3. Compute Pour[1..3] exclusively from Old:
   - Pour[1] = Save(Visible[i]^2 + Stones[i][WHEAT] * Old[Order[1]] + 3*i)
   - Pour[2] = Save(Visible[i]^2 + Stones[i][BARLEY] * Old[Order[2]] + 5*i)
   - Pour[3] = Save(Visible[i]^2 + Stones[i][SALT] * Old[Order[3]] + 7*i)
   - Pour[4] = Pour[5] = Pour[6] = 0.
4. For each position p, b = Order[p], prev = Order[Wrap1(p-1,6)], and next = NextBowlInDrop46Order(Order,b), compute:

   S = Old[b] + 2*Old[prev] + 3*Old[next] + Pour[p] + Visible[i] + Stones[i][StirStone[p]]

   New[b] = Save(S*S + 5*Old[prev]*Old[next] + i*p)

5. Commit the complete six-element New state only after all six values have been calculated. Save is the production BigSave operation and has the normative modulus semantics.

The production function must not read a bowl value written earlier in the same event. The only in-event reads are from Old. The sequential mutation remains isolated in Stage20BowlCommitAdapters.pas as a deliberately seeded test-only contrast.

## Regression and independent oracle

The Stage21 Native probe reuses the Stage20 independent Python-integer oracle and the Stage20 test-only seeded adapter. It compares:

- all 3,312 production per-event/per-bowl values to the independent oracle byte-for-byte;
- all 3,312 production snapshot values to the independent Stage20 snapshot adapter;
- the production final state to NormativeOracle.ApplyVisibleDropsToBowls on all 72 final cells;
- the production order and unchanged Stage19 next-bowl API for all 552 drops and six bowl IDs per drop (3,312 independent probe checks), plus 3,312 additional internal next-bowl API calls by the production transition itself;
- the sequential seeded contrast, with 3,300 expected RED, 12 expected MATCH, and zero unexpected outcomes.

The 12 date-pair corpus, day/count generation, 46 stone rows, seven hidden drops, 46 visible drops, six initial bowls, and all expected counts are defined by docs/stage20_bowl_simultaneous_commit_oracle.py. The Python oracle does not import or execute Pascal code.

## Acceptance gates

1. Static scope guard verifies the exact Stage21 changed-path set, unchanged NormativeOracle, and byte-for-byte retention of the Stage20 oracle, Stage20 adapters, Stage19 tests, and accepted source inputs.
2. FPC 3.2.2 Native compilation with range and overflow checks; bounded memory and finite CPU/wall time.
3. Exact byte differential for Native inputs, 3,312 state rows, and 72 canonical final cells.
4. Production snapshot trace equals the independent Python oracle and the Stage20 snapshot adapter; NormativeOracle final state agrees 72/72.
5. Expected seeded RED/MATCH counts are exactly 3,300/12; unexpected count is zero.
6. Exact-SHA Stage01, Stage02, Stage03, Canonical Names Lock, and full prior-accepted-stage regressions complete successfully.
7. Review run, job, raw log, exact SHA, uploaded artifacts, ZIP CRC, strict UTF-8, and SHA-256 manifests before Stage21 acceptance.

No main-branch change, merge, release, or publication is included.
