# Stage25 / PATCH12 — acceptance GREEN

Date: 2026-12-06 (Israel). Tested branch SQL+தமிழ், SHA 711316d8aefdcbe1b8a138d2a9ce00d603517021.
Run 47569840517 / job 145830227531 completed success; exact checkout and PostgreSQL/psql 17.12; reference and candidate exit 0/0. All 11 job steps succeeded. Stage01–24 regression gates passed in this execution. Stage24 legacy fixed-cycle assumption is diagnostic, not historical evidence.

Original artifact 15953464125: 2755389 bytes, SHA256 9b9a334547e5a76d66a5bae81e22957b6299f48f5ec94b1d55b88d090b9118cc matched upload log and API metadata; local CRC 82/82 and internal manifest 81/81. 216 source hash entries and 7 Stage25 source locks recorded; unbundled source bytes not locally rehashed.

Independent local Python audit, without executing the bundled audit: read four PATCH11 actual latch arrays; verified each permutation of 1–6, 24 distinct case/query pairs, circular successor computed directly by indexing each latch; 24/24 exact selected IDs and latch echoes, 5/24 legacy matches and 19/24 mismatches. The candidate SQL is one IMMUTABLE STRICT function. Archived SQL result gates return 1 for invalid input, repeatability, prior definitions unchanged, single function and PATCH13 absence. No changes under production sql/ in the five commits since Stage22. Stage22–24 prior reports are retained; their original separate archives were not redownloaded in this turn; their regressions are evidenced by the Stage25 archive.

Supplemental Stage01 exact SHA run 47569840544 / job 145829885170, completed success. Original ZIP 15953950687 1389 bytes SHA256 d72d8fcbbae8aca32deb488cb72d3cd2b309db88d615bbe14a3a9c930aa73f4d matched log and metadata; CRC 3/3; archived assertions 52/52, 7/7, 3/3, 4/4. Names Lock 47569840618 / job 145829885214 completed success, exact checkout log, no artifact emitted.

Acceptance: Stage25 ACCEPTED_GREEN for isolated PATCH12 only. No separate local Native run of Stage25, no production readiness assertion. Stage26/DISCOVERY13 is next; derive its contract from the canonical specification before implementation. No merge/main/reset/release.
