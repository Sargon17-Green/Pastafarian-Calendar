# PC-BRANCH-WAT-SPANISH — B06 evidence, 2026-12-04
Current baseline d24f9fe87d1b0e8661310fc1201a1aba188aadcb. No production change, merge, publication, or Stage03.
## Small-weave completed CI
Run 47264063359, verify job 144810282735 and B06 job 144810283325 success. Artifact 15807323664, 46988 bytes, SHA256 1b561c85de9974b62ec09971b356dadebe527b55c9e296af2f13ce3472ae2bfb; CRC 9/9 and receipt SHA256 6/6 verified locally; identity/run/SHA match. Independent itertools permutation enumeration: families 14,37,19,71,50; all 191 words and 1686 host-derived offsets match. 15 invalid rank wrapper rejections reported in CI log, not independently re-executed. Exit 0, 0.162 s, sampled RSS peak 45277184 B. Scope: small weave only.
## New public five-field differential (local)
Exact historical Option B QA WASM, not new compilation of current HEAD. Artifact 15538077087 run 46741817438 SHA 0dfd4ecad9f489f102ca3861aa91b1b433526ba3; ZIP SHA256 89c9cf5f6d8a72241e5834dde51d42f37f99214ea18c1c131bca6bde4e32f245, CRC18/18, WASM SHA256 09df98e5da566bd1b9b42c73a9b11c425c681ec02f4d44f996d7abccc4b84be5. Same-branch independent Python oracle, fixed calculation day -15055671; endpoint month order independently derived, weave cardinality and selected rank calculated; no full long-word unrank. New WASM instance per case.
- opening -15057703: [4999,15,433,32,121] MATCH.
- opening+1 -15057702: [5000,15,1,18,1] MATCH.
- closing -15053459: [5000,13,218,26,105] MATCH.
- closing+1 -15053458: [5001,9,1,41,1] expected, actual OOB trap. Genuine FAIL, not expected-red.
Exit 1, 26.58 s, max RSS 379328 KiB, Node v22.16.0, watchdog 120 s and Node heap 256 MiB, no enforced RSS cap. Separate diagnostic: find target year succeeds; build-year-structure traps s_ct_finish_closure (function 204:0x550e) via s_wf_unrank3, 30328 events, 235143168 bytes WASM memory, 8.73 s, exit 1. Trace cap not reached. 
## Static candidate cause, not proven
s_WF_OUT=213000; s_WF_COUNTS=233000; 5000 i32 cells before counts. Year 5001 has 5567 days, 46 months; writing 5567 i32 entries would end at 235268, overlap counts/firstpos/lastpos. Closure scratch A/B/Q at 1000000/1020000/1040000 also separated by 20000 bytes. Normative year max 5778 implies 23112 bytes for an entire i32 word. Actual suffix lengths/access addresses must be measured before causality can be asserted. NEXT: instrument actual closure indexes and address ranges, prove alias/overflow or alternative cause, apply isolated QA relocation/guards with bound 5778, compare full large weave independently and all five accessors including failed case. No blind rerun. Preserve next seal11 / previous seal12 no inverse. Stage02 NOT ACCEPTED.
## Evidence bundle
https://drive.google.com/file/d/1WHbwl1Mh7_yWUu7k2Bxxz-hsl6hDMJuh/view
ZIP SHA256 63a3e1a1fe99e6e12ab09a7d941e4fd5e2c3e86a621c9b24ca383a62a93082b7. Contains exact WASM, oracle, runner, diagnostic, expected JSON, raw logs, exit codes, manifest. This is evidence only, not a pending user run.
