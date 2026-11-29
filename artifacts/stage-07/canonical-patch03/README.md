# Stage07 PATCH03 — chronological distance fallback

PROJECT_ID=PC-BRANCH-SQL-TAMIL
BRANCH=SQL+தமிழ்
PARENT=b215ed1784f6ed6f9d99b87aa119802d7e6df617
STAGE=7
KIND=PATCH
PATCH=03
EXPECTED_REPOSITORY_STATE=EXPECTED_GREEN

## Contract

Keep the Stage06 legacy function \`old_distance(c,t)=abs(day_tag(c)-day_tag(t))\` unchanged and retain \`distance_legacy_handler\` as an auditable legacy path.

The new \`distance_patch(c,t)\` materializes the legacy value once as \`d\`, independently computes \`chronological=abs(t-c)\`, replaces \`d\` only when it differs from the chronological value, and returns \`d+1\`. The public \`distance(c,t)\` route calls only \`distance_patch\`. NULL and invalid values remain NULL; all arithmetic stays PostgreSQL exact numeric/integer arithmetic. Both new/routed functions are SQL, IMMUTABLE, and STRICT.

## Measurable gates

- 16 distinct exact-integer pairs: all 12 Stage06 discovery cases plus four additional direction, wide-crossing, and boundary cases.
- Candidate checks independently inspect legacy output, legacy-handler output, patch output, public route output, reverse-direction symmetry, and the exact \`chronological+1\` result.
- Separate normative database checks the 16 typed expected values using its independent \`day_count\` implementation and direct integer arithmetic; no candidate function is loaded or called there.
- The prior Stage06 9/12 RED + 3/12 controls remain recorded before PATCH03 is loaded.
- Seven invalid inputs (NULL, fractional, NaN, +Infinity, -Infinity) remain NULL on all four relevant routes.
- Eight previously accepted function definitions remain byte-for-byte unchanged; route, SQL-language, immutability, strictness, bootstrap, and production-isolation gates remain enforced.
- Source locks cover the eight baseline files and all accepted Stage02/03/04/05/06 artifacts plus the four PATCH03 files: 29 Git blobs total.

PostgreSQL 17.12; 2 CPU / 2 GiB; network disabled; reference timeout 900s / 600s statement timeout; candidate timeout 90s / 5s statement timeout. This commit changes only \`artifacts/stage-07/canonical-patch03/**\` and its workflow. It does not change \`sql/00–27\`, the normative oracle, Stage08, main, merge, reset, release, or tags.
