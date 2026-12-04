# Stage16 / PATCH08 candidate — 2026-12-04

PROJECT_ID=PC-BRANCH-RUST-AZERBAIJANI
BRANCH=Rust+Azərbaycan-dili
PARENT_SHA=5b4e1bffb2a657d9b0727f9849b69a602e30c17e
OWNER_AUTHORIZATION=2026-12-02_STAGE15_THROUGH_STAGE55
PREDECESSOR=Stage15/PATCH07 FINAL_ACCEPTED 15/15
CURRENT_STAGE=16
CURRENT_KIND=PATCH08
CURRENT_PATCH=PATCH08
LAST_COMPLETED_STAGE=15
EXPECTED_REPOSITORY_STATE=PATCH08_STAGE16_PENDING_NATIVE
NO_MAIN=YES
NO_MERGE=YES
NO_RELEASE=YES
NO_MANUAL_DISPATCH=YES

## Canonical contract

The next canonical item is PATCH08 — zero-based permutation rank, not a new Discovery08. Source: original 06-implementation-prompt.md lines 710–720 (explicit chain), 1741–1748 (Euclidean regularMod), and 1976–2005 (six fixed bowl IDs and lexicographic 720-permutation ordering).

Required arithmetic chain, retained as separate named operations:
1. oneBased = regularMod(drop - 1, 720) + 1
2. legacyRank0 = oneBased - 1
3. order = oldPermutationUnrank0(legacyRank0)

regularMod(x,d) = x - floorDiv(x,d)*d for d>=1; it returns 0..d-1 even for negative BigInt inputs. oldPermutationUnrank0 accepts exactly rank0 0..719 and returns the corresponding lexicographic permutation of [1,2,3,4,5,6]. 720! is not used: the domain is 6!=720.

## Implementation and isolation

- Added a separate Stage16 module and context observation after the accepted Stage15 sentinel-backed grind observation.
- Preserved the explicit -1 / +1 / -1 chain; no algebraic simplification.
- Legacy direct unrank rejects 720, 721 and usize::MAX; wrapper normalizes arbitrary signed BigInt before calling it.
- Handler requires exact DISCOVERY07 and PATCH07 predecessor observations and metrics, rejects duplicate application and leaves context byte-for-byte unchanged on invalid predecessor.
- No Patch09 bowlAlias, pours, contamination, full year builder, or Stage17 behavior is included.
- Existing num-bigint, num-integer and num-traits dependencies are reused; Cargo.toml/Cargo.lock unchanged.

## Acceptance gates

1. rustfmt and exact branch/project/HEAD identity.
2. Native bounded tests: all 720 rank0 values, strict lexicographic monotonicity, uniqueness, fixed endpoints, explicit wrapper boundaries (1,720,721,0), negative values, and 180-bit positive/negative BigInt inputs.
3. Independent Python oracle using itertools.permutations, not the Rust factoradic implementation: 720/720 unrank outputs plus 14/14 wrapper cases, including negative and wide inputs.
4. Predecessor integrity, invalid direct ranks and duplicate/atomicity guards.
5. Automatic Stage04–15 regression and Names Lock workflows must accept Stage16 pending/accepted state; their validator extension is included in this candidate. No manual workflow dispatch.

Candidate is pending Native/CI and is not accepted by this audit. The next stage remains gated on exact run/job/log/SHA/artifact evidence.


## Successor workflow correction

The first Stage16-pending run of the Stage15 predecessor workflow executed both Native tests and its oracle successfully, then exposed an unset closure variable in the newly added Stage16 successor branch. The successor branch now explicitly emits STAGE15_CLOSURE=ACCEPTED (Stage15 is already complete), and the Stage16 workflow is configured to rerun when either Stage14 or Stage15 predecessor validator changes. This is a workflow-only correction; Stage16 algorithm/source/tests are unchanged.


## Stage04 successor-state QA correction

The first Stage16-pending regression run exposed that the independent Stage04 whole-stage evidence validator enumerated successor states only through Stage15. It now accepts the exact Stage16 PATCH08 pending and accepted states and has three added fail-closed unit tests (32 total). The Stage04 workflow expectation was updated from 29 to 32 tests. The Stage16 workflow now reruns when the Stage04 successor validator or workflow changes.
