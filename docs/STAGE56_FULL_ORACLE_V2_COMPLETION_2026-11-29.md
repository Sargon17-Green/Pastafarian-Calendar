# Stage56 independent full-word oracle v2 completion
PROJECT_ID: PC-BRANCH-PHP-MALAY. Production HEAD fcaf1674d2c4125b6794fd37312f68d11aa2a8dd; QA parent 6ccac3ed6361c855975c0f0ca19f7ca9c002c5fc. Local source SHA256 8ec09d7aa4cc6c01f0dff0890e8eb90a8fdbed6473f986f25bb188d7959c06c6 and git blob ab57ddf0a9e330118832a38ba060a3fc46b42291 both exactly matched pinned source. Each process limited to 512 MiB address space, 180s CPU, 185s wall; source checks disk budget 2 GiB. No GMP extension in local PHP.
- 4999: exit 0, empty stderr, 26 small self-check words, 5 complete rank/unrank round trips, 4126 symbols, 6196 count digits, 13.602766638 s, 116136 KiB RSS, 62927344 bytes disk. JSON SHA256 d2189df67c690d8d5648168a323e65cf4ba4eb70bd23bb705f683c7b55e892a0. Count digest agrees with v1.
- 5000: previous v2 evidence exit 0, no rerun; 4244 symbols, 6765 count digits, 21.9124 s, 117240 KiB RSS; JSON SHA256 f69d3b6123983a39cbed073b4969c9871a137cde370bbeeadf9d463ab44e1754 (prior evidence, not reverified here).
- 5001: exit 0, empty stderr, 26 small self-check words, 5 complete rank/unrank round trips, 5567 symbols, 9077 count digits, 44.408985077 s, 125764 KiB RSS, 167408313 bytes disk. JSON SHA256 3fad2399a48646eb7b13ba3f3b0ffa29e31fb4b6bc20b0bd05ef807cf0cef2f7.
- Evidence ZIP PHP_Stage56_Oracle_v2_4999_5001_evidence.zip SHA256 0786933db70da1e8df3b6242ea8f650f394277ed040795d931ff9d03389bf274, ZIP CRC verified; source, source-lock, runner, raw JSON, stderr and exit files for both runs.
## Exact digest witness table
Year | rank ordinal | rank decimal JSON SHA256 | full word JSON SHA256
--- | --- | --- | ---
4999 | 1 | 391552c099c101b131feaf24c5795a6a15bc8ec82015424e0d2b4274a369a0bf | 5e2e077d0d70a360d8618d212f073aab01d9fee39f5d81fc915c258ebe8bf2f8
4999 | 2 | cc11310c456c3690d5a74c23aa31cc25b4e74cdae146c71e54ad9dbc1d109fde | 277402307d36946b2e39b10b71db0aadd85d691d2400127e56bdd7c57b19e2c6
4999 | ceil(N/2) | b1f062ff0202c2cfe9e4330dfea9a00bdfd8394995e64fbc29f6fe0083253486 | 04fd361a28644490a59f7f5b1fe368ff1bf8fcb413a58e4c4e45c838f9a23842
4999 | N-1 | b43fb0e96d920c303bbb7f6b652963ccda9b1d2fcf088cfd3a5d375d52c1df7a | 034b3876c44765081fb0150bd59dfda512fd6623fdc989bd23d77dc054ef934b
4999 | N | 21b3283a6083ed085deb3d0da4b85b992794159f306c33ab314f2be46fc25b34 | 6441acde7e0d6a4ff7512b3bb1afdd46e1b3a2e0046b5a226d864fe184bc7c3a
5001 | 1 | 391552c099c101b131feaf24c5795a6a15bc8ec82015424e0d2b4274a369a0bf | 52b12f50108dff3181037eef9ba3e0c39f9d02d375b0c8f44165142e0c5acbdb
5001 | 2 | cc11310c456c3690d5a74c23aa31cc25b4e74cdae146c71e54ad9dbc1d109fde | 5e6a9a886db187a2ed072a46b594aadb441b81f32168b675870e7e5b08d8e768
5001 | ceil(N/2) | 29d19cf0ac8a533e4e0e3518449a9bedebd950e5cb3a5ff9c4c876368fb77287 | 96f28fa2b8f43047f7865c01af963091fece838a43b9c2c43ff9ecd814ce3679
5001 | N-1 | dc6e456f422342b0571362b91ddada8841988adc52c30d6a46b0d5f633bdd593 | 24cfacfccf56a6a10cc5171f593750581148356a5c07992858c3c9180818e772
5001 | N | 2c3dc8d8096e6e826772e9560af837fcb301d66117fe3395fc4081b0c62236be | fa53e5f88fafb78c0fcdaa7850e5ee68cd286099380f72c8a0e99bf93bce8897

NEXT: recover exact 5000 JSON from prior evidence (verify SHA256, no rerun), qualify full source-shape GMP candidate (worker blob 09fbb522f1d1c7c0333e1484d26090380ee1d8c1), five full ranks per shape with rankPrefix/unrankPrefix at full depth, residual and completion 1, count and digest parity, legal multiplicities/first-last ordering and negative rank/word bounds. Separate process per vector with exact limits. Candidate and provider remain NOT RUN; Stage56 NOT ACCEPTED. No raw parity, no production change, no CI dispatch, no merge.
