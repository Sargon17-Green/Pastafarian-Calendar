BEGIN;

-- 46 positions x back offsets 1,3,7: compare the adapter to Stage12's
-- independent direct-index oracle. Fixture values are deliberately distinct.
CREATE TEMP TABLE patch06_index_actual AS
SELECT g.i,b.back,g.i-b.back AS slot,
       pastafari_sql_tamil.prior_value_patch06(
           f.visible_prefix,f.hidden_reversed,g.i,b.back
       ) AS actual
FROM discovery06_index_fixture f
CROSS JOIN generate_series(1,46) AS g(i)
CROSS JOIN (VALUES (1),(3),(7)) AS b(back);

SELECT 1/((count(*)=138
    AND bool_and(a.actual IS NOT DISTINCT FROM e.corrected_expected)
)::integer) AS patch06_adapter_138_of_138
FROM patch06_index_actual a
JOIN discovery06_index_expected e USING(i,back,slot);

SELECT 1/((count(*)=127
    AND bool_and(
        a.actual IS NOT DISTINCT FROM e.legacy_expected
        AND a.actual IS NOT DISTINCT FROM e.corrected_expected
    )
)::integer) AS patch06_positive_history_127_of_127
FROM patch06_index_actual a
JOIN discovery06_index_expected e USING(i,back,slot)
WHERE a.slot>=1;

SELECT 1/((count(*)=11
    AND bool_and(
        a.actual IS NOT NULL
        AND a.actual IS NOT DISTINCT FROM e.corrected_expected
    )
    AND count(DISTINCT a.actual)=7
)::integer) AS patch06_hidden_history_11_of_11
FROM patch06_index_actual a
JOIN discovery06_index_expected e USING(i,back,slot)
WHERE a.slot<=0;

SELECT 1/((bool_and(
    pastafari_sql_tamil.prior_value_patch06(
        visible_prefix,hidden_reversed,1,1
    ) IS NOT DISTINCT FROM hidden_logical[1]
    AND pastafari_sql_tamil.prior_value_patch06(
        visible_prefix,hidden_reversed,1,3
    ) IS NOT DISTINCT FROM hidden_logical[3]
    AND pastafari_sql_tamil.prior_value_patch06(
        visible_prefix,hidden_reversed,1,7
    ) IS NOT DISTINCT FROM hidden_logical[7]
))::integer) AS patch06_hidden_k_1_3_7
FROM discovery06_index_fixture;

-- Positive-branch probe using real production visible output and real counts.
CREATE TEMP TABLE patch06_production_probe AS
WITH prod AS MATERIALIZED (
    SELECT case_id,counts,
           pastafari_sql_tamil.visible_drops(counts) AS visible_values,
           pastafari_sql_tamil.hidden_storage_handler05(counts) AS hidden_store
    FROM discovery05_case_counts
)
SELECT case_id,
       pastafari_sql_tamil.prior_value_patch06(
           visible_values[1:1],hidden_store,2,1
       ) AS actual,
       visible_values[1] AS expected
FROM prod;

SELECT 1/((count(*)=4
    AND bool_and(actual IS NOT NULL AND actual IS NOT DISTINCT FROM expected)
)::integer) AS patch06_production_positive_probe_4_of_4
FROM patch06_production_probe;

-- Nonpositive production probes: slot 0,-2,-6 map to hidden 1,3,7.
CREATE TEMP TABLE patch06_hidden_probe AS
WITH prod AS MATERIALIZED (
    SELECT case_id,counts,
           pastafari_sql_tamil.hidden_storage_handler05(counts) AS hidden_store
    FROM discovery05_case_counts
)
SELECT case_id,
       pastafari_sql_tamil.prior_value_patch06(
           ARRAY[]::numeric[],hidden_store,1,1
       ) AS actual1,
       pastafari_sql_tamil.hidden_drop(1,counts) AS expected1,
       pastafari_sql_tamil.prior_value_patch06(
           ARRAY[]::numeric[],hidden_store,1,3
       ) AS actual3,
       pastafari_sql_tamil.hidden_drop(3,counts) AS expected3,
       pastafari_sql_tamil.prior_value_patch06(
           ARRAY[]::numeric[],hidden_store,1,7
       ) AS actual7,
       pastafari_sql_tamil.hidden_drop(7,counts) AS expected7
FROM prod;

SELECT 1/((count(*)=4
    AND bool_and(
        actual1 IS NOT NULL AND actual1 IS NOT DISTINCT FROM expected1
        AND actual3 IS NOT NULL AND actual3 IS NOT DISTINCT FROM expected3
        AND actual7 IS NOT NULL AND actual7 IS NOT DISTINCT FROM expected7
    )
)::integer) AS patch06_hidden_production_probe_12_of_12
FROM patch06_hidden_probe;

SELECT 1/((bool_and(
    pastafari_sql_tamil.prior_value_patch06(
        visible_prefix,hidden_reversed,1,8
    ) IS NULL
    AND pastafari_sql_tamil.prior_value_patch06(
        visible_prefix,hidden_reversed,48,1
    ) IS NULL
    AND pastafari_sql_tamil.prior_value_patch06(
        visible_prefix,hidden_reversed,NULL::integer,1
    ) IS NULL
    AND pastafari_sql_tamil.prior_value_patch06(
        visible_prefix,hidden_reversed,1,NULL::integer
    ) IS NULL
    AND pastafari_sql_tamil.prior_value_patch06(
        NULL::numeric[],hidden_reversed,1,1
    ) IS NULL
    AND pastafari_sql_tamil.prior_value_patch06(
        visible_prefix,NULL::numeric[],1,1
    ) IS NULL
))::integer) AS patch06_invalid_domains
FROM discovery06_index_fixture;

SELECT 1/((p.provolatile='i' AND p.proisstrict)::integer)
    AS patch06_immutable_strict
FROM pg_proc p
WHERE p.oid='pastafari_sql_tamil.prior_value_patch06(numeric[],numeric[],integer,integer)'::regprocedure;

SELECT 1/(((
    SELECT count(*) FROM pg_proc p
    JOIN pg_namespace n ON n.oid=p.pronamespace
    WHERE n.nspname='pastafari_sql_tamil' AND p.prokind='f'
) = (SELECT count(*) FROM patch06_before)+1)::integer)
    AS patch06_function_count_plus_one;

SELECT 1/((count(*)=1)::integer) AS patch06_single_new_function
FROM pg_proc p
JOIN pg_namespace n ON n.oid=p.pronamespace
WHERE n.nspname='pastafari_sql_tamil'
  AND p.prokind='f'
  AND NOT EXISTS (SELECT 1 FROM patch06_before b WHERE b.oid=p.oid);

SELECT 1/((position('legacy_prior_discovery06' IN pg_get_functiondef(
        'pastafari_sql_tamil.prior_value_patch06(numeric[],numeric[],integer,integer)'::regprocedure
    ))>0
    AND position('hidden_value_patch05' IN pg_get_functiondef(
        'pastafari_sql_tamil.prior_value_patch06(numeric[],numeric[],integer,integer)'::regprocedure
    ))>0
    AND position('prior_value_patch05' IN pg_get_functiondef(
        'pastafari_sql_tamil.prior_value_patch06(numeric[],numeric[],integer,integer)'::regprocedure
    ))=0
    AND position('prior_value_legacy05' IN pg_get_functiondef(
        'pastafari_sql_tamil.prior_value_patch06(numeric[],numeric[],integer,integer)'::regprocedure
    ))=0
    AND position('hidden_value_legacy05' IN pg_get_functiondef(
        'pastafari_sql_tamil.prior_value_patch06(numeric[],numeric[],integer,integer)'::regprocedure
    ))=0
    AND position('hidden_drop' IN pg_get_functiondef(
        'pastafari_sql_tamil.prior_value_patch06(numeric[],numeric[],integer,integer)'::regprocedure
    ))=0
    AND position('visible_grind' IN pg_get_functiondef(
        'pastafari_sql_tamil.prior_value_patch06(numeric[],numeric[],integer,integer)'::regprocedure
    ))=0
)::integer) AS patch06_route_scope;

SELECT 1/((count(*)=(SELECT count(*) FROM patch06_before)
    AND bool_and(definition=pg_get_functiondef(oid))
)::integer) AS patch06_previous_definitions_unchanged
FROM patch06_before;

\copy (SELECT * FROM patch06_index_actual ORDER BY i,back) TO '/evidence/patch06_index_actual.csv' CSV HEADER
\copy (SELECT * FROM patch06_production_probe ORDER BY case_id) TO '/evidence/patch06_production_probe.csv' CSV HEADER
\copy (SELECT * FROM patch06_hidden_probe ORDER BY case_id) TO '/evidence/patch06_hidden_probe.csv' CSV HEADER

COMMIT;
