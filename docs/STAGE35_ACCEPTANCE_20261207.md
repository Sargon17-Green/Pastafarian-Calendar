# Stage35 / PATCH17 — bounded acceptance

**Status: ACCEPTED_BOUNDED_PATCH17.** The acceptance covers the bounded Year5000 tie-run repair, the adversarial reversed-enumeration overlay, all three Stage33 selectors and the retained Stage30–32 regressions. It does not claim full CalendarDate support or a historical production defect.

## Exact Native evidence

- Tested SHA `fd620f75250d239a6a15fa17bdfcd506b79efff5`; tree `fe2a69d65367ea2ac0a03f30623cf5e5038b000a`; parent `7393fd41d1ad3632ac4c84080f2be7902c192658`.
- Stage35 run/job `47878293440/146835829840`: completed SUCCESS; baseline, seeded overlay, all-selector integration, Stage30–32 regressions and artifact upload all succeeded.
- Stage35 artifact `16084059318`, 43,655 bytes, SHA256 `1fd971edfcd7483280451058dce4d1be712d0f59ade14747dcfa8d18532ddce8`; independently downloaded digest matches, ZIP CRC PASS, 73 members. Internal manifests: Stage30 12/12, Stage31 10/10, Stage32 16/16, Stage35 integration 5/5, native 7/7, seeded 8/8.
- FPC 3.2.2. Baseline and seeded Native each returned 12/12 cases, 746/746 ordered candidates, 99 tie runs, zero positional differences and `NO_DUT_DIVERGENCE`. The workflow explicitly greps that exact line. Both runtime stderr files are empty.
- Baseline and seeded `actual.tsv` are byte-identical: 25,961 bytes, SHA256 `8987f53cf29c64f0460d95dc858e32a25c94f0f5ee31158758c94f47fc2768f6`. The temporary overlay reverses only the Year5000 candidate enumeration immediately before the production selector; the production source remains unchanged in the overlay test.
- Independent post-download Cartesian recomputation confirms all 746 candidates, all 99 tie runs, zero differences and rank/selected pair 12/12.

## Integration and regressions

- Stage33 run/job `47878293024/146835827704`: SUCCESS; artifact `16085988448`, 33,223 bytes, SHA256 `648a5b18016e9c0b123e5fc8ed8c24847338fb5b02ab45567de6f70383de0053`; CRC PASS, 65 members, manifests Stage30 12/12, Stage31 10/10, Stage32 16/16, Stage33 8/8, integration 5/5.
- All-selector integration: `CHECKS=2498`, empty runtime stderr; Stage33 seam `rows=156 filtered=30 reconstructed_legacy_divergences=18 mismatch=0`.
- Stage30/31/32 exact regression manifests all verified; mismatches 0. Stage32's strict legacy negative is the expected `EIntOverflow_HASHKEY_FNV64_WRAP`, while the FNV64 wrap microprobe exits 0.
- Names Lock run/job `47878293055/146835827766` SUCCESS on the exact tested SHA. Stage01 and Stage02 also completed SUCCESS on that SHA.

## Adjudication

Stage35 is **ACCEPTED_BOUNDED_PATCH17**. The original stable length-only insertion sort remains intact; a second pass sorts only equal-length runs by ascending opening gate. The adversarial QA overlay confirms the patch restores canonical ordering after reversed enumeration. This is a repair-sensitivity result, not a historical RED claim. No main/merge/release.
