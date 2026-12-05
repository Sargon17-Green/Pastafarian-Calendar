STAGE32 ACCEPTANCE — DISCOVERY16_YEAR_LIMIT_5778
Date: 2026-12-05
Project: PC-BRANCH-OBJECT-PASCAL-PORTUGUESE
Branch: Object-Pascal+Português
Repository: Sargon17-Green/Pastafarian-Calendar

Accepted verification SHA
af5f3d387fa5eb83d1d0160555f44330a2cef646

Native CI
- Run: 47526692089
- Job: 145694703432
- Status: completed / SUCCESS
- FPC: 3.2.2
- Artifact: 15934649497
- Artifact size: 27,715 bytes
- Outer artifact SHA-256: e2e7d1f182543dbe24a7fe5f47434db964d4c1bee0d3b4a938ffc83ff1910dd2
- Outer ZIP CRC: PASS, 50/50 members

Stage32 discovery evidence
- YEAR_MIN_DAYS=252; YEAR_MAX_DAYS=5778.
- ValidYearPair uses the inclusive upper predicate L <= YEAR_MAX_DAYS.
- Year5000, NextYear, and PreviousYear use YEAR_MAX_DAYS for bounded candidate searches.
- Strict FPC -Co Native path produces the planned expected-red: exit 217, EIntOverflow at TWeavingFamily.HashKey (NormativeFamilies.pas line 342).
- The verified stack continues through FindSlot, MemoTryGet, CountState, CountAll, BuildYearStructure, and TNormativeCalendar.CalendarDate.
- Bounded FNV64 wrap microprobe output: FNV64_FIRST_STEP|AF63AD4C86019CAF.
- Independent Python source/output oracle: PASS, mismatches=0.
- Production PastafariCalendar still has no CalendarDate/year conversion API; this is a scope finding, not the expected-red.

Same-SHA regression evidence
- Stage31 signed division: 139/139 actual equals expected; 136 signed-division rows + 3 zero-divisor gates; mismatches=0.
- Stage30 negative-gate discovery: 568/568 actual equals expected; mismatches=0; negative-gate control exit 217 / ERangeError.
- Both regression source locks passed.

Artifact audit
- Stage30 inner bundle SHA-256: 315bd7bd2e4da36b0f6516b2eb55df4f912d700e6b749f2bcf1c2639319beef8; CRC 13/13; manifest 12/12.
- Stage31 inner bundle SHA-256: 2311986e93d0ce919213d72fed96447cfc3a6a27c10b94cb041a96fb4d068b84; CRC 11/11; manifest 10/10.
- Stage32 inner bundle SHA-256: 5ebbf8b16426ece2fc212fa9d80989b9179290d2c3b60e4107bb7a355e5653b4; CRC 17/17; manifest 16/16.
- Stage30 and Stage31 actual/expected files were byte-identical; Stage32 oracle diff was empty.

Diagnostic not used as acceptance
A full unchecked CalendarDate run timed out at 180 seconds in run 47526013053 (exit 124). It is recorded as a bounded diagnostic, not a PASS, and is not part of the acceptance gates. No repeat was dispatched.

Scope and restrictions
- No production or legacy source was changed in Stage32.
- No merge, main change, release, or publication.
- Stage32 is accepted only on the exact SHA above.

NEXT
Recover and verify the authoritative frozen Stage33 plan row and implementation prompt. The earlier assumption that Stage33 is PATCH16_YEAR_LIMIT_5778 was not verified against an authoritative plan and is withdrawn. Do not infer a Stage33 scope or start Stage33 code until the exact contract is found.