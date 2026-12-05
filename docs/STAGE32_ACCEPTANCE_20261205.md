STAGE32 ACCEPTANCE — DISCOVERY16_YEAR_LIMIT_5778
Date: 2026-12-05
Project: PC-BRANCH-OBJECT-PASCAL-PORTUGUESE
Branch: Object-Pascal+Português
Repository: Sargon17-Green/Pastafarian-Calendar

Accepted verification SHA
d9b1d56213912b7d301da025ce5f20c56dde9e04

Native CI
- Run: 47527354525
- Job: 145696745303
- Status: completed / SUCCESS
- FPC: 3.2.2
- Artifact: 15936240246
- Artifact size: 27,703 bytes
- Outer artifact SHA-256: 3645875f966ff704a85afa30616e12ba7929b9b4db9cef7d5b05fdea50cce1c0
- Outer ZIP CRC: PASS, 50/50 members

Stage32 discovery evidence
- YEAR_MIN_DAYS=252; YEAR_MAX_DAYS=5778.
- ValidYearPair uses the inclusive upper predicate L <= YEAR_MAX_DAYS.
- Year5000, NextYear, and PreviousYear use YEAR_MAX_DAYS for bounded candidate searches.
- Strict FPC -Co Native path produces the expected-red: exit 217, EIntOverflow at TWeavingFamily.HashKey (NormativeFamilies.pas line 342).
- The verified stack continues through FindSlot, MemoTryGet, CountState, CountAll, BuildYearStructure, and TNormativeCalendar.CalendarDate.
- Bounded FNV64 wrap microprobe output: FNV64_FIRST_STEP|AF63AD4C86019CAF.
- Independent Python source/output oracle: PASS, mismatches=0.
- Production PastafariCalendar still has no CalendarDate/year conversion API; this is a scope finding, not the expected-red.

Same-SHA regression evidence
- Stage31 signed division: 139/139 actual equals expected; 136 signed-division rows + 3 zero-divisor gates; mismatches=0.
- Stage30 negative-gate discovery: 568/568 actual equals expected; mismatches=0; negative-gate control exit 217 / ERangeError.
- Both regression source locks passed on the same SHA.

Artifact audit
- Stage30 inner bundle SHA-256: 247e91d6a7f58d79413daa70eeb5a203fe067cd2ea8108d957e9bca82ce9d995; CRC 13/13; manifest 12/12.
- Stage31 inner bundle SHA-256: 1a3ca943455da7ee9501147b9a933662c012cd3800bc37a4f88ad307c96c555c; CRC 11/11; manifest 10/10.
- Stage32 inner bundle SHA-256: f3cc69f73d90ab1e18e4a9380ba3f970622014dc0a86bf645d9471c4005ef773; CRC 17/17; manifest 16/16.
- Stage30 and Stage31 actual/expected files were byte-identical; Stage32 oracle diff was empty.

Diagnostic not used as acceptance
A full unchecked CalendarDate run timed out at 180 seconds in run 47526013053 (exit 124). It is recorded as a bounded diagnostic, not a PASS, and is not part of the acceptance gates. No repeat was dispatched.

Scope and restrictions
- No production or legacy source was changed in Stage32.
- No merge, main change, release, or publication.
- Stage32 is accepted on the exact SHA above.

Stage33 boundary
The current repository, Library search, and targeted connected Drive search did not reveal an authoritative frozen Stage33 row or prompt. The prior assumption that Stage33 is PATCH16_YEAR_LIMIT_5778 was not verified and is withdrawn. No Stage33 scope is inferred and no Stage33 code has been started. Retrieve the exact authorized Stage33 contract before proceeding.