# Stage21 PATCH10 — snapshot/pending bowl correction

## Authority and scope

This stage implements Patch 10 from the authoritative implementation prompt, revision 3. Patch 10 requires a snapshot of the pre-stir bowls, writes into a separate pending array, and a single commit only after all six positions have been computed. The original prompt specifies this explicitly at the Patch 10 definition and in the historical stir pseudocode.

Stage20 DISCOVERY10 remains preserved as the expected-red historical implementation. Stage21 does not delete or rewrite the Stage20 route, its test, its logs, or its scar.

## Input and transition

Input is the accepted Stage19 context: the six existing branch-local date pairs, first actual drop i=1, accepted Patch08 order, Patch09 pours, and first stone row. makePatch10Context retains the Stage20 route and its discovery10WorkingBowls output as historical evidence, but initializes the corrected Patch10 output from the original discovery09OldBowls state.

For each position 1..6:
- id = order[position]
- prev = order[wrap1(position-1, 6)]
- next = order[wrap1(position+1, 6)]
- s = vaultOld[id] + 2*vaultOld[prev] + 3*vaultOld[next] + pour[position] + drop + stoneByPos[position]
- pending[id] = SAVE(s*s + 5*vaultOld[prev]*vaultOld[next] + i*position)

All reads of bowl state come from vaultOld; all writes go to pending; bowls = pending occurs only after the six-position loop. SAVE is the existing one-based modulo 2^127-1 operation.

## Independent acceptance contract

- Exact-source Chapel 2.10.0.
- Stage1–20 exact-head regression.
- Compile <=240s; Native <=60s; VM <=4GiB; two Chapel threads.
- Native exit 0 and STAGE_21_PATCH10_GREEN=CONFIRMED.
- Independent Python oracle checks all six inputs and all 36 output rows, including bowl ID, old value, pour, patched value, snapshot value, and preserved Stage20 in-place value.
- Patch10 matches the snapshot oracle 36/36.
- Stage20 scar remains independently visible: position 1 controls 6/6, required positions 2,3,6 diverge 18/18, additional positions 4,5 diverge 12/12.
- Runner exit 0, canonical names lock PASS, retained ZIP CRC and manifest verified.

No Stage22, main, merge, release, or Stage6 acceptance is implied by this stage.
