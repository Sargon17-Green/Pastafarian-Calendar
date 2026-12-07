# Stage36 / DISCOVERY18 — Year5000 stepwise year traversal

## Contract

Canonical development history for PATCH18 says a year is selected from the preceding year's gate; a `/365` year-number guess may be retained for telemetry, but the authoritative path starts at Year5000 and walks `NextYear` or `PreviousYear` one year at a time. The current branch contains the three selectors but no source symbol named `oldJumpGuess`; this discovery therefore does not claim to preserve a source-verified historical function.

## Bounded discovery model

- Fixed calculation day: `FOUNDATION=-15055671`.
- Start state: production `Year5000(C)`.
- Targets: `Gate(K)+delta`, with K in `{-240,-120,120,240}` and delta in `{-1,0,1}` (12 cases).
- Authoritative test path: while target > current close, call exactly one `NextYear`; while target <= current open, call exactly one `PreviousYear`.
- Per-call invariant: year number changes by exactly +1 or -1; final interval is `open < target <= close`; step count equals absolute distance from year 5000 and is bounded by 64.
- Independent oracle: `TNormativeCalendar.CalendarDate(C,target)` for the year number, plus its independent gate cache for exact opening/closing indices and days.
- Telemetry only: `guess365 = 5000 + trunc((target-C)/365)`. It is computed after the authoritative result and is never used to select, skip, or bound a year. It is an explicit diagnostic approximation, not a claim about an unrecovered historical source implementation.

## Acceptance

The Native probe must compare all 12 targets with the independent normative calendar, verify exact gate indices/days, one-step transitions, boundary convention and the 64-step cap. A Python verifier independently recomputes the telemetry formula and validates all emitted rows and counts. No production source changes are permitted in Stage36. Stage36 remains NOT_ACCEPTED until exact-SHA Native, artifact/manifest verification and differential pass; only then may Stage37/PATCH18 begin.
