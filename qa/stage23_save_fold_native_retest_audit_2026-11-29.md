# Stage23 SAVE Native retest and integration design — 2026-11-29

PROJECT_ID: PC-BRANCH-FALSE-ARABIC
Workflow HEAD: 5c98733ca1135022379a762d1e907e0fcd7b11ba
Source pin: 422874de123623dc262eecc80e3624fc9f02c281
Runtime pin: eb3135565a8670cced3f6bbca4dbf7b014c45634
Run: 46205012942; candidate job 141165579099 SUCCESS; old_counts job 141165579402 FAILURE.
Both exact checkout logs and preflight pass verified. Independently downloaded and hashed artifacts:
- 15287346869: 0b7bd050fb973261f4977966e830ba34a1e3735260f0658072005f121a1a25fb (159 entries)
- 15287536206: 661ff056667eeee0f7fa338a0482ceb9f2be50324de4f3d95e6f5def85b4ca6e (225 entries)
All ZIP CRC, 88 program manifest SHA256 comparisons, 44 receipts including stdout/stderr hashes, RSS files, exit/time predicates, source blob SHA1, and physical-frame probe A LF/empty stderr independently checked.
Candidate 11/11 pair programs, 22/22 inputs PASS; max 7908 KiB and 0.044 s. Old counts 32/33 pair programs; max 7884 KiB and 0.631 s. The failing old_25_00 first invocation passes allocation assertion then returns sign=1 length=15 limbs=14 times 511 then 1, i.e. M=2^127-1 rather than zero. Exit1; S23_OLD_RESULT_0; second invocation not reached. Do not relabel as expected RED retroactively.

## Root cause
Pinned bigint blob 1e8de1147ba46cd0eb75a47f24673bbd9783946f defines g as [z;\\-1-ø], documented for no extra temporary. Pinned bootstrap blob f3e51dabc3c4afc95ad75ea79c572f5024f75a38 op25 uses r;g;!0=y;g;!0>&[w;r:]?. After the first comparison, one boolean remains below the next address. With actual depth z+1, g picks y+1 rather than y (length, not sign). A local independent array/pick simulation reproduced this shift (zero sign 0, length 1). The exact native result is consistent. A minimal isolated correction is r;g;!0=d:y;g;!0>d;&[w;r:]? (d is saved by frame; no other temporary at either g). This correction is a proposed overlay, not Native-tested or production-applied.

## Guarded integration contract (QA overlay, not promotion)
Keep pinned source and bootstrap immutable. QA-copy append two isolated new slots after full bootstrap (41 guard, 42 relocated tested fold; avoid existing production op21). Guard reads sign, width and digits separately with no temporary at g; accept only canonical nonnegative 1..32 radix-512 limbs (zero iff sign0/length1/digit0; positive sign1/top digit>0; all digits 0..511). For valid out-of-domain allocated inputs route to unchanged op25, never call fold; preserve old public op25 behavior and explicitly report zero correction only on guarded path. No arbitrary invalid-address promise. Preserve c, k, all framed registers, retained handles, prefix, physical depth and exact append-only allocation; fresh result for fold. Overlay redirects only identified SAVE call sites inside the QA copy (op24/29/31/37/38/39); do not replace production op25, alter published behavior or claim unbounded equivalence. Validate layout and unique substitutions, reverse diff, unchanged source/boot pins, negative/wide fallback with direct old-op25 comparator, canonical oracle 0 or 1+(x-1)%M, positive multiples and boundary widths 29/30/32/33. Distinguish semantic oracle from old-op25 comparator on known zero bug. Native small tests first; then integrated bounded op40 differential fresh/interleaving with original gate, no duplicate full or dispatch.

## Allocation feasibility
Previously audited op40 SAVE bound <2^258 implies <=29 radix-512 limbs, inside tested candidate's 32-limb domain; not an unrestricted public-domain proof. Direct SAVE call count previously audited 3591 = 225+56+2806+6+414+84. Candidate isolated cumulative <=160 cells excluding caller arg (observed max123); provisional guard overhead 23 frame+return and 1 forwarded argument, so target <=184 total per eligible call excluding original caller argument, to be proved against actual generated guard. Old nonnegative cost >=5800 (5723 + min division77). Conditional reduction >=3591*(5800-184)=20,167,056 cells. Illustrative subtraction from historical 81,582,728 measured cells gives 61,415,672 cells (~1.373 GiB at 24 bytes per token, excluding other allocations). This is conditional static arithmetic, NOT an integrated measured heap bound: confirm exact same call population/workload, guard accounting, and full RSS/wall clock. No runtime prediction or acceptance from this estimate. Maintain 600s/2GiB; no double-full claim.

Stage23 NOT_ACCEPTED; scoped candidate Native PASS only; old baseline FAILURE; production untouched; no Stage24/main/merge/release.
