# Checked weaving integration gate — pre-integration audit
PROJECT_ID: PC-BRANCH-CHAPEL-UKRAINIAN
Date: 2026-12-04
Historical pre-integration audit below; current status: PRODUCTION_INTEGRATION_GATE=PASS on exact HEAD 9d12944f78bed5f667cc13c0a6f4de87cadc5901. Stage 8 DISCOVERY04 is now authorized separately.

## Source and evidence
Audited live HEAD ef4b2f2617cf9d4502c887ab3d3874dfc41ac9f2. NormativeOracle.chpl blob 001bdbb47f048ef84e72c377ee7d8f7fabb9ef51 is byte-identical at HEAD and 6c2ce8dab19ae668ac18854610e70fa210eaca4d. UTF-8 source: 50949 bytes; SHA256 099aa935f44a1c7eb1c75d498f308f9916d0b8d9edaa4f7b4f0bbd158e1435f5.
Reconstructed transform from test/weaving_checked_adapter.py blob dcacc02d268fb9114842ae4c883b6f6f2ae60455 using exactly one ANCHOR, one OLD, three transfer and one transpose substitutions after ANCHOR. Result 56088 bytes, SHA256 d847308444044e1e6a10bc2b29c649005a3523dcaa48bf6531025ed39a8d1bec matches V5 receipt. SHA implementation checked against SHA256("abc"). This is a static reproduction, not an independent re-audit of the V5 raw ZIP (unavailable) or new Native run.
Run 47362300354 native job 145142803330: exact checkout, Stage6 PASS_EXPECTED_RED, Stage7 PASS; checked structure exit124 at 240.021s, CPU 100.04%, last phase STRUCTURE_MONTH_WEAVING_BEGIN; checked API exit124 at 240.019s, CPU 100.08%, target-year lookup 0.003082s. Verify job 145142802637 and GMP job 145142803193 success. Artifact 15857401730 metadata SHA256 59c25fc28233725de75cde51e696c9e9f7f2a6cf1c08cbdd7aa3cc58b78832b1 matches prior byte audit. No artifact re-download claimed. Current selected-rank artifact 15856633465 API digest 36d5b765feeb60ef5866c53d12fab3663b48bb2ffcf700c6090908324647e4b3; bridge 15854629668 digest 65873e0b8de31e99a665825f5335979e543a875aa14ab9c0a1e165d536e67c8a. These are metadata only, not yet independently downloaded/validated.

## Call graph and proposed minimal integration
NormativeOracle lines 1318–1323: chooseMonthWeaving calls counter.countAll() then counter.unrank1(chooseRank(...)); both initialize sparseWeavingSetup independently (1283,1297). calendarDate (1383–1389) -> findTargetYear -> buildYearStructure (1333–1348) -> chooseMonthWeaving -> sparseWeavingSetup / sparseWeavingUnrankFromState -> sparseWeavingCandidateBlocks and sparseWeavingTake. The latter two call transfer and transpose over dense allocations even with packed support. Preserve exact bigint arithmetic, stream seal/ordinal, 1-based external rank and rank0=rank1-1, lexicographic block choice, eligibility, partition conservation and terminal invariants. Use the exact reproduced research kernels (singleton and forward-window with original fallback; transpose restricted to nonzero support plus constant lower suffix) and one setup shared by root and unranking in chooseMonthWeaving. Three transfer sites are setup, candidate trial, take; one transpose site is candidate blocks. Keep public counter countAll/unrank1/rank1 contract. No global cache or fast build. Do not copy debug writeln markers or adapterCsv into production; evidence via separate test-only observer/driver that does not influence control flow. Keep source diff isolated from MonsterBootstrap, Stage1–7 logic, canonical names and historical scars. Do not run the old research wrapper unchanged: its BASE diff guard intentionally rejects later legitimate Stage6/7 changes and its reference pin is historical. Reuse its independent oracle and validated semantics, not bypass its guard.

## Acceptance matrix for a distinct future integration commit
1. Static: exact parent and clean checkout; compare source blobs, review the four call-site changes and single initialization; reverse-diff production candidate to the reproduced V5 kernel (explicitly account for marker removal/renaming). Verify no debug output, no policy changes, no stage changes. Record candidate source SHA256/tree and source/build commands.
2. Independent finite: checked Chapel 2.10.0; exhaustive occurrence-poset oracle from branch-local weaving_small_exact_oracle.py, 137 families/991 words/1982 directions; exact 1129-line output including cardinality marker; root/rank/unrank and packed support/candidate-partition invariants. Include existing independent transfer-matrix checks; do not count --fast as acceptance. Nonpositive/empty family and rank0/rank1 out-of-range rejected in isolated negative controls.
3. Full independent selection: verify historical selected-rank artifact 15265091052 ZIP SHA256 7178d5d68bb3dcba8bd823d675aea463b7b9816f24dc199f21301e775cf626e3, or independently download and validate source-fresh 15856633465 plus 15854629668 provenance and GMP rank before substituting as new reference. Require exact root (22470 bits, frozen ROOT_SHA256 from weaving_native_median_evidence_gate.py), selected rank0 digest 8e0af63f025b7bd47520a13164a458484687e2c983137dfaec6546cb6e905c22, rank1=rank0+1, all 45 lengths, all 4244 symbols, FIFO order, terminal residual0/total1. Compare against independent GMP not merely the same kernel or the other API path.
4. Full checked structure and separate public calendarDate process (actual production source), each wall <=240s, RSS <=524288 KiB, each compile <=120s (existing checked runner, stricter than V5 150s). No --fast, no retries to select a passing result, no shared cache across processes. Record monotonic elapsed, sampled process-tree RSS and OS peak RSS, exit code, CPU and cgroup statistics; hard watchdog process group termination, fail closed on missing evidence. Require structure 147/0, five date comparisons and API 7/0, then all six independent decomposition/API fields equal (target day, year, cutlet name/day, month name/day). Require root/rank/word proof from production-path test-only instrumentation, not by adding stdout to public API.
5. Retain original Stage1–5 318/318, Stage6 42/42 expected RED 26/16, Stage7 42/42 corrected, 14 same-day rows and route/metric isolation, and canonical names lock on the new code SHA; retain all other existing gates. Accepted old SHA runs not rerun. No weakening of existing workflow or thresholds. One automatic exact-head CI only after implementation; no duplicate dispatch. Retain logs, manifest, hashes, exit codes and independent artifact audit. Any incomplete gate = NOT_ACCEPTED; no Stage8/main/merge/release.
6. V5 proof was research-only; matching source hash does not prove timing of the integrated version. No new Native, CI or acceptance claimed by this documentation commit.


## 2026-12-04 — source-fresh reference audit and bounded production integration

Implementation starts from branch \`Chapel+Українська-мова\`, HEAD
\`1d92348a0037ff40ae2235de1133058051c50c81\`, parent
\`ef4b2f2617cf9d4502c887ab3d3874dfc41ac9f2\`. Independently downloaded and
rehash-verified references:
- Historical selected-rank artifact 15265091052, ZIP SHA-256
  \`7178d5d68bb3dcba8bd823d675aea463b7b9816f24dc199f21301e775cf626e3\`.
- Source-fresh selected-rank artifact 15856633465, ZIP SHA-256
  \`36d5b765feeb60ef5866c53d12fab3663b48bb2ffcf700c6090908324647e4b3\`,
  source \`ef4b2f2617cf9d4502c887ab3d3874dfc41ac9f2\`, Chapel 2.10.0,
  independent GMP rank PASS, 24 independent dense comparisons; unrank exit 0,
  84.797254s / 424144 KiB; rank exit 0, 85.894953s / 424216 KiB.
- Rank bridge artifact 15854629668, ZIP SHA-256
  \`65873e0b8de31e99a665825f5335979e543a875aa14ab9c0a1e165d536e67c8a\`,
  same source, exit 0, 11.104465s / 30724 KiB,
  proof \`NORMATIVE_SELECTION_EQUALS_INDEPENDENT_ARITHMETIC\`.

The two selected-rank ZIPs contain byte-identical 4244-symbol words and
selected-rank0 SHA-256
\`8e0af63f025b7bd47520a13164a458484687e2c983137dfaec6546cb6e905c22\`.
The selected word SHA-256 is
\`7093c6c666dc19642d650fe7fd8a9bbe43cd12238ac4f563ebe668d370eacdda\`.
The independent Python transfer oracle recomputes the 45-month root at 22470
bits with SHA-256
\`925c8a377ab6e61ed5d71f5ca7b7b5b184923308a0b7a27113bbd0085af0c5da\`.
The word has the exact 45 multiplicities and strictly increasing first/last
occurrences. These are research references, not production or Stage 6 acceptance.

Integration contract: install V5 singleton-forward, bounded forward-window and
packed-support transpose kernels with exact bigint weights and original
constrained-state fallback; route exactly three forward sites and one transpose
site; share one setup between root and unrank; preserve askBowl/seal/chooseRank,
1-based rank and public counter methods. The production helper returns a value
record and emits no debug output. A checked test driver observes root/rank/word.
Checked Chapel 2.10.0 finite/matrix tests exercise production kernels. Full
structure and public calendarDate are separate checked processes, each with
240s wall and 512 MiB process-tree/OS RSS caps; compile budget 120s. CPU, wall,
RSS and cgroup metrics are retained. Static gate requires exact parent, clean
checkout, unchanged counter record, exact changed-path allowlist and no research
markers in production. Exact-head CI is pending at commit creation; no Stage 6,
Stage 8, main, merge or release is authorized by research evidence alone.

## 2026-12-04 — exact-head production integration acceptance

The isolated production integration was implemented from the source-fresh candidate and accepted on exact HEAD 9d12944f78bed5f667cc13c0a6f4de87cadc5901 (parent 1d92348a0037ff40ae2235de1133058051c50c81; tree 26c5a49e4b2d3b4ba7037d404fce9a7f78c916e6).

Run https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/47415289854 completed SUCCESS:
- verify job 145329252501 SUCCESS;
- native-stage01 job 145329252627 SUCCESS;
- gmpy2-research job 145329252655 SUCCESS.

The exact-head static gate passed with the 9-file allowlist and source SHA-256 0b448af85f9d15f023884fe01cce8e68d10a19929ae8fcfab1e6a6d96f06c250. Checked production kernels, full structure, public calendarDate API and six-field differential passed. Structure: 147 checks / 0 failures, five date comparisons, zero full builds and five structure reuses. API: 7/0. Root: 22470 bits; 45 month lengths sum to 4244; terminal residual=0 and total=1. Root/rank0/word SHA-256 values match the independent references.

Resource evidence:
- structure: 61.793438991 s, sampled process-tree peak RSS 235968 KiB;
- calendarDate API: 61.359019517 s, sampled process-tree peak RSS 237544 KiB;
- both within 240 s and 524288 KiB; checked compiles 8.19 s and 7.78 s.

The Stage 6 expected-red and Stage 7 pass gates also completed on this exact HEAD. Production integration PASS is a separate gate; it does not change Stage 6's CLOSED_EXPECTED_RED state or authorize main/merge/release.
