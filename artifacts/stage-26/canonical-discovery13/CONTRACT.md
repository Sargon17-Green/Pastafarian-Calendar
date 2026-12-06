# Stage26 / DISCOVERY13 — biased modulo selection

Parent: accepted Stage25 PATCH12, e52bd8cff35c986ab9b156df7188a45287089bb4, tested 711316d8aefdcbe1b8a138d2a9ce00d603517021.
Authority: original 06-implementation-prompt.md (2026-08-26, Library file_000000003bf881f5bee252b1c10017c9), lines 758–768 and 4018–4047, stage map and DISCOVERY rules 980–1030.

Historical legacy: biasedLegacyPick(x,N) = regularMod(x-1,N)+1, called on the first answer without rejection. This isolated overlay reproduces that route, not historical execution evidence. For the short domain 1<=N<=M, M=2^127-1, all integer x in 1..M, step +/-1. The canonical normative oracle (QA only) advances in the same ring until x<=floor(M/N)*N. No PATCH13 implementation or production sql/ modification.

Derivation: M=qN+r. Under direct modulo, buckets 1..r have q+1 preimages and the other N-r buckets have q. Unequal multiplicities iff r>0. This is exact, not a random-frequency estimate. A rejected answer need not change the final selected ID; report both counts separately.

Fixture family: N in {1,2,3,5,M-1,M}; distinct valid x in {1,limit-1,limit,limit+1,M}; steps +/-1. Independent exact BigInt preflight predicted 46 unique triples, 6 selected-ID divergences, 10 answers requiring rejection; remaining rows match. Python oracle independently reconstructs all triples and explicitly advances at most ten steps; no candidate code or fixtures from other branches. These are predictions, not Native results.

Gates: all 46 rows match the direct legacy rule and use exactly one ring read; independent Python comparator detects exactly 6 semantic RED and 10 rejection-required rows; exact bucket mass; repeatability, ten invalid/null inputs, exactly two new immutable strict SQL functions, previous definitions unchanged, PATCH13 absent; Stage01–25 regressions in PostgreSQL 17.12, locked parent and source, bounded job/statement/step, explicit exits, raw CSV and artifact hashes. The existing Stage25 harness is reused on the new SHA with historical Stage25 metadata checks against its exact tested commit (not rewriting history). New stage-specific delta is checked separately. No Stage27 before acceptance.
