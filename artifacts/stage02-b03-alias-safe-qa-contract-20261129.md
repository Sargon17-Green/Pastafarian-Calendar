# Stage02 B03 — QA-only alias-safe `r_add_small` investigation

- Project: `PC-BRANCH-WAT-SPANISH`
- Branch: `WAT+Español`
- Baseline HEAD: `f031dfee573da890c8d24deb73185e80d9d3fe23`
- Locked normative source: `oracle/normative_calendar_wide.wat`
- Locked source Git blob: `70267bb5730678f81d6138a2224d6b8d9a193eb8`
- Scope: temporary QA copy only. The locked WAT, production sources, `main`, and protected branches are not modified.

## Finding

`r_add_small(dst, a, x)` originally materialized `x` in `$TMP1` and then called `r_add(dst, a, $TMP1)`. The `initial_bowls` call at source line 464 passes `$TMP1` as `a`, after the preceding `r_square` has placed the input there. Thus the helper overwrites its own input before the addition. This is an actual alias conflict in the current call graph, not a hypothetical or fabricated RED.

The exact source has 16 call sites (lines 318, 374, 402, 462, 464, 489, 509, 526, 541, 578, 582, 584, 757, 768, 776, 848). Line 464 is the sole call whose second operand is `$TMP1`. The other 15 do not alias the helper's original scratch. Calls with `dst == a` are safe in this helper composition because `r_add` first computes into `$TMP0` and only then saves into `dst`.

The same helper and the same 16 call sites occur in the related `oracle/normative_sauce_wide.wat` (blob `1047901e6eebbc09bc919a188a6f4c0bcad6a68b`) and `oracle/normative_wide_gate_year.wat` (blob `30879e58dc61197162b6dc8595ab95ef521cbd93`) copies. In all three exact blobs, line 464 is the only call that references `$TMP1`; the other 15 do not. This investigation targets the canonical calendar-wide module used by the B03 Native path; the two related copies are audited but not edited.

## Isolated correction

The generated temporary copy adds a dedicated `$TMP8` cell at address 4672 and changes only the scratch destination/source inside `r_add_small` from `$TMP1` to `$TMP8`. The original source contains no `$TMP8` or address 4672. QA exports are appended only to the temporary copy. The generated copy is compiled separately; the original WAT blob is verified before every preparation.

## Measurable QA contract

1. **Ordered input probes:** compare all six initial bowls for `(work, asked)` offsets `(0,-1)`, `(0,0)`, `(0,1)`, and `(1,0)` from the fixed foundation day. The independent oracle treats offsets as relative to the foundation; the WAT fixture adapter receives absolute Rata Die values.
2. **Complete final sauce:** run the full native sequence (hidden drops, 46 visible drops, six-bowl updates, and 12 post-stirs) and compare all six normative initial bowls, all six final bowls, and all six `ORDER46` entries against the committed independent Python oracle, which computes the complete sauce independently.
3. **Selector:** compare first residue, next-bowl mapping, direction, and selected rank for eight probes spanning all six bowl IDs and moduli 1, 2, 17, 127, 320, 921, and 922. The bowl-1 specialization is cross-checked against the committed independent selector oracle.
4. **Signed-year boundaries:** independently derive the fixed-work-day records for years 1, 0, and -1. Native WAT starts from the independently supplied year-1 record, computes years 0 and -1 using `wide_previous_year`. Each record is compared across all five fields: year number, opening index, closing index, opening day, and closing day. Also verify both index and day equality at adjacent close/open boundaries and the normative interval rule `open < target <= close`.
5. **Bounds:** Node heap cap 256 MiB, sampled process RSS cap 1 GiB, 300-second watchdog. A timeout or memory-limit termination is a failure, never a semantic PASS.

## Acceptance boundary

An initial exploratory run also tested `wide_next_year` as a reverse round-trip. That extra check did not reproduce the prior-oracle year-0 record; it is outside this task’s requested previous-year boundary gate and is preserved separately in the first run artifact (run 46302763582, artifact 15326906295). It is not represented as PASS and is not part of this contract.

A successful run proves only that this isolated alias-safe copy passes the enumerated B03 diagnostic. It does not modify or validate the locked original WAT, does not establish a production fix, does not accept Stage02, does not rerun SAVE(M), does not run the full five-field suite, and does not authorize Stage03, `main`, merge, or release. The independent year-boundary comparison is deliberately limited to years 0/-1 and their adjacent year-1 boundaries; broader five-field acceptance remains a later gate.

## Owner decision — 2026-11-30

Follow the Scroll literally. No added navigation rule, no inverse requirement. Table XIX, pinned commit 73a3ff88d34133a002f9bf6151fcdf3452b7b777, blob 291353f4e5a83bb3d958b7f98e32040ee00b9f8a: next uses seal 11 and previous uses seal 12. Preserve the prior failed exploratory round-trip evidence; it is not reclassified as PASS or expected RED. The revised QA supplements the existing two previous transitions with three forward transitions from independently generated year records 1, 0, -1. Each forward candidate list is enumerated shortest-to-longest with the same fixed work day, asked day equal to the source close, length 252..5778 and at least six gate gaps. Independent oracle selects rank using seal 11. Native must match all five record fields, preserve source, join both index and day, and satisfy open-excluded/close-included. Whether a forward result equals a record in the reverse chain is recorded, not asserted. No hardcoded output, no source lock change, no public navigation addition. Existing bounds and initial bowls, sauce, input and selector tests remain unchanged. This is diagnostic QA only, not Stage02 acceptance.
