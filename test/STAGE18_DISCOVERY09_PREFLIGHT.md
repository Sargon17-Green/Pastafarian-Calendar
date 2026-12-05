# Stage18 / Discovery09 — fixed-bowl pour preflight
PROJECT_ID: PC-BRANCH-FORTRAN-ENGLISH
2026-12-05. Status: SPEC_RECOVERED_CONTRACT_DERIVED; implementation/Native/CI NOT_RUN. No acceptance.

## Source and prerequisite
Original 06-implementation-prompt.md (2026-08-26; file_000000003bf881f5bee252b1c10017c9), lines 973–974 (Stage18 Discovery09 / Stage19 Patch09), 1015–1025 (DISCOVERY rule), 722–726 (Patch09 fixed bowls / alias), 3440–3456 (M and savePatch), 3696–3731 (order and pours). Stage17 tested db4059e8e95f6710feee4230dde3cece651144b1; acceptance blob df0e6d58e71dfb13998e8710e549bf8d87737c01. Preflight parent 60efcbd52de4e0ead7221e0bea91785823295d25. No source changes since tested SHA; workflow and status documentation changed.

## Completed Stage17 independent regression follow-up
Run 47530725851: full-date job 145707377470 completed/success; exact checkout db4059e8e95f6710feee4230dde3cece651144b1. Actual log: wide 9/9 cases 45/45 fields; boundary 9/9 45/45; legacy/actual-weave 18/18 90/90; total 36/36 and 180/180. Artifact 15938138215, 9381 bytes, SHA256 922ee6065cdb3fb9eacb7fe8d55ec5346fdd64bb9eed5811200e271a2587ce39.
Dependent cache job 145714323870 completed/success; exact checkout and downloaded full-date digest matched log. Actual log 2/2 modes, 48/48 calls, 240/240 fields. Artifact 15938607313, 3312 bytes, SHA256 7078f2e8af55d4022d70e5139cecfa3af9042b60d08fb556ce28bb0ac76af618. Both artifact API digests match upload logs; archives not independently downloaded in this turn. All jobs terminal; Stage13 intentionally skipped. Full Stage01 remains NOT_ACCEPTED.

## Discovery contract
Original text explicitly says legacy first/second/third bowl was fixed ID 1/2/3. Derive the isolated legacy caller from the original normative patchedPours expression by replacing bowlByLegacyPosition(oldB,k) with direct oldB(k), not by importing another branch or implementing the future alias. This is a derived reconstruction, not a claim of recovered historical implementation.

M=2^127-1. SAVE(x)=1+modulo(x-1,M). For positions k=1,2,3, let c=(3,5,7), s=(w,b,salt). Legacy L[k]=SAVE(drop^2+s[k]*B[k]+c[k]*i). Normative independent oracle N[k]=SAVE(drop^2+s[k]*B[order[k]]+c[k]*i). Positions 4..6 are literal zero, not SAVE(0). Inputs i in 1..46; drop and six bowls in 1..M; positive stones; order is the accepted Stage17 permutation of 1..6. Use BigInt; no native signed-integer overflow or floating point. Read input bowls without mutation; do not perform stirring, alias installation, snapshot/pending writes, or full recurrence. Preserve all previously accepted components. The Fortran test driver must obtain order using accepted Patch08 (v=1..720), pass it through the legacy interface, and emit both permutation and six raw legacy values. Do not implement corrected production pours in Stage18.

## Independent expected-divergence fixture and bounds
Two synthetic vectors (not historical data):
A: i=1, drop=13, B=[11,23,37,53,71,97], s=[2,3,5].
B: i=46, drop=M-1, B=[M-2,M-3,M-5,M-7,M-11,M-13], s=[17,19,23].
For each vector independently enumerate all 720 lexicographic permutations using Python itertools.permutations; compute both formulae with arbitrary precision integers, and compare every row/position to actual Fortran output. No import/parse of Fortran source; no cross-branch fixture. Independently repeat identity, reverse, and order [1,2,3,6,5,4] to check deterministic output and input preservation. Reject invalid i, invalid permutation, and noncanonical drop/B before arithmetic, with explicit diagnostics or a documented error status. Assert zeros at positions 4..6 and range 1..M for active positions. Include SAVE wrap controls x=0,M,M+1 and a large multiplication case.

Independent JS BigInt enumeration executed 2026-12-05 (not Fortran Native): each vector 720 rows; 360 matching active positions, 1800 divergent active positions; 6 rows have zero divergences, 54 one, 234 two, 426 three; 714/720 rows have any divergence. No accidental modular collisions, equivalence L[k]=N[k] iff order[k]=k. Both vectors total 1440 rows, 720 active matches, 3600 active divergences, 4320 trailing zero values; 1428 rows with divergence. These are predictions/independent arithmetic checks, not observed Native outcomes.

## Acceptance gates
Build isolated checked Fortran module and Native driver with repository BigInt/SAVE and accepted Patch08. Independent Python oracle must verify exact record count/order, every legacy value (8640 total fields for six pours), permutation (8640 IDs), predicted divergence histogram, repeats/input preservation and negative controls. Record exact commit/tree/parent/ref, compiler, exit codes, stdout/stderr, wall/max RSS, SHA256 manifest and artifact; bound execution and memory (60s per probe/oracle; 512 MiB process cap, 5-minute job timeout excluding install or documented equivalent). Gate on required canonical jobs and prior stage regression chain with existing Stage13 exact-SHA skip policy; no duplicate manual dispatch. Stage18 remains NOT_ACCEPTED until exact Native evidence and independent replay are adjudicated. Do not implement Stage19 alias or merge/main/release.
