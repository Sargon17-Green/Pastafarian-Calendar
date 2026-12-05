STAGE32 / DISCOVERY16 — YEAR_LIMIT_5778
Date: 2026-12-05
Branch: Object-Pascal+Português
Frozen plan: docs/CALENDAR_55_STAGES.csv, row 32
Expected evidence: EXPECTED_RED_AND_LIVE_LEGACY_PATH

Status
DISCOVERY_IMPLEMENTED; first strict Native run identified the expected-red candidate. A dual-mode verification is pending. No production or legacy source has been modified.

Legacy year-limit finding
test/NormativeCalendarOracle.pas defines YEAR_MIN_DAYS=252 and YEAR_MAX_DAYS=5778. TNormativeCalendar.ValidYearPair uses the inclusive predicate 252 <= L <= 5778 and requires a gate-index distance of at least six. Year5000, NextYear, and PreviousYear use YEAR_MAX_DAYS to bound their candidate searches.

This is a live legacy/test-oracle path, not a production date/year API. src/PastafariCalendar.pas does not expose CalendarDate/year conversion and contains no 5778-day year-limit implementation. Production API absence is a scope finding, not the expected-red result.

Observed strict-mode expected-red candidate
First diagnostic run:
- Run 47525340784, job 145690565911, exact SHA 32d6a6262428d26b074dda0f18086f3591774bed.
- Exit 217, EIntOverflow: Arithmetic overflow.
- With FPC -Co and -gl, the stack identifies NormativeFamilies.pas line 342, TWeavingFamily.HashKey; then FindSlot line 352, MemoTryGet line 393, CountState line 445, CountAll line 474, NormativeCalendarOracle.BuildYearStructure line 577, and CalendarDate line 595.
- The operation is FNV-1a 64-bit hashing: UInt64($CBF29CE484222325), xor each byte, then multiply by UInt64(1099511628211). The UInt64 multiplication intentionally wraps modulo 2^64. Checked-overflow mode traps that wrap and raises EIntOverflow.
This stack is now the expected-red hypothesis to verify, not yet an accepted result.

Dual-mode measurable contract
1. Strict build: compile the live legacy probe with FPC 3.2.2, -Cr -Co -gl. CalendarDate(FoundationDay, FoundationDay) must exit 217 with EIntOverflow at HashKey line 342, and the stack must include the complete CountAll -> BuildYearStructure -> CalendarDate path.
2. Unchecked arithmetic build: compile the same probe with -Cr -gl but without -Co. The FNV UInt64 wraparound is then allowed; CalendarDate must complete and return year number 5000 with valid cutlet/month/day components.
3. Verify YEAR_MIN_DAYS=252, YEAR_MAX_DAYS=5778, the inclusive L <= YEAR_MAX_DAYS predicate, and use of the limit in Year5000, NextYear, and PreviousYear.
4. Verify the HashKey FNV offset and prime; independently establish that the first multiplication exceeds 2^64-1 and therefore wraps in unchecked UInt64 arithmetic.
5. Re-run Stage31 signed-division and Stage30 negative-gate discovery on the exact Stage32 SHA. Do not change NormativeFamilies or NormativeCalendarOracle in this discovery.

Source locks
- test/NormativeCalendarOracle.pas: 788d9b94da05991b764ade65ed6c4734e955c345.
- test/NormativeOracle.pas: cccddafdf05bc2eb409b060e6f873331b9e24d49.
- test/NormativeFamilies.pas: 88da459ef0e2b6829cda2f3c807ca218b69f8c7f.
- src/PastafariCalendar.pas: f5d6d86a1ed5a6726f5c0bd464b88e35bc127105.
- src/BigInt.pas: 6f7333e514a0dc2d6af0f0cbaaade230f372f189.

Acceptance gates
1. Strict-mode expected-red is exact and attributed to the FNV HashKey UInt64 wrap, not a different failure.
2. Unchecked live legacy CalendarDate completes and returns YearNumber=5000 with valid component bounds.
3. Independent Python source/output oracle passes with zero mismatches.
4. Stage31's 139 rows and Stage30's 568 rows pass on the exact same SHA.
5. FPC 3.2.2, manifest hashes, and ZIP CRC validate.
6. No production or legacy source is changed in this discovery.

NEXT after acceptance: Stage33/PATCH16_YEAR_LIMIT_5778 (frozen plan row 33). No merge, main change, release, or publication.