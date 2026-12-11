# Stage25 Patch12: Circular DROP_46 successor

Status: local bounded preflight PASS; GitHub Native NOT_ACCEPTED.
Base: 64e502cfe501caaf1de36539d25737b565be80d4, accepted Stage24 successor.
Specification basis: recovered original 06-implementation-prompt.md lines 752–756, 1268–1269, 3972 and 3991–4002, as recorded in the continuation journal. Raw source bytes were not materialized.

The new read-only query copies the Stage23 immutable DROP_46 latch, validates its permutation and the query ID, and returns the next position modulo six. Missing latch or ID outside 1..6 returns status 4, next ID 0. Invalid latch or missing member returns status 5, next ID 0; malformed latched orders cannot be produced through the public write API. Valid queries return status 0. Preserve Discovery12 and oldNextBowlFixedName unchanged. No production recurrence, other patch or full Stage01 acceptance is claimed.

The Native probe independently unpacks all 720 factorial ranks. For each, it rejects two pre-latch queries, writes 46 drops, queries six IDs at DROP_46, writes 12 reversed post-stir orders, rejects IDs 0 and 7, and checks every corrected query against the original pre-stir result and the unchanged legacy query. State, counters and source/index are checked at DROP_46, after every post-stir and after every query. The independent Python oracle uses itertools.permutations and a directed-edge dictionary, imports no implementation, and compares the entire 5042-line stream, including all 4320 post-stir queries and both legacy/corrected values. Required result: 3456 changed, 864 preserved, 1440 pre-latch rejects, 1440 invalid-ID rejects, 4320 pre-stir matches, 13680 state checks. Oracle self-test 5/5 includes four corrupt-stream rejections.

Gate: GNU Fortran -std=f2008 -Wall -Wextra -fcheck=all; compile exit 0 and no warnings; Native exit 0, empty stderr, 60-second timeout, 512 MiB virtual memory; oracle self-test and comparison exit 0 and empty stderr. Preserve exact commit/tree/parent/ref, source hashes, logs, exits, resource measurements and manifest. Only automatic push CI; full Stage01 NOT_ACCEPTED.

Local result: exact predecessor blobs 4b44768c4232b09e01e157f501ee937e89b6bf90, f443a81b8bd25ab6d3521f59468a2d5dfbbb9af1 and dec04c16ace6e29290b8460b5175bed8ca893f2d. GNU Fortran 14.2.0 final compile and Native/oracle exits 0, stderr empty, 5042 lines, 720/4320/3456/864; 1024 KiB maximum RSS. Initial compile warning (bounded index) and runtime temporary-array warnings resolved; diagnostic logs preserved locally. CI and exact-SHA acceptance remain pending.
