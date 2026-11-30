# Dart+עברית — Production readiness / Gregorian input boundary

PROJECT_ID: PC-BRANCH-DART-HEBREW
Authorization: user reopened development on 2026-11-28 to achieve a standalone production converter. No merge/main/release. KEEP_A_DEFAULT; no cache promotion. This is a production work item, not a new numbered historical stage.

## Scope and normative source

Locked specification blob 74c424b44eadd4ece3f29072ddbf873236557604, §§ A, B, Q, R, X.
F(c,t) uses two distinct civil days. Gregorian serial day 1 = astronomical year 1, January 1. Year 0 = 1 BCE. Integer BigInt civil dates are timezone-free. Invalid dates reject; no DateTime normalization. Gregorian leap rule and floor division apply equally to negative years. The civil-date adapter has no external package or subprocess dependency. It forwards exact serial days to the unchanged MonsterFiveFieldCalendar.

Gregorian serial encoding/decoding is not an inverse Pastafarian converter. The legacy calendarDateSpaghetti stub deliberately remains unchanged because Stage1 asserts rejection; use the public PastafariGregorianConverter. The public entry point lib/pastafari_calendar.dart exports PastafariGregorianConverter, GregorianCivilDate and MonsterFiveFieldDate, and the Stage3/Stage4 consumer gates verify that API. No additional API-consolidation prerequisite remains for this converter; publication is still a separate decision.

## §Q production path — current status

The earlier concern about the 138-interval preview no longer describes the production path. `MonsterYear5000Selector.select` calls `MonsterYearLocator.streamingPreview`, which calls `streamGateWindow`; it does not use `sentinelSearch` (the bounded 138-interval preview). The production streaming path traverses signed §O gaps from Foundation, validates each gap in 42..963, retains the nearest strict outside sentinels and all intervening gates, and fails closed at its explicit `maximumGapCalls=400000` budget.

### Accepted evidence

- Historical streaming-Q acceptance: run 46187149054, exact SHA `efc3d328a4e3223278eab72f5c94135e9d4e32f2`, completed/success. Job 141109493517: budget 834 checks, synthetic-near 1,792,704 checks, modern 1,855,741 checks. Job 141109493507: previous-year inverse 34 checks, year 4999, one transition, anchor-conditioned independent boundary tuple.
- The current SHA `31587670324fe158aa8e0f6dff180cd20184815c` has identical blobs for `monster_year_locator.dart`, `monster_year_selection.dart`, `monster_year_traversal.dart`, `production_streaming_q_tests.dart` and `production_inverse_previous_tests.dart`; therefore those accepted source-level results remain applicable without rerunning them.
- Current modern weave differential: run 46517883517, job 142198334363, 94,497 checks; independently reconstructed 2026-11-28 anchor with 31,488 prefix gaps, 32 candidates and rank 9; 42 months / 4,392 days; 4,935,676 bounded cells; exact full-count, rank and lexicographic identity.
- Current fixed-c inverse: same run, job 142198334494; Gregorian boundary 164,842 checks; differential inverse 4 independent samples / 159 checks; fixed-c inverse 178 checks, 285,354 ms, calculation day 2026-11-28. The Windows distribution job 142202111640 compiled the x64 executable and passed forward/inverse CLI round-trip for 2026-11-28. Artifact 15425769550; outer digest `340a59f3552bb26bf0e5116624b482aa012a52f3f2e8d66e365664850fb74006`; inner ZIP sidecar and bytes `a0ba7dcbd946a512ad9ab5034a1efbb5bb4480c6c5a41c5ec13c94bab6eb36dc` match.

### Remaining bounds and non-claims

- §Q remains explicitly bounded to 400,000 signed gap calls and must fail closed when exhausted; §R year traversal remains bounded to 64 transitions.
- The evidence establishes the tested modern fixed-calculation-day path and Windows x64 distribution. It is not a proof of every possible proleptic date, every far-boundary workload, or every target platform.
- Distribution remains a branch-only CI artifact. No merge, main-branch write, GitHub Release or pub.dev publication is authorized.
- The original proposed next step (implement streaming §Q traversal) is complete. Any broader date-range or platform expansion requires a separately scoped independent QA contract; do not reimplement or rerun already accepted source-identical work.

## Gate for this boundary only

Pure Dart native test via package import, Gregorian fixed §B anchors (-15055671, -278522), serial day 0 and 1, independent UTC DateTime oracle over full Gregorian 400-year cycle, sparse inverse checks, huge signed-year cycle identity, rejection of invalid dates and literal §X AC.1 (5000,10,503,20,56). No external oracle at runtime. Require formatter zero changes, analyzer clean, marker PRODUCTION_GREGORIAN_BOUNDARY_PASS and prior applicable regressions at exact SHA. Preserve logs; no acceptance from queued/failed runs. Not a production release or acceptance of modern date calculation.
