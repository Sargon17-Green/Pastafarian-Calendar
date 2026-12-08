# Stage21 Patch10 — bounded Native acceptance

PROJECT_ID: PC-BRANCH-FORTRAN-ENGLISH  
Date: 2026-12-07  
Status: ACCEPTED_NATIVE_PATCH (bounded snapshot/delayed-commit gate only)

## Tested source identity

- Branch: `refs/heads/Fortran+English`
- Tested commit: `ca6db318d82a99bb9f7a573896f9083dd1925cc0`
- Tree: `1f40b2c4f4a869297cbf9622af1fec2904bc462b`
- Parent: `5ce4bb792add27d338926e938d55c40a233d72fb`
- Stage21 prerequisite: accepted Stage20 tested SHA `99ea8737b3585bc5d0927150bd127fd1eab824b6`

The branch head, tested commit, tree, parent, and ref matched the Native evidence. The Stage21 workflow also checked the accepted Stage17–Stage20 records, ancestry, and unchanged prerequisite source paths before compilation.

## Native execution

- Push run: `47781347701` — `completed/success`, attempt 1
- Stage21 job: `146504930456` — `completed/success`
- Artifact: `16042392543` (`stage21-patch10-native-ca6db318.zip`)
- Downloaded ZIP size: 32,520 bytes
- ZIP SHA-256: `02f227fc8d1c5eb5f3b54ddde37817d7f056e7c7424a1155d42fa7883b847063`
- ZIP CRC: 23/23 members passed
- Evidence manifest: 22/22 entries independently checked; no hash or membership failures
- Embedded source commit/tree/parent/ref: exact match to the tested identity above
- Compiler: GNU Fortran 13.3.0
- Compile, oracle self-test, Native, and oracle exit codes: `0 / 0 / 0 / 0`
- Native stderr: empty
- Self-test output: `STAGE21_DELAYED_COMMIT_STRUCTURE_PASS` and `STAGE21_ORACLE_SELFTEST_PASS`

Measured resources under the workflow's 60-second and 512-MiB virtual-memory bounds per subprocess:

| Process | Elapsed | Maximum RSS | Exit |
|---|---:|---:|---:|
| Compile | 2.35 s | 31,728 KiB | 0 |
| Oracle self-test | 0.03 s | 12,400 KiB | 0 |
| Native | 0.64 s | 2,840 KiB | 0 |
| Oracle differential | 0.03 s | 12,760 KiB | 0 |

Compilation emitted two `-Wunused-dummy-argument` warnings for `self` in the existing bootstrap infrastructure; compilation succeeded. Native, self-test, and oracle stderr files were empty.

## Exact Native/oracle result

The Native output contains exactly 1,454 ordered records:

- `ROW`: 1,440 (720 for each of two bounded fixtures)
- `REPEAT`: 4
- `REJECT`: 9
- completion marker: 1

The independent integer oracle compared every line in order and reported:

```text
ROWS=1440; ORDER_IDS=8640; POURS=8640; SNAPSHOT_BOWLS=8640
PRESERVED_FIRST=1440; CORRECTED_LATER=7200; REPEAT=4; REJECT=9
STAGE21_NATIVE_GATE_PASS
```

The two fixtures cover the bounded low and high input cases (`i=1` and `i=46`). Across the 1,440 rows, all 1,440 first-position results matched the legacy in-place comparator and all 7,200 later-position results differed as predicted by the immutable snapshot model. All four cold repeats and all nine rejection controls matched exactly:

| Rejection | Expected status |
|---|---:|
| `I_LOW` | 1 |
| `I_HIGH` | 1 |
| `ORDER_DUP` | 2 |
| `ORDER_RANGE` | 2 |
| `DROP_ZERO` | 3 |
| `BOWL_ZERO` | 4 |
| `STONE_ZERO` | 5 |
| `POUR_ZERO` | 6 |
| `POUR_TAIL` | 6 |

The Native test also checked that rejected inputs do not mutate the bowls and that the successful call does not mutate the drop, stones, pours, or order inputs.

## Structural delayed-commit gate

The independent oracle statically inspected `src/patch10_snapshot_stir.f90` and passed `STAGE21_DELAYED_COMMIT_STRUCTURE_PASS`. It requires the exact sequence:

1. `vaultOld=b`
2. `pending=b`
3. All six positions read only from `vaultOld` and write only to `pending`
4. The loop ends
5. `b=pending` is the single delayed commit

It also rejects any earlier assignment to `b`. This is an explicit architectural check; equal output values alone were not treated as proof of delayed commit.

The Python oracle uses its own integer model and permutation enumeration; it does not import or call the Fortran DUT. It compares all 1,454 Native records byte-for-byte and in order.

## Prerequisite regressions

The Stage21 push run's Stage16–Stage20 regression jobs all completed successfully. Their artifacts were downloaded and independently checked; each ZIP digest matched the GitHub API digest, ZIP CRC passed, embedded source identity matched the tested commit/tree/parent/ref, and every manifest entry matched:

| Stage | Job | Artifact | ZIP SHA-256 | Manifest |
|---|---:|---:|---|---:|
| 16 | `146503838715` | `16042827344` | `3a0edb86c071857d808fb7ee5d27d68f27dee80ec2df1b424fa95ffb5930282d` | 20/20 |
| 17 | `146504023384` | `16041948589` | `a11995027dd51ae29e9959ba2219bdba7160d6448a34d16850ecbc8c2f153b90` | 22/22 |
| 18 | `146504291006` | `16043665208` | `80649a56be69c160cfc1b2a6dea7b7d45b2b434337064c28d381b4eb763da4f0` | 22/22 |
| 19 | `146504470135` | `16044035036` | `4dc9d1fb18a2baec2ba05f396652180ce627c565fa21df17391f5286ff3e2b09` | 22/22 |
| 20 | `146504772513` | `16043555769` | `31e2042a9fb93015332d64b281f4aa0dcc664227c19bf531390e66b0ecbc8da9` | 22/22 |

## Canonical regression run

- Canonical Names Lock run: `47781347622` — `completed/success`
- Required canonical jobs: 8/8 completed successfully
- Original Stage01 full-mode entrypoint: 58/58 assertions, explicitly `PASS_ENTRYPOINT_GATE_ONLY_NOT_FULL_STAGE1_ACCEPTANCE`
- BigInt extreme-boundary probes: 6/6 passes, 2/2 expected overflow rejections, 0 unresolved
- Invalid-input probes: 13/13 expected rejections
- Reverse endpoint differential: 4,399/4,399 month IDs and 5/5 Foundation fields
- Canonical full-year differential: 4,399/4,399 month IDs, 21,995/21,995 fields, and 17,596/17,596 rank IDs
- Gate-cache structure: 215/215 assertions, 0 failures; explicitly reset-state QA only
- Stage02 Patch01 regression: 35 cases, 7 corrected, 28 preserved, isolation 2, metrics 1; gate passed
- Ordinal correction: both historical Discovery01 and corrected Patch01 gates passed

The three major canonical QA archives were also downloaded and independently verified against their API digests; ZIP CRC passed:

- Full-year artifact `16042998467`, SHA-256 `880476713b9d75e7ce2b6e5952d1c8afc0bf790a9f772d8c8559fcaf006b21f9`
- Gate-cache artifact `16043326752`, SHA-256 `8a99df886f523aeeabdc0873c169a1e6fbf95911092db98ae077b7092bfd811a`
- Reverse-endpoint artifact `16042024709`, SHA-256 `4ffa3616fefa8ef75961be42b08f9ad1d1ddff21c2d718481f8719c99e4519a5`

Separate `LEGACY` diagnostic jobs are not among the eight required canonical gates; their diagnostic failures do not change the required-gate result. None of these component or QA results establishes full Stage01 acceptance.

## Acceptance boundary

Stage21 Patch10 is accepted only as the isolated snapshot/pending delayed-commit patch described above. It does not establish the full visible recurrence, full Stage01 acceptance, or ASIC/release readiness. Stage01 full remains `NOT_ACCEPTED`. Stage22 was not started because no verified Stage22 specification was available in the project material reviewed.

This record describes evidence from tested commit `ca6db318d82a99bb9f7a573896f9083dd1925cc0`. The acceptance record and Development/CI lifecycle delta are a separate user handoff; they have not been committed or pushed to the remote branch by this task.
