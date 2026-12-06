# Stage26 / DISCOVERY13 — accepted expected RED (2026-12-06)

PROJECT_ID: PC-BRANCH-SQL-TAMIL. Branch: SQL+தமிழ். Exact tested commit 75d77e9e37cd7da05c081ce090c97215e05e3d46; parent e52bd8cff35c986ab9b156df7188a45287089bb4; tree 200f6e23492b8c3f556409da929710405c2b877f. Six added paths, no prior source changed. Isolated reconstruction, not historical execution evidence. Acceptance applies to the Stage26 short-domain contract only.

## Original execution evidence
- Natural push run 47620964637/job 145991700469 completed success, all 12 steps successful. Exact checkout log; PostgreSQL 17.12; reference, candidate, discovery13 exits 0/0/0. Stage01–25 regression gates and production isolation passed in archived logs. Five Stage26 source Git locks match exact commit directory, 221 source SHA256 entries recorded (unbundled source bytes not independently rehashed).
- Original artifact 15975786897, 2766107 bytes, raw SHA256 94501dac794c72ace34179d059ddbaf7dbdafba8cc323634790263d2fdb19630 equals upload log/API digest; CRC 91/91, manifest 90/90 including exact file set.
- Stage01 run 47620964628/job 145991700627 exact checkout, success, PG17.12. Original artifact 15974759324 SHA256 014e59ea71c1460e7f6692bfe27901bb081f4453c43c0646148274850d52275c, 1393 bytes, CRC 3/3, raw/upload/API digest match; 52+7+3+4 assertions pass. Names run 47620964632/job 145991700550 checkout exact, success, no artifact emitted.

## Independent local audit
For M=2^127-1, q=floor(M/N), r=M-qN, L=M-r, the first accepted answer is x when x<=L; otherwise L for step -1 or 1 for step +1. Offset is 0, x-L, or M-x+1 respectively. This closed form is independent of the archived iterative oracle. Reconstructed all 46 distinct triples and compared actual first_used, selected_id, ring_reads against direct modulo and the comparison CSV against normative IDs, accepted x, offset, q/r and RED flags. All match. Six ID mismatches and ten required rejections (not interchangeable); all six exact bucket multiplicity rows match. Direct modulo always reads one answer. Repeated calls, ten invalid/null cases, prior definitions unchanged, two new SQL immutable strict functions verified by archived gates. PATCH13 absent from the exact six-path delta and earlier regression gate. No standalone user Native run, no production readiness claim.

## Next
Stage27/PATCH13 is open; recover exact original PATCH13 contract before implementation (including any state/continuation or wide-domain requirements). For the short ring, verify first accepted x, selected ID, offset/read count, both directions, divisibility, rejection boundaries and unchanged legacy RED. Keep prior source and independent oracle unchanged; test invalid inputs and prior Stage01–26 gates. No reset/main/merge/release; no duplicate dispatch.
