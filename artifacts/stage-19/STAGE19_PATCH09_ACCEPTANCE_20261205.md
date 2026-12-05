# Stage19 / PATCH09 — acceptance (2026-12-05)

Disposition: **ACCEPTED_GREEN** for the isolated canonical overlay. This accepts the Stage19 alias behavior and its regression gates; it is not production-route integration, a merge, or a release.

## Tested source and execution

- Project: PC-BRANCH-SQL-TAMIL
- Branch: `SQL+தமிழ்`
- Exact tested source SHA: `cecf423a0c00c205402a73c52f3008b8f96935e6`
- Live branch ref readback at adjudication: the branch head was exactly `cecf423a0c00c205402a73c52f3008b8f96935e6`; compare against the branch name returned identical (`ahead=0, behind=0`). The branch is not protected.
- PostgreSQL and psql: 17.12
- CI run 47516731616 / job 145667281987: completed success; all workflow steps completed successfully.
- The run used separate `baseline_ref` and `candidate_prod` databases. The independent reference executed in the former; the candidate executed in the latter.
- Reference exit: 0. Candidate exit: 0.
- Artifact 15931772945, 295154 bytes, SHA-256 `593780e8cced09274e3e6e36d61db1ea7e35f5c2592b55737732115cae2abf80`; the digest matches the upload log and GitHub artifact metadata. ZIP CRC: 54/54. Internal SHA-256 manifest: 53/53. The downloaded archive's 53 manifest entries were independently rehashed and all matched.
- The CI artifact contains 165 source-SHA256 entries and six Stage19 source Git-blob locks. All six locked Stage19 source blobs were read at the tested SHA and their blob SHAs matched:
  - `artifacts/stage-19/canonical-patch09/CONTRACT.md`: `bf3bc2da28f0bb09cbea58cbd1700c47abdf8cd9`
  - `artifacts/stage-19/canonical-patch09/19_canonical_patch09.sql`: `968e8d929da483b092936091352ccbb175f0fa29`
  - `artifacts/stage-19/canonical-patch09/snapshot_patch09.sql`: `33e31ef4ae0ac496848ad346cc94415c43b6cc81`
  - `artifacts/stage-19/canonical-patch09/oracle_patch09.sql`: `7c4152b03a3c78be5ac53a31e6e0276aef325b93`
  - `artifacts/stage-19/canonical-patch09/test_patch09.sql`: `9e6b0e679bea954282c67a664418ac78931bd8a2`
  - `artifacts/stage-19/canonical-patch09/README.md`: `c786d61aa98e9ba43a479ac36c1ecb67a99a89c7`
- Stage19's full diff from the accepted Stage18 commit contains eight files. The final QA-fix commit tested here changed only `artifacts/stage-19/canonical-patch09/test_patch09.sql`.
- No production `sql/` file changed.

## Independent oracle and differential result

The Stage18 independent oracle supplied the frozen 720 synthetic permutation rows and 184 real rows from the same branch. Stage19 compared the candidate's order, alias, physical bowl reads, and pours against that independent expected data. The separate Stage19 edge oracle covered nine boundary values.

| Gate | Result |
|---|---:|
| Synthetic order | 720/720 |
| Synthetic alias map | 720/720 |
| Synthetic position reads | 720/720 |
| Synthetic pours | 720/720 |
| Real order | 184/184 |
| Real alias map | 184/184 |
| Real position reads | 184/184 |
| Real pours | 184/184 |
| All-position alias reads | 5,424/5,424 |
| Edge oracle and candidate | 9/9 |

The Stage18 legacy defect was deliberately preserved: 714/720 synthetic and 184/184 real rows still differ from the corrected normative pours when routed through the legacy fixed-bowl path. Stage19's alias path matches the normative oracle without erasing that historical scar.

The candidate test also passed invalid-input probes, repeated-invocation exactness, prior-function-definition preservation, alias-route scope, and the assertion that PATCH10 objects are absent. Exactly three new production-namespace overlay functions were present; all three were SQL, IMMUTABLE and STRICT. Stage01–18 regression gates passed.

## Separate Native and names-lock evidence

- Canonical Names Lock run 47516731607 / job 145663827619: completed success on the same exact tested SHA. No artifact is emitted by this workflow.
- Supplemental Stage01 Native run 47516731741 / job 145669239296: completed success on the same exact tested SHA, PostgreSQL 17.12. Assertions: ordinary 52/52, saved-sum discriminator 7/7, heavy reference 3/3, production isolation 4/4.
- Native artifact 15931573628, 1,387 bytes, SHA-256 `a5a12832edbd0c2cea6326c3bf7b32c0af2ac6bafdda9eff1c06e0138f3ccab5`; digest matches upload log and artifact metadata; ZIP CRC 3/3.
- There was no separate Stage19 Native workflow. Stage19's actual PostgreSQL runtime/differential execution is the CI run above; the Stage01 Native run is supplemental and is not mislabeled as Stage19 Native.

## Diagnostic history

The first Stage19 CI attempt, run 47516146559 / job 145662014915, used an earlier SHA and exited 3 at the function-inventory assertion because PostgreSQL compared `name[]` with `text[]`. The algorithmic markers preceding that assertion had passed. The type comparison was corrected by casting `proname::text`; the corrected code was committed on the exact tested SHA above. The failed test was not rerun on the same SHA.

## Disposition and next stage

Stage19 / PATCH09 is accepted GREEN for the isolated overlay only. No production integration, main update, merge, publication, or release was performed.

NEXT: Stage20 / DISCOVERY10 — in-place bowl contamination. The canonical discovery must expose the legacy sequential mutation: for positions 1 through 6, read the current mutable `B[id]`, `B[prev]`, and `B[next]`, calculate `s = B[id] + 2*B[prev] + 3*B[next] + pour[position] + drop + stones[i][stoneByPos[position]]`, then immediately write `B[id] = savePatch(s*s + 5*B[prev]*B[next] + i*position)`. Later positions must therefore observe earlier writes. The independent oracle must calculate from a frozen initial bowl snapshot. Measure the expected divergence on 720 synthetic permutations and 184 frozen real drops, while preserving Stage01–19 regressions. The exact RED count is not yet measured and is not claimed here. The `vaultOld` / `pending` snapshot-and-commit correction remains reserved for Stage21 / PATCH10. No Stage20 code is included in this Stage19 acceptance.
