# Stage22 / DISCOVERY11 — ORDER_AT46_LATCH

## Frozen plan and question

The frozen 55-stage plan at commit \`0c2bad7393f4d66b77f884520f8ab6f5025feedd\`, \`docs/CALENDAR_55_STAGES.csv\` row 22, defines \`DISCOVERY11_ORDER_AT46_LATCH\` with expected evidence \`EXPECTED_RED_AND_LIVE_LEGACY_PATH\`.

The question is whether \`OrderAtDrop46\` remains latched to the order selected by visible drop 46 after the following 12 post-stir rounds. \`PostStir12\` computes a new order for each stir from the saved bowl sum; its twelfth order is not the drop-46 order. A consumer that replaces the stored drop-46 order with the final stir order will therefore answer some next-bowl queries differently.

## Contract

For each of the 12 frozen date-pair scenarios:

1. Recompute counts, stones, hidden drops, visible drops, and initial bowls through the live \`NormativeOracle\` input path.
2. Run the Stage21 production \`PastafariCalendar.ApplyVisibleDropsToBowls\` transition and capture its \`OrderAtDrop46\` and pre-stir final bowls.
3. Run the live legacy \`NormativeOracle.Sauce\` path, which latches \`OrderAtDrop46\` before \`PostStir12\` and retains it in \`TSauceResult\`.
4. Independently apply \`NormativeOracle.PostStir12\` to the Stage21 production pre-stir bowls; require all six final bowls to equal the live legacy \`Sauce\` result.
5. For each of six bowl IDs, compare the Stage21 production next-bowl API with \`NormativeOracle.NextBowlInDrop46Order\` on the live legacy result.
6. The independent Python oracle computes the twelfth post-stir order from the pre-stir canonical bowls, then seeds the wrong alternative that substitutes that order for the latched drop-46 order.

## Independent oracle and expected contrast

\`docs/stage22_order_at46_latch_oracle.py\` uses Python integers and the Stage20 independent canonical pre-stir bowls. It independently implements \`Save(x)=((x-1) mod (2^127-1))+1\`, lexicographic permutation unranking, and all 12 post-stir transitions. It does not import or execute Pascal code.

Expected result for the frozen corpus:

- 12/12 scenarios: drop-46 latched order differs from the twelfth post-stir order.
- 72/72 live legacy next-bowl queries agree with the drop-46 latch.
- The deliberately wrong last-stir-order substitution yields 61 expected RED and 11 coincidental MATCH results across the 72 bowl queries.
- 72/72 post-stir final bowl values match the independent Python oracle.
- Unexpected mismatches: zero.

The 11 matches are not evidence that the latch is unnecessary; they are positions whose successor happens to coincide under the two different permutations. The expected-red contrast is diagnostic, not a production failure.

## Scope and acceptance gates

This is a discovery-only change. It adds a Native probe, independent oracle, runner, and workflow. It does not modify \`src/PastafariCalendar.pas\`, \`test/NormativeOracle.pas\`, the accepted Stage19 APIs, or the Stage21 production implementation. Stage23/PATCH11 remains unstarted.

Acceptance requires exact changed-path and source-lock checks, FPC 3.2.2 Native execution under finite resource limits, all 12 live legacy latch comparisons, all 72 next-bowl checks, all 72 final-bowl comparisons, Python verification of the 61/11 seeded contrast, and prior accepted-stage regressions.


## Acceptance record — 2026-12-05

Stage22 / DISCOVERY11_ORDER_AT46_LATCH is accepted on exact branch HEAD
`f4820489e6133004d5591a449923a43082ad38a6` (tree
`267a43a369046d8af5303a3fb680f8e5f9fec5bd`, discovery baseline
`20e60b0f7d75acf41bf5eea3c10e4826b2b3002a`).

- Native run `47443359095`, job `145426494311`: completed SUCCESS. FPC 3.2.2;
  native exit 0; 12 scenarios, 72 bowl queries, 72 post-stir final values;
  12/12 drop-46 latches, 72/72 live legacy next-bowl matches, 0 unexpected.
- Independent Python-integer recalculation of the downloaded `native.tsv` and
  `expected.tsv`: 72/72 rows exact; all 12 final-stir orders differ from the
  drop-46 latch; the deliberately wrong recomputation gives 61 RED and 11
  coincidental MATCH results.
- Stage22 artifact `15898177829`, 372636 bytes, SHA-256
  `686919227519032fee07b4a7750e3f662b68188b7aa05288d8159997cd73fa25`;
  outer and nested ZIP CRC checks, strict UTF-8, 22-entry SHA-256 manifest,
  and source/tree/baseline identity all verified.
- Static scope guard confirmed exactly five Stage22-only paths changed from the
  baseline; the production `PastafariCalendar.pas` blob and
  `NormativeOracle.pas` blob remained unchanged.
- Prior accepted-stage regression job `145426494007` completed SUCCESS on the
  same SHA; artifact `15898657315`, SHA-256
  `871398dee9811b31cfbead8757d91242a6144e12b1cbd7e17026960de24920f4`.
  The 275-file artifact passed ZIP CRC and strict UTF-8 checks; Stage03,
  Stage05/07/09/11/12-historical/13/15 and Stage19/18 regressions reported no
  unexpected failures.
- Stage01 Native run `47443359091`, job `145426494318`, completed SUCCESS on
  the same SHA; 30/30 exit markers were zero. Its 29767-byte raw log SHA-256 is
  `f8c53637ea47cc667087a334405b1edde503032ac82e965912fb0f90ac6af323`.
  The job's UTF-8 verification step passed 7/7 static labels, 12/12 dynamic
  labels, and the full log.
- Canonical Names Lock run `47443359062`, job `145426493721`, completed
  SUCCESS after checking out exact SHA `f4820489e6133004d5591a449923a43082ad38a6`.

Stage22 is accepted. Stage23 / PATCH11_ORDER_AT46_LATCH is now the next stage,
per frozen plan row 23; no production code, main branch, merge, release, or
publication was changed by this acceptance record.
