# Stage24 Discovery12: Fixed Numeric-ID Successor Observation

Status: IMPLEMENTED_NATIVE_PENDING; NOT_ACCEPTED.

## Prerequisite and scope

Stage23 Patch11 is accepted on tested commit `68077a48e3db4c541c4dd9156b877907ef09aeee`. Its acceptance record blob is `ab4bbc42e04afb2a1ca4daac89afff86f0b24ad6`. This stage is built on the current documentation successor of that commit and does not alter any Stage21, Stage22, or Stage23 source, test, contract, or acceptance file.

Stage24 is Discovery12 only. It exposes the legacy fixed numeric-ID successor assumption:

`oldNextBowlFixedName(id) = (id == 6 ? 1 : id + 1)`

The route first verifies that a valid immutable DROP_46 latch exists, but deliberately does not search the latch to select the next bowl. It then returns the fixed numeric successor. The resulting divergence is the expected red observation.

This stage does not implement Patch12, circular successor lookup, production correction, or any Stage25 work. The independent oracle may calculate the correct circular successor solely to measure the observed discrepancy.

## Input and lifecycle

For each of all 720 permutations of IDs 1 through 6:

1. Reset the existing Stage23 `Patch11OrderMemory`.
2. Submit 45 valid DROP writes using the identity order.
3. Submit the tested permutation as DROP_46; Stage23 captures it in the immutable latch.
4. Submit 12 POST_STIR writes using the reverse of that permutation. The current order must therefore differ from the DROP_46 latch.
5. Query each ID 1 through 6 through the new Discovery12 route.

The route must reject a query before DROP_46, reject IDs 0 and 7, preserve both the latch and current order during queries, and return status 0 for all 4,320 valid queries.

## Independent oracle and exact expected result

The Native probe enumerates permutations by factorial unranking. The separate Fortran oracle enumerates them independently with lexicographic next-permutation. The oracle imports no production module and computes the correct circular successor by locating the queried ID in the DROP_46 order and selecting the next position with wraparound.

- Permutations: 720.
- Valid queries: 720 × 6 = 4,320.
- Fixed-ring matches: 864.
- Expected semantic divergences: 3,456.
- Controls: 7.

The match count is derived over directed edges in the fixed numeric ring. For each of its six directed edges, there are 120 linear permutations in which the pair is adjacent without wrapping and 24 in which the pair occupies the last/first positions. Thus each edge matches in 144 permutations, for 6 × 144 = 864 matching queries. The remaining 4,320 − 864 = 3,456 queries are expected red.

Expected oracle output:

`STAGE24_DISCOVERY12_ORACLE_PASS|720|4320|3456|864`

Expected self-test output:

`STAGE24_DISCOVERY12_ORACLE_SELFTEST=9/9`

The expected red is semantic evidence, not a process failure: Native and oracle processes must both exit 0 after confirming the exact counts and all output rows.

## Gates

- Compile the Native probe and independent oracle with GNU Fortran, Fortran 2008, `-Wall -Wextra -fcheck=all`.
- Native execution: 60-second timeout, 512 MiB virtual-memory ceiling, exit 0, 5,048 output lines.
- Oracle self-test: 30-second timeout, exit 0, exact 9/9 marker.
- Full oracle comparison: 60-second timeout, exit 0, exact 720/4,320/3,456/864 marker.
- No compiler warnings or Native/oracle stderr.
- Preserve compiler version, compile stdout/stderr/exit codes, Native stdout/stderr/exit code/resource log, oracle outputs/resource logs, source hashes, and a verified SHA-256 manifest in the workflow artifact.
- The workflow must verify the exact Stage23 acceptance blob and unchanged Stage21/22/23 source, and it must run only through the automatic push orchestrator. No manual dispatch.

## Local preflight

GNU Fortran 14.2.0 compiled both programs with no warnings. The bounded Native run exited 0, produced 5,048 lines, and used 1,024 KiB maximum RSS. The independent oracle self-test passed 9/9 and the full comparison returned `STAGE24_DISCOVERY12_ORACLE_PASS|720|4320|3456|864`. This is local preflight only; it is not GitHub CI or Native acceptance.

## Acceptance boundary

Stage24 remains NOT_ACCEPTED until the automatic push run on its exact commit completes and the Native artifact, independent oracle, manifest, resource limits, and predecessor lifecycle preflights are adjudicated. Stage01 remains NOT_ACCEPTED. No merge, main update, or release is authorized by this stage.
