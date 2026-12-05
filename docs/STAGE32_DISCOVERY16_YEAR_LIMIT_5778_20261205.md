STAGE32 / DISCOVERY16 — YEAR_LIMIT_5778
Date: 2026-12-05
Branch: Object-Pascal+Português
Frozen plan: docs/CALENDAR_55_STAGES.csv, row 32
Expected evidence: EXPECTED_RED_AND_LIVE_LEGACY_PATH

Status at implementation handoff
DISCOVERY_IMPLEMENTED_NATIVE_PENDING. This discovery does not change production or legacy source.

Finding to verify
The inclusive 5,778-day maximum is currently defined in test/NormativeCalendarOracle.pas:
- YEAR_MIN_DAYS = 252.
- YEAR_MAX_DAYS = 5778.
- TNormativeCalendar.ValidYearPair accepts a pair only when 252 <= year length <= 5778 and the gate-index distance is at least six.
- Year5000, NextYear, and PreviousYear bound their candidate searches using YEAR_MAX_DAYS.
This is a live legacy/test oracle path, not a production date/year API.

The current production unit src/PastafariCalendar.pas exposes bootstrap/work-count/history operations but no CalendarDate/year-conversion API and contains no YEAR_MAX_DAYS/5778 implementation. Stage32 records this boundary rather than pretending the legacy oracle is production code.

Measurable discovery contract
1. Compile and run TNormativeCalendar.CalendarDate(FoundationDay, FoundationDay) through the live legacy path. It must return year number 5000 and valid cutlet/month/day components.
2. Verify the legacy source declares YEAR_MIN_DAYS=252 and YEAR_MAX_DAYS=5778.
3. Verify ValidYearPair uses the inclusive upper bound L <= YEAR_MAX_DAYS; therefore 5778 is included and 5779 is excluded.
4. Verify Year5000, NextYear, and PreviousYear use the same 5778 bound in their search windows.
5. Run an isolated expected-red compile that attempts to call CalendarDate through production PastafariCalendar. It must fail specifically with Identifier not found "CalendarDate". This is an expected scope boundary, not a compiler/environment failure.
6. An independent Python source/output oracle validates the constants, inclusive predicate, legacy runtime result, and production API absence.
7. Re-run Stage31 signed-division and Stage30 negative-gate discovery on the exact Stage32 SHA; their source locks must remain intact.

Source locks
- test/NormativeCalendarOracle.pas: 788d9b94da05991b764ade65ed6c4734e955c345.
- test/NormativeOracle.pas: cccddafdf05bc2eb409b060e6f873331b9e24d49.
- src/PastafariCalendar.pas: f5d6d86a1ed5a6726f5c0bd464b88e35bc127105.
- src/BigInt.pas: 6f7333e514a0dc2d6af0f0cbaaade230f372f189.

Acceptance gates
1. Live legacy CalendarDate call completes and returns YearNumber=5000 with valid output component bounds.
2. Static source oracle confirms the 252..5778 inclusive predicate and use of the limit in Year5000/NextYear/PreviousYear.
3. Expected-red production API compile fails only because CalendarDate is absent from PastafariCalendar.
4. Stage31's 139 rows and Stage30's 568 rows both pass on the exact same SHA.
5. FPC 3.2.2, complete evidence bundle, manifest hashes, and ZIP CRC validate.
6. No production or legacy source is changed in this discovery.

NEXT after acceptance: Stage33/PATCH16_YEAR_LIMIT_5778 (frozen plan row 33). No merge, main change, release, or publication.