# V32 arena dispatcher: resource gate

Status: isolated implementation candidate only. This document does not accept a
calendar Stage1 gate, authorize a V32 Native run, or authorize production
integration, main, merge, or release.

## Arena contract

The arena is a logical concatenation of descriptor rows. Each row is:

- owner ID: 1 byte;
- owner-relative offset: little-endian 24-bit;
- segment length: little-endian 24-bit.

The current full-word layout uses three distinct owner groups:

| Owner | Banks | Purpose |
|---|---:|---|
| 41 | 1 | ring bank; the rank interval is excluded from scratch |
| 42 | 1 | output bank; the output interval is excluded from scratch |
| 43 | 11 | BigInt scratch |

For the measured candidate, rank length is 4,028 bytes and output length is
4,334 bytes. Therefore the logical scratch capacity is:

`13 × 8,192 − 4,028 − 4,334 = 98,134 bytes`.

The descriptor table has 14 rows: two ring segments, one output-tail segment,
and eleven full scratch-bank segments. It is stored in read-only ROMX; the
table is immutable for the lifetime of a resolved arena.

## Cached owner handles

`V32ArenaResolveOwners` resolves the three owner groups once and stores their
physical bank numbers in a 13-byte map. Each chunk checks:

1. the captured 16-bit lease epoch still equals the global epoch;
2. the cached physical bank remains in the scratch range;
3. the current lease-table tag still equals owner ID + 2.

The hot path does not rescan the owner table. A chunk is capped by the caller's
limit (maximum 256 bytes), the descriptor boundary, and the 8-KiB bank
boundary. Read/write staging uses a 256-byte WRAMX buffer. If unrelated code
changes the selected SRAM bank, it must call `V32ArenaInvalidateSelection`.

Every committed lease mutation scrubs at least one bank through
`SRAMZero8KiB`; that helper advances the lease epoch. The zeroizer is placed
in the existing single ROMX bank, avoiding any added ROM0 call-site bytes in
the nearly full ROM0. Owner tags are written only after the allocation scrub
returns, under the existing serialized-owner contract.
Release followed by reallocation to the same physical bank therefore does not
revive an old cached handle. A tag check also rejects direct lease-table
corruption even when the epoch was not advanced.

## Isolated QA coverage

The new isolated ROM test exercises:

- three owner groups totalling thirteen banks and exactly thirteen initial
  owner-index resolutions;
- 256-byte maximum chunks, a 37-byte caller cap, and descriptor-end caps;
- a descriptor crossing an 8-KiB bank boundary, split into 92 + 208 bytes;
- read/write of the ring tail while rank and output sentinels remain unchanged;
- stale-handle rejection after release/reallocation to the same bank numbers;
- tag-mismatch rejection without an epoch change;
- complete zeroization of banks 3..15 after owner release, with reserved banks
  0..2 preserved.

This QA validates the storage dispatcher only. It does not implement or accept
`mulSmall`, `divSmall`, the BigInt count routine, the exact >4-label fallback,
or a calendar V32 Native execution.

## Exact >4-label fallback: measured blocker

The current exact direct-suffix fallback's largest reverse row requires
20,242,095 bytes, far above the 98,134-byte arena.

A separate experiment generalized the four-label recurrence to 46 labels on the
largest actual full-word path (5,567 total labels-count units). Its final count
matched the independent exact count, but the recurrence's simultaneous
intermediate vector peaked at 169,197 bytes. That is 71,063 bytes over the
arena capacity. Correctness of the generalized recurrence therefore does not
establish an implementable SRAM layout.

No Native run is justified until a new exact >4-label representation fits the
arena and a complete worst-case T-cycle proof is below the existing 120,000
frame ceiling. The proof must include multi-precision multiply/divide work,
all SRAM bank selections, lease-table validation, allocation/release scrubbing,
stale-handle rejection, output/rank preservation, and caller state.

## Next

Develop and independently verify a compressed exact >4-label fallback whose
peak live storage is at most 98,134 bytes. Then measure the complete worst-case
cycle count, including all chunk transfers and bank changes. Keep the current
dispatcher isolated; do not run V32 Native or integrate it into the calendar
until both resource gates pass.
