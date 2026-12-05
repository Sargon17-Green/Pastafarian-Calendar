STAGE32 / DISCOVERY16 — YEAR_LIMIT_5778
Date: 2026-12-05
Branch: Object-Pascal+Português
Plan source: Stage32 label and expected-evidence wording from prior branch handoff; no frozen plan file is checked into this repository or found in the targeted connected-plan search.
Expected evidence: EXPECTED_RED_AND_LIVE_LEGACY_PATH

Status
<ACCEPTED> on current exact verification SHA d9b1d56213912b7d301da025ce5f20c56dde9e04. Native run 47527354525/job 145696745303 completed SUCCESS; its artifact was independently downloaded and audited. No production or legacy source has been modified.

Legacy year-limit finding
test/NormativeCalendarOracle.pas defines YEAR_MIN_DAYS=252 and YEAR_MAX_DAYS=5778. TNormativeCalendar.ValidYearPair uses the inclusive predicate 252 <= L <= 5778 and requires a gate-index distance of at least six. Year5000, NextYear, and PreviousYear use YEAR_MAX_DAYS to bound their candidate searches.

This is a live legacy/test-oracle path, not a production date/year API. src/PastafariCalendar.pas does not expose CalendarDate/year conversion and contains no 5778-day year-limit implementation. Production API absence is a scope finding, not the expected-red result.

Observed expected-red and live legacy path
- Run 47525340784/job 145690565911 on SHA 32d6a6262428d26b074dda0f18086f3591774bed exited 217 with EIntOverflow.
- The line-info stack proves the live path: CalendarDate (NormativeCalendarOracle.pas:595) -> BuildYearStructure (:577) -> CountAll (NormativeFamilies.pas:474) -> CountState (:445) -> MemoTryGet (:393) -> FindSlot (:352) -> HashKey (:342).
- HashKey implements FNV-1a 64-bit: offset basis UInt64($CBF29CE484222325), xor each byte, multiply by UInt64(1099511628211). The UInt64 multiplication intentionally wraps modulo 2^64; FPC -Co traps this wrap as EIntOverflow.
- A full unchecked CalendarDate diagnostic on run 47526013053/job 145692607462 timed out at 180 seconds (exit 124). It is recorded as a bounded diagnostic only, not a PASS, and will not be repeated. The expected-red/live-path contract does not require completing this expensive full calculation.
- The replacement arithmetic control hashes the first byte of the initial StateKey ("0") in isolation without -Co and checks the exact modulo-2^64 result AF63AD4C86019CAF. This validates the wrap semantics without repeating the expensive CalendarDate calculation.

Measurable discovery contract
1. Strict build: compile the live legacy probe with FPC 3.2.2, -Cr -Co -gl. CalendarDate(FoundationDay, FoundationDay) must exit 217 with EIntOverflow at HashKey line 342, and the stack must include CountAll -> BuildYearStructure -> CalendarDate.
2. Bounded FNV64 microprobe: with -Cr -gl and without -Co, hash the initial StateKey byte '0'; output must be FNV64_FIRST_STEP|AF63AD4C86019CAF.
3. Verify YEAR_MIN_DAYS=252, YEAR_MAX_DAYS=5778, the inclusive L <= YEAR_MAX_DAYS predicate, and use of the limit in Year5000, NextYear, and PreviousYear.
4. Verify CountAll begins with StateKey(OpenedUpTo=0, ClosedUpTo=0), whose first byte is '0', and verify the FNV offset basis and prime. Independently establish that the first multiplication exceeds 2^64-1.
5. Re-run Stage31 signed-division and Stage30 negative-gate discovery on the exact Stage32 SHA. Do not change NormativeFamilies or NormativeCalendarOracle in this discovery.

Source locks
- test/NormativeCalendarOracle.pas: 788d9b94da05991b764ade65ed6c4734e955c345.
- test/NormativeOracle.pas: cccddafdf05bc2eb409b060e6f873331b9e24d49.
- test/NormativeFamilies.pas: 88da459ef0e2b6829cda2f3c807ca218b69f8c7f.
- src/PastafariCalendar.pas: f5d6d86a1ed5a6726f5c0bd464b88e35bc127105.
- src/BigInt.pas: 6f7333e514a0dc2d6af0f0cbaaade230f372f189.

Acceptance gates
1. Strict-mode expected-red is exact and attributed to FNV HashKey UInt64 wrap, not a different failure.
2. Bounded FNV64 microprobe returns AF63AD4C86019CAF.
3. Independent Python source/output oracle passes with zero mismatches.
4. Stage31's 139 rows and Stage30's 568 rows pass on the exact same SHA.
5. FPC 3.2.2, manifest hashes, and ZIP CRC validate.
6. No production or legacy source is changed in this discovery.

NEXT: recover and verify the authoritative frozen Stage33 plan row and implementation prompt. The prior assumption that Stage33 is PATCH16_YEAR_LIMIT_5778 was not verified against an authoritative plan and is withdrawn. No Stage33 code has been started. No merge, main change, release, or publication.

First bounded microprobe run
- Run 47526531193/job 145694198656 on SHA c428f709d10dc66b3d144b578614c09899cae323: strict expected-red passed (exit 217, exact HashKey stack); FNV64 microprobe exited 0 and emitted AF63AD4C86019CAF. Artifact 15935491596 outer SHA-256 ae0ccfb9b2365f41aca47763c9ef31e2962a8d4d1156d5290cb7b255ed5243dd, outer CRC 44/44.
- The Python oracle then failed only because it expected CountAll to call CountState(FLengths,0,0). The actual implementation clones FLengths into Remaining and calls CountState(Remaining,0,0). The oracle has been corrected to verify both operations. No production or legacy source change.


Final acceptance — 2026-12-05
- Exact accepted SHA: d9b1d56213912b7d301da025ce5f20c56dde9e04.
- Native run 47527354525, job 145696745303: completed SUCCESS, FPC 3.2.2.
- Stage32 strict-mode expected-red: exit 217, EIntOverflow in NormativeFamilies.HashKey line 342; stack reaches FindSlot, MemoTryGet, CountState, CountAll, BuildYearStructure, CalendarDate.
- FNV64 bounded microprobe: FNV64_FIRST_STEP|AF63AD4C86019CAF; independent Python source/output oracle: mismatches=0.
- Stage31 regression: 139/139 actual equals expected. Stage30 regression: 568/568 actual equals expected; negative-gate control exit 217.
- Artifact 15936240246, 27,703 bytes, outer SHA-256 3645875f966ff704a85afa30616e12ba7929b9b4db9cef7d5b05fdea50cce1c0; outer CRC 50/50. Stage30 bundle CRC 13/13, manifest 12/12; Stage31 bundle CRC 11/11, manifest 10/10; Stage32 bundle CRC 17/17, manifest 16/16. All three bundle hashes are recorded in DEVELOPMENT_STAGE.md.
- The full unchecked CalendarDate diagnostic timed out at 180 seconds in run 47526013053; it is recorded, not treated as PASS, and is not an acceptance gate.
- Stage32 source locks passed. No production or legacy source was changed; no merge/main/release occurred.

Stage33 boundary
The current repository, Library search, and targeted connected Drive search did not reveal an authoritative frozen Stage33 row or prompt. Therefore no Stage33 scope is inferred and no Stage33 code is started. Retrieve the exact authorized Stage33 contract before proceeding.
