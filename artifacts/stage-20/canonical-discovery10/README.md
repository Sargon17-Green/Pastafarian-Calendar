# Stage20 / DISCOVERY10

This isolated overlay exposes the legacy sequential mutation of the six-bowl array.

For positions 1–6, the candidate reads the current mutable bowl array, calculates the legacy stir value, and immediately writes the result to B[id]. Later positions therefore observe earlier writes. The candidate returns a six-step trace, write vector, and final bowl array.

The independent reference runs in the separate baseline_ref database. Its PL/pgSQL loop computes both the mutable legacy path and a frozen-snapshot/pending comparison. The snapshot path is an oracle only; it is not loaded into candidate_prod.

Inputs are sourced from the accepted Stage18 720-permutation and 184-frozen-real datasets. The candidate obtains order and pours through the accepted Stage19 PATCH09 function; the reference independently checks those values against the Stage18 normative tables.

The exact number of rows diverging from the frozen-snapshot result is measured by the run and recorded in its evidence. Stage01–19 regressions remain active. No production sql/ file or main branch is changed; PATCH10 remains reserved for Stage21.
