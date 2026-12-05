-- כל 720 הדרגות one-based מכסות בדיוק את מרחב התמורות.
CREATE TEMP TABLE discovery09_permutation_input(
    rank1 integer PRIMARY KEY,
    raw_drop numeric NOT NULL
);
INSERT INTO discovery09_permutation_input(rank1,raw_drop)
SELECT g,g::numeric
FROM generate_series(1,720) AS s(g);

SELECT 1/((count(*)=720 AND count(DISTINCT rank1)=720)::integer)
    AS discovery09_fixture_permutation_ranks_720_of_720
FROM discovery09_permutation_input;
