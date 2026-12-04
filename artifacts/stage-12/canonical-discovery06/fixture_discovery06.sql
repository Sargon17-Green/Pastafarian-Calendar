-- Independent index fixture: one-based visible values and distinct hidden values.
-- The hidden store is deliberately reversed [hidden7,...,hidden1].
CREATE TEMP TABLE discovery06_index_fixture AS
SELECT
    ARRAY(
        SELECT (g.i*101+17)::numeric
        FROM generate_series(1,46) AS g(i)
    ) AS visible_prefix,
    ARRAY[70707,60606,50505,40404,30303,20202,10101]::numeric[]
        AS hidden_reversed,
    ARRAY[10101,20202,30303,40404,50505,60606,70707]::numeric[]
        AS hidden_logical;
