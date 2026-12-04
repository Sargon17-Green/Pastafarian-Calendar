-- Independent index oracle. This runs only in baseline_ref and never calls
-- candidate functions. It derives expected values by direct array indexing.
CREATE TEMP TABLE discovery06_index_expected AS
WITH lookups AS (
    SELECT
        i,
        b.back,
        i-b.back AS slot,
        f.visible_prefix,
        f.hidden_logical
    FROM discovery06_index_fixture f
    CROSS JOIN generate_series(1,46) AS g(i)
    CROSS JOIN (VALUES (1),(3),(7)) AS b(back)
)
SELECT
    i,
    back,
    slot,
    CASE
        WHEN slot BETWEEN 1 AND 46 THEN visible_prefix[slot]
        ELSE NULL::numeric
    END AS legacy_expected,
    CASE
        WHEN slot BETWEEN 1 AND 46 THEN visible_prefix[slot]
        WHEN slot BETWEEN -6 AND 0 THEN hidden_logical[1-slot]
        ELSE NULL::numeric
    END AS corrected_expected
FROM lookups;

SELECT 1/((count(*)=138
    AND count(*) FILTER (WHERE slot<=0)=11
    AND count(*) FILTER (WHERE slot>=1)=127
    AND count(*) FILTER (WHERE legacy_expected IS NULL)=11
    AND count(*) FILTER (WHERE corrected_expected IS NULL)=0
)::integer) AS discovery06_independent_index_oracle_138
FROM discovery06_index_expected;

\copy (SELECT i,back,slot,legacy_expected,corrected_expected FROM discovery06_index_expected ORDER BY i,back) TO '/evidence/discovery06_index_expected.csv' CSV HEADER
