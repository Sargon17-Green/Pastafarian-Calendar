# Stage 7 Patch03 acceptance — 2026-11-30
PROJECT_ID: PC-BRANCH-FORTRAN-ENGLISH
Tested commit: 118c46b7d2f80ac9dd2e6e690cdec742d262dc09
Tested tree: dcdf99288f039cf8db6dd2cb8b68be4a62fbfab6
Decision: ACCEPTED_NATIVE_PATCH (Stage07 only).
Contract: test/STAGE07_PATCH03_IMPLEMENTATION.md. Inclusive distance = abs(t-c)+1; Discovery03 raw observation preserved.

## Native
Run 46316453327 job 141514778797 completed success, exact SHA checkout. Artifact 15332013976 SHA256 fa91a2e10df904dc5aac1f8ee331c8d5c6e70cbf581db8b3d79ce749537379f0; downloaded, CRC clean, 13/13 manifest entries independently rehashed; manifest SHA256 0fcdefe239ead33be5c3ad88af5a26327e1b1ef6b05aeb2f312285a504cb5877. GNU Fortran, compile/native exit 0, empty stderr; 20/20 cases, 16 corrected, 4 unchanged, isolation 2, metrics pass. Independent oracle 20/20, selftest 8/8. Native resource 0.00 s, 3160 KiB. Source hashes recorded in artifact; not independently rehashed here.

## Canonical regressions
Run 46316453327: all 9 jobs completed success. Run 46316453330: all 8 non-legacy canonical jobs completed success. Eight explicitly labeled legacy diagnostic jobs failed; two legacy jobs succeeded; first-divergence job skipped. These are not canonical passes or failures of Stage07.
Exact checkout and output logs reviewed for full-date job 141514592524 (36/36, 180/180 fields), cache sequence 141519908575 (48/48, 240/240), full-year 141514328713 (4399/4399 month IDs, 21995/21995 fields, 17596/17596 rank IDs, count match), reverse unrank 141514328587 (4399/4399 month IDs, 5/5 foundation fields), Patch01 141514328668 (35 cases, 7 corrected, 28 preserved, isolation 2, metrics pass), full mode 141514328515 (58 assertions, zero failures).
Regression ZIPs downloaded, SHA256 matched provider metadata and CRC clean:
- 15333325159 full-date: 1426899c00ecc9ce6756bc11c82e46835061f07b7bd219ee27d8e06b6cb2372a
- 15333166903 cache sequence: 9f09cb804c3d85851cea4cee63ded6f64910ee174035896919c7e955cbc2dbd7
- 15331509324 full-year: db3416dfe70651d9b4951a6e3291779c7166be106d4eff33ccd005a696ecea93
- 15331079949 reverse: 94d9df92ff10a290b5f303bb6a91ab525d86cc125b8d3e214398ab968e5d9c2d (9 data hashes match; generated manifest includes its own pre-write hash, not a valid self-hash)
- 15331404142 Patch01: e4a0baa6f139115489397eb8aa8530287bcceaae79677574ea71e09459c4bfec (6/6 manifest)
- 15332122880 Scroll/Stir: a1685f70276f6d2370bcd931f6f91b2cb3cd9452f718d4e7d393d8737cd0ffd3
- 15331269323 month endpoints: 1f206b881fea2afe3c7afb1e992ba00b1b9521ec0f2e48ccf30f9dcdff65bda8
- 15331179700 year neighbors: 3c17b5a9c136edfbf59ce8cad06d1f180ca14f6d6549ebad90989448331cbeb2
- 15332113557 ordinal correction: 76c2d185dee4f1c2955e18c6fe827eb838182fd484e886f4c16f9c08690c2f65 (13/13 manifest)
- 15332098437 cache structure: 8a121e9c3cb4e324f1d5163ff2a2dda1f4f5cee2f568d93330b6d2e764beaf60

This is bounded Stage07 acceptance, not full Stage01 or whole-project acceptance. No manual dispatch, rerun, merge, main change, or release. Legacy diagnostic failure details not re-diagnosed here. Next: recover exact Stage08 contract from the original specification and implement its independent discovery gate without changing historical patches.
