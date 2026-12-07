# Stage08 / DISCOVERY04 — Native acceptance

Date: 2026-12-07

Status: **ACCEPTED_EXPECTED_RED**. This accepts the discovery of the sequential in-place mutation; it does not accept the normative algorithm.

## Exact identity

- Project: `PC-BRANCH-WAT-SPANISH`
- Source commit: `02597bba38227af08275680a56f8e360f619109c`
- Source blob: `80661f1bebb2a13032ce7ae12397c10a805a48f9`
- Source SHA-256: `79104158860e5f06d9625ff261987732ca33a7048d534aa13f96686a302fa972`
- Stage07 baseline: `2471be3a6c1475c8e8293eb93add7efc22c1d91c`
- CI checkpoint at test time: `1178ec9001e48d56a9868936ffff91fa2c7288bd`

## Native evidence

- Workflow run: [47897623451](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/47897623451)
- Native job: `146904355683`
- Artifact: `16093967810`
- Artifact ZIP SHA-256: `65ff8844ef2a27a740c60156a91a44e78612b5036db63eb41feb1ead8384efe3`
- Artifact archive size: 742,887 bytes; downloaded ZIP SHA-256 matches the GitHub digest.
- Internal `SHA256SUMS`: every entry verified.
- Native commands: 55; all exit 0; all stderr files empty.
- Tracked production WAT compiled and validated; the reversible QA suffix was removed byte-for-byte to the tracked DUT.
- The tracked source reverse-diffed byte-for-byte to the Stage07 parent after removing only `mutateStonesWrong` and the replacement `build_stones` body.

## Results

- 46 rows × 5 stones = 230 cells.
- Exact sequential legacy cells: 230/230.
- Normative coincidences: 6/230.
- Expected divergences: 224/230 across 45 rows.
- Row 1 seeds unchanged: 5/5.
- Modulus exact: 1/1.
- Boundary canaries intact: 6/6.
- Per-row normative matches: row 1 = 5, row 2 = 1, rows 3–46 = 0.

The host oracle was recomputed independently with arbitrary-precision integers and matched the frozen fixture exactly. The production path remains `sauce_wide → init_m → build_stones`; no PATCH04 was included in this Stage08 source commit.

## Regression evidence

The same workflow revalidated Stage03, Stage04, Stage05, Stage06 and Stage07 on exact historical snapshots. All passed. These are historical-snapshot gates, not claims that those old pinned tests ran on the Stage08 DUT.

The automatic Stage03, Stage05 and Stage07 workflows also fired on the Stage08 source commit and failed at their old source-blob preflights; they did not reach Native. They are not used as evidence against the Stage08 algorithm.

The canonical Stage02 semantic job also passed on the Stage08 CI checkpoint: 111 Native cases and 83 independent BigInt oracle checks.

## Adjudication

Stage08 is accepted as **EXPECTED_RED**. Stage09/PATCH04 is now READY: preserve the legacy function and call it on the row clone, snapshot all five old values, then overwrite all five outputs using formulas that read only from the snapshot.
