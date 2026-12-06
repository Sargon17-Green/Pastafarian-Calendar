# Stage 1 V32 reversible diagonal QA

This Host experiment uses the existing ordered first/last-occurrence language.
It takes a one-based rank as input. It does not compute the calendar ring rank,
replace runtime code, or authorize a V32 Native run.

Run with Node from the repository root.

```sh
node --max-old-space-size=384 tests/sm83_v32_diagonal_qa.js
```

With the optional path to the existing adaptive QA export
(`sm83-v32-byte-bank-input-v1`), the suite additionally compares every decoded
label and the exact initial count on all six actual paths. The branch workflow
supplies this file. No fixture or algorithm from another branch is required.

## From adjacent suffix counts to one sweep

Write F_j(x) for the number of legal completions from x already-started
tokens in a fixed order and unstarted labels j through m-1. The empty suffix
has count one. This kernel accepts integer S >= 0, 0 <= m <= 47,
2 <= r_j <= 123 and S + sum(r_j) <= 5778. The calendar uses r_j >= 4.
Singletons require a different boundary condition and are explicitly rejected.

Let v_j = r_j - 1. For x >= 0 the difference between allowing the next
new label now and requiring one old token first is

```text
F_j(x) - F_j(x-1) = choose(x+v_j-1, v_j-1) F_(j+1)(x+v_j).
```

Here F_j(-1) = 0 for a nonempty suffix. In the difference term, consume
the first occurrence of j, fix its final token after the old tokens, and
choose positions for the other v_j-1 copies. All later insertions are free
to use the resulting x+v_j old tokens. This partitions the words uniquely.

Put y_j = S + sum(v_i for i < j), x_j = y_j - d, and sweep d down from
y_(m-1) to zero. Let a be the first index with x_a >= 0. Scale the suffix by

```text
C_j = x_j! / (x_a! product(v_i! for a <= i < j))
B_j = C_j F_j(x_j).
```

C_j is a multinomial integer. At a fixed diagonal C_(j+1)/C_j equals
choose(x_j+v_j, v_j). Between diagonals the ratio of the new C_j to
its previous value is x_j/b, with b = x_a if x_a > 0, else b = v_a.
At a new left endpoint the prior base had x_(a+1) = v_a-1. This explains
the second case and removes a chain of separate coefficient updates.
Process j in descending order, reading the updated right neighbor.

```text
B_j(new) = (x_j/b) B_j(old) + (v_j/(x_j+v_j)) B_(j+1)(new)
```

For x_j = 0 the old term is zero. For the last label B_(m-1) = C_m,
so initialize it to one and subsequently multiply by (x_j+v_j)/b.
Each displayed term is separately integral by the multinomial identities.
The answer is B_0 at d = 0. Each cell needs at most two small ratios and
one addition. No product of two wide integers occurs in this seed sweep.

## Reusing the state online

Start with S = 0, u = d = 0. While decoding, u is the number of introduced
labels, the base is u and s = y_u-d is the number of live old tokens.
A continuation increases d by one. Invert the displayed update, first
subtracting the neighbor term and then multiplying by s/x_j. Traverse
j in ascending order to retain the old neighbor. The last label uses
s/(x_j+v_j). A probe of only the first entry yields F_u(s-1) before deciding
whether to consume an old token.

Introducing u instead leaves d unchanged. Divide every surviving B_j by
choose(s+v_u,v_u) to rebase at u+1. These are exact wide divisions.
If P counts admissible orders of the old tokens, there are P F_u(s-1)
continuations, preceding the new label lexicographically. For the largest
active label of multiplicity r among s tokens, its final position is fixed.
The fraction starting with a smaller label is (s-r)/(s-1) when s > r.
Peel these blocks from high to low, updating P and the residual rank.
A new label multiplies P by choose(s+v_u-1,v_u-1).

The counters distinguish seed cells, committed inverse cells, probes
(including those used by a committed continuation), nontrivial rebase
divisions and joins where both P and F exceed one. They exclude other
rank arithmetic. These counts cannot be added as equal-cost instructions.

## Two-pass count experiment

Use M = 2^16139 - 1 and Q = 2^16141 - 1 = 4M + 3.
Every denominator 1 through 5778 is checked to be a unit in both rings.
For a residue z multiplied by n/d modulo R, choose the unique 0 <= t < d
with z n + t R divisible by d, divide exactly, then fold the high bits.
The numerator needs at most 14 extra bits. M and Q are coprime, and
M Q > 48^5778, a bound from at most 47 unstarted labels plus one old symbol.
Given residues a mod M and b mod Q the unique count is

```text
b + Q ((a-b)/3 mod M).
```

The division by 3 is modular. The outer product uses a shift and subtraction.
Only the first residue survives into the second sweep. This reconstruction
is for the initial count alone. The two passes do not retain a jointly
usable online unrank state.

## Interpretation of the measurements

* `stateBytes` sums minimal byte lengths of the exact B entries after each
  replacement. It excludes temporaries and heap overhead.
* `modeledBytes` charges 2,018 bytes per fixed slot, one saved residue,
  one 2,020-byte numerator and three descriptor bytes per label. When
  S = 0 and m > 1, B_0 appears only at the final step and equals B_1,
  so an implementation can alias those slots. This is a layout estimate.
  No lease, bank, caller, scrub, stack or full simultaneous allocation proof
  is implied. JavaScript BigInt objects do not implement that layout.
* Each nontrivial ratio in the non-fused schedule reads the operand, writes
  and rereads a numerator, then writes a quotient. `fixedTransferT` charges
  four 2,018-byte transfers at 4 T per byte in each pass. `trimmedTransferT`
  charges the actual minimal lengths of those four integers, omitting leading
  zero bytes. Neither charges the lift, fold, arithmetic, addressing, other
  calendar work or bank operations. This tests these specific schedules.
  It gives no universal bound or emulator timing.

The independent row recurrence is pinned to Git blob
`25ba632e849c71428dcb068b6176a0289bab2e7b`. Tests include exhaustive small
words, selected ranks, two full boundary words with known combinatorial
form, middle ranks checked by the row oracle, exact counts at totals 282,
5690 and 5778, CRT range boundaries and rejected inputs.

## Observed Host results

Baseline branch commit `82251806f27cca67290be23b4ff578b009b40acf`, push run
[47709302484](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/47709302484),
[verify job](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/47709302484/job/146270997819).
The baseline run supplies the AC.1 inputs. The new kernel was run locally
with Node 24.22.3, a 384 MiB old-space limit and a 250 s wall timeout.
The local six words came from the pinned oracle at the logged ranks.
Each SHA-256 prefix matched the corresponding adaptive job output.
The differential passed 1,705 small counts in both modes, 891 exhaustive
words, 888 selected small words, 11,556 modular unit checks, three large
counts, six synthetic boundary/middle words and six actual words.

| Total | Initial S | Seed cells | Small ratios | Exact B bytes | Split model bytes | Fixed T | Trimmed T |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 282 | 0 | 5452 | 10355 | 6633 | 97007 | 668684480 | 29152296 |
| 5690 | 2000 | 113100 | 215186 | 86562 | 64668 | 13895851136 | 11823691180 |
| 5778 | 0 | 131929 | 252662 | 185366 | 97007 | 16315901312 | 14240360192 |

| AC.1 path | Length | Seed cells | Inverse cells | Probes | Rebase divisions | Wide joins | Word SHA-256 prefix |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 4244 | 97395 | 1174 | 254 | 946 | 253 | `9a134d1fbf2e0f24114a` |
| 2 | 4126 | 67744 | 614 | 190 | 528 | 189 | `01446986ebd1ba962111` |
| 3 | 5567 | 124264 | 906 | 245 | 990 | 244 | `929c57b549bc82cde09a` |
| 4 | 3628 | 67370 | 1066 | 233 | 666 | 232 | `15e54831fce2bfa39b0f` |
| 5 | 3531 | 72460 | 824 | 398 | 861 | 397 | `d0c045b773eef712c07e` |
| 6 | 3911 | 80098 | 811 | 139 | 903 | 138 | `3d254c34b3f75f2fc953` |

At length 5778, rank 1 needs 131882 inverse cells, the middle rank 1507
and the last rank zero. Neither proposed representation meets both gates.
The exact frontier alone exceeds 98134 bytes. Even the trimmed two-pass
count exceeds the 8426880000 T whole-calendar budget in the stated model.
The next experiment can fuse modular numerator generation and exact division
and test what state remains available for online decoding. Keep the entire
calendar budget, including rank, output, bank, caller, lease and scrub costs.
