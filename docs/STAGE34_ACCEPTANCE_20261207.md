# Stage34 / DISCOVERY17 — bounded acceptance

**Status: ACCEPTED_BOUNDED_DISCOVERY.** This acceptance covers the bounded Year5000 selector and the specified synthetic monotone gate schedules only. It does not claim historical RED, a production defect, or full CalendarDate support.

## Normative scope

Canonical general prompt `06-implementation-prompt.md`, version 1, lines 822–828 defines PATCH17: retain the stable length-only sort, then identify equal-length runs and sort only each run by earlier opening gate. Lines 985–996 place DISCOVERY17 at Stage34 and PATCH17 at Stage35. The branch-specific frozen prompt was not recovered; the general canonical contract was owner-approved as authoritative.

## Unmodified production discovery

- Tested SHA: `6c90a3c604ab9002b54d7ab4f5b1686124929a81`, tree `d41cda039f52375d40749bbc9cdb8dfd5684f59c`.
- Native run/job: `47774795641/146479393642`, completed SUCCESS.
- Artifact `16040400753`, 6230 bytes, SHA256 `c25036d794bb9eb0f1577e9ad451475add85fd396db22955d67ac02add23dbd4`; CRC8/8, manifest7/7, strict UTF-8.
- Independent Cartesian verification: 12/12 cases, 746/746 exact ordered candidates, 99 tie runs, zero order differences; normative rank and selected pair 12/12.
- No production DUT divergence was observed.

## Isolated seeded reconstruction

The first attempt (run `47781570841`) failed before compilation because the shallow checkout did not contain `HEAD^`; it is explicitly excluded from Native evidence. The QA workflow alone was corrected in commit `8475de472671504297fc18473a449c760073ee31` by setting checkout depth to 2.

- Exact tested SHA: `8475de472671504297fc18473a449c760073ee31`; tree `8749c82c03d9339f3d6b98730bf9de887cf5bd1c`; parent `3344cd3c0251dec0d25730fa29237c1a6ac69009`.
- Names Lock: run/job `47875496658/146825928854`, SUCCESS.
- Seeded Native: run/job `47875496673/146825927646`, completed SUCCESS; FPC 3.2.2; compile path explicitly shows `build/stage34-seeded/overlay/Stage33YearSelection.pas`; 2270 lines compiled, 5 managed-type warnings, empty runtime stderr.
- Artifact `16084412700`, 6861 bytes, SHA256 `77997fcded2cd78b94189bcee83568a322afaf723a3fb4844ef8865a67f3b515`, equal to GitHub's digest; ZIP CRC PASS, 9 members, strict UTF-8, manifest 8/8.
- Artifact actual TSV SHA256 `f0b19c0b925d21100b41cb2cde2cfb2ab45b81611522d5ce10d5b081a9660fee`; seed diff SHA256 `43403c53c8c3d7d67dddae11cbef7ee5606ca772b1370465f2cdd6f5f132f36f`.
- Source receipt: exact HEAD/tree/parent above. Blob locks: production source `87ce94443efb0d033d5ae16102c46958399e4c7c`, temporary overlay `3b2fbe8c9d2ac4f9efc21edcdc3307bc9846e7ee`, probe `0511583a4dd9c64cb2b6c0b32b2f263682e17982`, independent oracle `36f56a41ef2d0bed9737504c1c8632e21d1f9c03`, runner `b3ca4ffbe6b5b8327957f9d06d187c61fb66cc56`.
- Independent post-download recomputation: 12/12 cases, 746/746 ordered seeded rows, 99 tie runs, 712/712 positional differences versus canonical ordering, and selected pair differs in 12/12. Pascal rank was compared to the independent branch-owned NormativeOracle; selected pair matched the actual rank position in every case.

The 712 differences are produced only by the isolated QA reversal. They are not historical RED and do not establish a production defect. The original unmodified Native remains zero-difference.

## Adjudication

Stage34 is **ACCEPTED_BOUNDED_DISCOVERY**. The current stable length-only implementation showed no divergence on the tested monotone schedules; the isolated seed demonstrated that the test detects reversed equal-length ordering. No production source changed for Stage34. Proceed to the separately mandated Stage35/PATCH17; preserve the initial stable length-only pass and sort only equal-length runs by opening gate. No main/merge/release.
