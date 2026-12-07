# Stage37 / PATCH18 — bounded acceptance

**Status: ACCEPTED_BOUNDED_PATCH18.**

## Native evidence

- Tested commit `5545c565078d8a107ea5d90b246e27d11eef26aa`, tree `bb8e476ada400a682e6d675b1d582e39037ad6e4`, parent `eac7739569a2e49c1c54eb1dc001bffa79874e27`.
- Production source blob: `src/Stage33YearSelection.pas` SHA `cdd29e0187c13d89969fd50b60af4e994575f971`. Probe SHA `2359a7d9dd2c0d2d638a9745bab65e47fffac19b`; independent Python oracle SHA `ab0c8ede4b3e122a1ade2081be95e5cbcdcaef02`.
- Native run/job `47883901642/146855664760`: SUCCESS, FPC 3.2.2. Artifact `16089311675`, 2,583 bytes, SHA256 `21d9770ae691b1385d59cd01bfaefe72f4c7f6458c705d503bdbfe138dff49a0`; download digest matches, ZIP CRC PASS, 7/7 manifest entries verified.
- 15/15 cases passed. 121 forward and 125 backward one-year transitions; maximum 28 steps. All 12 non-anchor vectors match the independent oracle and explicit path. The three `C-1,C,C+1` anchor vectors all return Year5000 with zero steps. The 365-day telemetry mismatched in 12/15 cases. Static audit confirms no 365 reference in production `LocateYear`.

## Same-production-source regression evidence

The production source blob remained identical across these runs:

- Stage36 run/job `47883901612/146855663825`, artifact `16089520716`, SHA256 `8eea32b5c90a71a23ffea5e7f1606158df3c3bbc125bf1f7a7c7aa2c91f96a2d`: 12/12 discovery vectors passed; artifact CRC and 7/7 manifest verified.
- Stage35 run/job `47884810953/146858893431`, artifact `16089118029`, SHA256 `37b3065c976e67a9045b65f746436b9dcab7690bb4d36ac2731698e83fc04c9d`: baseline and seeded permutation both passed 12/12; 746 candidates, 99 equal-length groups, no DUT divergence; Stage33 integration and Stage30–32 regressions passed. Artifact CRC and manifests verified.
- Stage32 run/job `47884810949/146858893800`, artifact `16090305003`, SHA256 `15587a99a03336242bb7f131a14c8bf6130828ddd7d3d0288e81fcca0807ea05`: strict expected RED was reproduced; FNV64 wrap microprobe passed; Stage30/31/32 regression suite passed. Artifact CRC and manifests verified.
- Stage33 workflow run/job `47885516143/146861428736` on current HEAD `123f418ad97a033bf8bdb9b0b50a565f1caaaef0`, artifact `16088694909`, SHA256 `f144c278bf391dbf9d5fd77c2dcbfb004e6306513efdf9975bbec8cbb7357d23`: SUCCESS; artifact CRC and manifests verified. Its status file explicitly says the seam result is partial, not full Stage33 acceptance; Stage33 is not claimed accepted.
- Stage01, Stage02, Stage03, Stage27 and Names Lock all completed SUCCESS on current HEAD `123f418ad97a033bf8bdb9b0b50a565f1caaaef0`. Their artifacts' SHA256, CRC and available manifests were independently checked.

The later commits after the Stage37 Native run changed only Stage32 regression line references, CI dependency paths and documentation; they did not change the production source blob, Stage37 probe or Stage37 oracle. Current branch HEAD at adjudication is `123f418ad97a033bf8bdb9b0b50a565f1caaaef0`, tree `6e0ab48a29990aa0541979c80da262f92080edb7`.

## Adjudication

Stage37 is **ACCEPTED_BOUNDED_PATCH18**. No main/merge/release.
