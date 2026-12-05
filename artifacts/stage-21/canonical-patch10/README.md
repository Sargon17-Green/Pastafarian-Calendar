# Stage21 / PATCH10

This isolated candidate replaces Stage20's legacy in-place update with a frozen-read snapshot and per-physical-bowl pending values. All six reads use original oldBowls; writes are accumulated by bowl ID in pending; the final array is exposed only after position 6.

The accepted Stage20 independent PL/pgSQL oracle supplies the frozen-snapshot expected trace, write vector, and final bowls. The workflow reruns Stage01–20 regressions, all 720 synthetic permutations, all 184 frozen real drops, and Stage20 legacy-scar checks. No production sql/ source or main branch is changed.
