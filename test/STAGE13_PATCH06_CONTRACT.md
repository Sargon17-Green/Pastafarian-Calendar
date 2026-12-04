# Stage13 Patch06 — hidden-history routing
PROJECT_ID: PC-BRANCH-FORTRAN-ENGLISH

Original specification: 06-implementation-prompt.md lines 702–707, 3604–3617, 1891–1903 and 961–972. The stage sequence is Stage12 Discovery06 followed by Stage13 Patch06. Stage12 acceptance is recorded at b84f2b95a28a69e4080573c61c04560c851adc37; its tested source SHA is f43df135cc1ed7fbab1d9e35d469465a279e423b.

## Contract

Inputs: a 46-element visible BigInt dropStore, a seven-element legacyHidden array in its existing physical farthest-to-nearest order, day i in 1..46, and back in {1,3,7}. Define slot=i-back.

Routing:
- If slot>=1, return legacyPrior(dropStore,i,back) unchanged.
- If slot<=0, compute hiddenK=1-slot and return hiddenByNearness(legacyHidden,hiddenK).
- The valid input domain makes hiddenK range 1..7: slot 0 maps to hidden1; -1 to hidden2; ...; -6 to hidden7.
- hiddenByNearness remains the only near-first translator and retains its existing legacyHidden(8-k) mapping. Do not reverse or rewrite the physical array. Do not modify legacyPrior, hiddenByNearness, Discovery05 storage, or the accepted Stage12 raw observation.

Invalid inputs: reject i outside 1..46, back outside {1,3,7}, and any dropStore whose size is not exactly 46. No result may be returned for these controls.

## Independent oracle and coverage

Use synthetic, deterministic BigInt timelines rather than the visible-drop recurrence or another branch's fixtures. For vector v in {1,2}, define visible slot s>=1 as v*10^33+s and physical legacyHidden(j)=v*10^33+108-j for j=1..7. The independent Python integer oracle therefore expects v*10^33+s for positive slots and v*10^33+101-s for slots 0,-1,...,-6.

Enumerate every i=1..46 and back in {1,3,7}: 138 cases per vector, partitioned into 127 positive and 11 hidden requests, covering all seven hidden slots. Run vector1, vector2, then vector1 again in one Native process: 414 exact ordered records, 381 visible and 33 hidden; repeat 138/138 and input immutability 3/3. Four isolated negative controls cover i=0, i=47, back=2, and a 45-element dropStore. Each process has a 3-second timeout; aggregate compile/oracle work is bounded to 30 seconds and 1 GiB address space.

The Native probe is compiled with GNU Fortran -std=f2018 -Wall -Wextra -fcheck=all. Preserve compiler/version, compile exit/log, Native stdout/stderr/exit, every invalid-control stdout/stderr/exit, independent-oracle output, resource log, exact source commit/tree/parent/ref, source SHA256 list, manifest and uploaded ZIP. The Stage13 workflow is invoked only after the exact-SHA Stage12 Native job succeeds. Canonical regressions remain required. Stage13 acceptance is bounded to this routing contract; it does not claim the complete visible-drop recurrence or Stage14 behavior.
