# Stage21 / PATCH10 — frozen snapshot with pending commit

## Status and boundary

Stage20 / DISCOVERY10 is accepted. It establishes the legacy behavior: six positions read the same mutable bowl array and immediately write each result, so later positions observe earlier writes. Stage21 implements the correction, without changing the Stage20 probe or its expected-RED regression.

This is an isolated candidate overlay. No production sql/ source, main branch, merge, publication, or release is in scope.

## Inputs

The candidate receives the same six inputs as Stage20: oldBowls (one-based six-element numeric array), integer drop in 1..2^127−1, stir index i in 1..46, one-based five-stone vector WHEAT/BARLEY/SALT/BITTER/RED, six-element PATCH08 order, and six-element PATCH09 pours (positions 4–6 are zero). Stone kind by position is [1,2,3,4,5,1].

## PATCH10 semantics

Freeze the input bowl state once as oldBowls. For each position 1..6:
- id = order[position]
- prev = order[wrap6(position−1)]
- next = order[wrap6(position+1)]
- Read id, prev, and next values from oldBowls, never from pending.
- s = oldBowls[id] + 2*oldBowls[prev] + 3*oldBowls[next] + pours[position] + drop + stones[stoneByPos[position]]
- write = save_value(s*s + 5*oldBowls[prev]*oldBowls[next] + i*position)
- Store write in pending[id], keyed by physical bowl ID; do not commit it to the read snapshot.

After position 6 only, return the final bowl array obtained by applying all six pending values to oldBowls. Return the six-step snapshot-read trace and writes in position order.

## Independent oracle and inputs

The accepted Stage20 PL/pgSQL oracle computes both legacy_trace / legacy_writes / legacy_final_bowls and snapshot_trace / snapshot_writes / snapshot_final_bowls in baseline_ref. Stage21 reuses the frozen-snapshot outputs as the independent oracle; it does not call the Stage21 candidate. The reference workflow reruns Stage20's fixture and oracle before exporting Stage21 expected CSVs.

Inputs are all 720 accepted Stage18 synthetic permutations and all 184 frozen real drops from the four Stage10 cases. PATCH09 order and pours are rechecked against the frozen values.

## Acceptance gates

- Candidate trace, six writes, and final bowl state equal the independent snapshot oracle for 720/720 synthetic and 184/184 frozen-real rows.
- Candidate order and pours equal accepted PATCH09 values for all 904 rows.
- Stage20 mutable-legacy candidate remains unchanged and continues to match the legacy oracle.
- Candidate-vs-legacy expected RED remains 720/720 synthetic and 184/184 real; every row's first trace divergence is position 2.
- Stage01–20 regressions remain active and GREEN.
- Exactly one new production-namespace function, SQL, IMMUTABLE, STRICT; all pre-existing definitions unchanged.
- Input bounds, invalid arrays, repeated invocation, frozen-read scope, and absence of PATCH11 objects are tested.
- No production sql/ file, main branch, merge, publication, or release change.

## Implementation invariant

The pending array is write storage only. Every calculation and every id_value / prev_value / next_value in the trace must read from oldBowls. The only read from pending is preservation of other bowl IDs while constructing the next pending array.
