# Stage02 B03 — traversal and independent normative mismatch (2026-11-29)

PROJECT_ID PC-BRANCH-WAT-SPANISH; branch WAT+Español. Exact original Native source HEAD b83ca0a9037e27690b50d1c42793a683e24ae300. Source repo Sargon17-Green/pastafari-calendar commit 73a3ff88d34133a002f9bf6151fcdf3452b7b777; fetched sources/מגילת העיתים.md at blob 291353f4e5a83bb3d958b7f98e32040ee00b9f8a. Tables I, II, VII–XIX read directly. Full file checksum not independently recomputed.

## Native traversal receipt

Run 46204871823 completed FAILURE, exact SHA, verify job 141165120771 success, traversal job 141165120947 failure, 8 other jobs skipped. Actual raw log confirms WABT 1.0.34 compilation, Node 22.23.5 syntax check, Python compilation, fresh isolated batches and preserved artifact 15287127651. Downloaded ZIP (14292 bytes), independently SHA256 4cc772729a064fb6659c2f3c535ae90d369c00d106c7c41b87af8965bc62491d matches metadata/upload log, all 11 entries CRC OK. identity PROJECT_ID/SHA/RUN/ATTEMPT=1. Independently rehashed WASM d167ba48b133989fceaa6caf460dca04f51515119fbb5b64294fe2cb7537af43 matches archived manifest and previous scoped B03 artifact. Source manifest contains WAT 0947ed11e8c4245ee367ebb659780bfb2e297c9dd950e018ed875f11382eda1f; traversal MJS ea858737c2e81763e258adac7728c7d7781cde49182b6610394c30267df450b6; Python 1ea49dd3bebee07820f8c5821e4f540e4398268337240d5ec358b5f25bef02b8; workflow 681da20c510ae0721a11e636cdbd5c1b5af36cc802e2c01ec6870401bab15432. Source manifest read, these four bytes not freshly rehashed against Git.

| Requested transitions | completed transitions | exit | elapsed s | peak sampled RSS bytes | record count including anchor |
|---:|---:|---:|---:|---:|---:|
|1|1|0|6.663496453|53096448|2|
|10|10|0|25.447903557|53870592|11|
|100|27|-9 timeout|60.012778035|56496128|28|

All stderr empty. All 41 observed year records (including duplicated prefixes) parsed; verify year decrement, opening/closing index and day continuity, length 252..5778, >=6 gate gaps, matching five year-record fields across all overlapping prefixes. 100 batch no completion footer. Sampled RSS is not hard cap. Traversal scoped diagnostic only, not independent date oracle. No rerun.

## Independent direct-source oracle and discrepancy

Python arbitrary precision, lexicographic permutations enumerated with itertools, mathematical positive ring residue, short selector with equivalent boundary jump (only for small N), immutable bowls per stir, cached gates. No WAT source used for the independent implementation. Work day fixed at foundation. Exact normative tables: initial bowl j = SAVE((a+j*b+d+c+v+p_j^2)^2+j), primes 17,19,23,29,31,37. For foundation a=b=d=1, c=v=2. Local reference script SHA256 58bfb7007dec2c50b4502b25f9f9fa172de56cdcb0ddcb9c79f7a4ad09a8b330. Run `timeout 45s python3 tests/stage02_b03_signed_year_oracle.py --steps 5001` (exit 0, elapsed 30.1036619s, 42511 cached gates); full JSONL output SHA256 c53df518a8778283a6c942d88adfa1aabecba38a985157013c290c9e19e023be.

Normative candidate vs observed Native: 0/28 shared records match; first independent y5000 open index -4 close 4 days -15057703/-15053459, Native -5/6 -15058333/-15053411. Source-derived values are provisional independent oracle outputs pending separate validation and repaired-WAT differential; do not call either complete five-field oracle.

Repro local comparison: use original verified ZIP's oracle.wasm, instantiate Node 22, call fixture_foundation_bowl1_mod1000003. Read cell format [limb_count, base-2^30 limbs] at fixed memory bases (stones 8192, counts 24576, hidden 25088, drops 25600, bowls 28672), stride 64. Independently computed 230/230 stones, 5/5 counts, 7/7 hidden, 46/46 visible match exactly; 0/6 final bowls. Fixture bowl1 mod1000003: independent 686758 vs observed 235849; ask1 seal1 mod1000003: 881888 vs 832208. A local copy of WASM modified only its export section to add qa_initial_bowls function index 53, qa_apply_drops 56, qa_post_stir12 57 (no imported funcs; index derived from locked WAT). Modified copy SHA256 7aef56a450c29340d4f30b24f54194e1579aa6f2e0ffa720dcd386a0669520ab. After existing foundation fixture call, call qa_initial_bowls and read bowls as above: expected [87617,136163,289447,724205,944789,1907167], observed [2,4,6,8,10,12]. This is actual execution of export-only diagnostic, not the original CI run or new WasmKit run. Locked source shows initial_bowls square into TMP1 then r_add_small(dst, TMP1, id); r_add_small first writes id into TMP1, overwriting input before addition. Root cause demonstrated; no repair applied. Other call sites require isolated alias audit rather than blanket assumptions.

## Signed year candidates (absolute Rata Die, opening excluded, closing included)

|Year|Open index|Close index|Open day|Close day|Length|
|---:|---:|---:|---:|---:|---:|
|5000|-4|4|-15057703|-15053459|4244|
|4999|-12|-4|-15061829|-15057703|4126|
|4990|-90|-80|-15100357|-15095442|4915|
|4973|-239|-232|-15175243|-15170882|4361|
|1|-42477|-42467|-36378305|-36373688|4617|
|0|-42487|-42477|-36383648|-36378305|5343|
|-1|-42495|-42487|-36387501|-36383648|3853|

No skip of years; sequential normative recurrence with cached gate positions, max 138 possible gaps from 5778/42. These are boundary-only calculations for a single fixed work day, not five-field output. Full B03/Stage02 NOT ACCEPTED. Previous B03 host isolation and B04 selector results remain scoped historical evidence only; not semantic acceptance.

NEXT: prepare a temporary QA-only alias-safe correction to r_add_small / call-site audit, preserve locked WAT and existing artifacts; first check all six initial bowl values and independent final sauce/selector plus negative direction cases, then independently compare boundary records including 0/-1 and five-field outputs. Use bounded execution, no duplicate CI, no SAVE(M) rerun, no production src/main, main/merge/Stage03 or public ABI. No historical provenance inferred.
