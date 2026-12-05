# Stage23 PATCH11 — latch the order from visible drop 46

## Authority and scope

Stage23 is Patch11, the next defined patch after Stage22 Discovery11 was accepted. The authoritative project prompt requires copying the order at visible drop 46 before the 12 post-stirs, then never writing that latch again. The post-stirs may continue to overwrite their own mutable order; later queries must use the latch.

## Shared preparation

A shared Discovery11 preparation route computes the accepted Stage21 first drop, the remaining 45 sequential visible drops, Patch09 alias-based pours and Patch10 snapshot/pending bowl updates. It stops immediately after drop 46 and exposes the pre-post-stir bowl state plus the order at drop 46. Stage22 uses this preparation and deliberately selects the final post-stir order. Stage23 uses the same preparation and adds the latch before post-stirs.

## Patch11 behavior

1. Copy `discovery11OrderAtDrop46` once into `patch11OrderAt46Latch`.
2. Record exactly one latch write per input case.
3. Run all 12 post-stirs from the saved pre-post-stir bowl state.
4. Preserve the final post-stir order and bowls for diagnostics.
5. Set the query order to the latched drop-46 order, never to the final post-stir order.
6. Never rewrite the latch during or after post-stirs.

## Measurable acceptance

- Six existing branch-local date pairs.
- 46 visible drops per case: 276/276 exact.
- 12 post-stirs per case: 72/72 saved sums and order numbers exact.
- 36/36 latch positions exact; six latch writes total, one per case.
- The post-stir-12 order differs from the drop-46 order in 6/6 cases, proving the overwrite pressure remains.
- 36/36 successor queries return the exact next bowl from the drop-46 order; zero mismatches.
- 36/36 final bowl values exact.
- Independent Python oracle reuses the accepted Stage22 mathematical derivation and independently checks the latch/query mapping.
- Chapel 2.10.0; compile <=240s; Native <=120s; VM <=4GiB; two Chapel threads; Native exit0; runner0; canonical names lock PASS; artifact ZIP CRC and manifest verified.

No Stage6 acceptance, main, merge or release is implied.
