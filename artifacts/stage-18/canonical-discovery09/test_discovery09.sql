\set ON_ERROR_STOP on
BEGIN;

CREATE TEMP TABLE discovery09_permutation_expected(
    rank1 integer PRIMARY KEY,
    raw_drop numeric NOT NULL,
    stone_index integer NOT NULL,
    position_ids integer[] NOT NULL,
    order_ids integer[] NOT NULL,
    old_bowls numeric[] NOT NULL,
    stone_wheat numeric NOT NULL,
    stone_barley numeric NOT NULL,
    stone_salt numeric NOT NULL,
    normative_pours numeric[] NOT NULL,
    fixed_pours numeric[] NOT NULL
);
\copy discovery09_permutation_expected FROM '/evidence/discovery09_permutation_expected.csv' CSV HEADER

CREATE TEMP TABLE discovery09_real_expected(
    case_id text NOT NULL,
    drop_index integer NOT NULL,
    raw_drop numeric NOT NULL,
    generated_drop numeric NOT NULL,
    position_ids integer[] NOT NULL,
    order_ids integer[] NOT NULL,
    old_bowls numeric[] NOT NULL,
    stone_wheat numeric NOT NULL,
    stone_barley numeric NOT NULL,
    stone_salt numeric NOT NULL,
    normative_pours numeric[] NOT NULL,
    fixed_pours numeric[] NOT NULL,
    PRIMARY KEY(case_id,drop_index)
);
\copy discovery09_real_expected FROM '/evidence/discovery09_real_expected.csv' CSV HEADER

CREATE TEMP TABLE discovery09_permutation_actual AS
SELECT
    e.*,
    p.order_ids AS actual_order_ids,
    p.read_ids AS actual_read_ids,
    p.pours AS actual_pours
FROM discovery09_permutation_expected e
CROSS JOIN LATERAL pastafari_sql_tamil.legacy_fixed_bowl_pour_probe_discovery09(
    e.old_bowls,e.raw_drop,e.stone_index
) AS p;

CREATE TEMP TABLE discovery09_real_actual AS
SELECT
    e.*,
    p.order_ids AS actual_order_ids,
    p.read_ids AS actual_read_ids,
    p.pours AS actual_pours
FROM discovery09_real_expected e
CROSS JOIN LATERAL pastafari_sql_tamil.legacy_fixed_bowl_pour_probe_discovery09(
    e.old_bowls,e.raw_drop,e.drop_index
) AS p;

SELECT 1/((count(*)=720
    AND bool_and(actual_order_ids IS NOT DISTINCT FROM order_ids))::integer)
    AS discovery09_synthetic_order_match_720_of_720
FROM discovery09_permutation_actual;

SELECT 1/((count(*)=720
    AND bool_and(actual_read_ids=ARRAY[1,2,3]::integer[])
    AND bool_and(actual_pours IS NOT DISTINCT FROM fixed_pours))::integer)
    AS discovery09_synthetic_fixed_route_720_of_720
FROM discovery09_permutation_actual;

SELECT 1/((count(*) FILTER (
        WHERE actual_read_ids IS DISTINCT FROM position_ids
    )=714
    AND count(*) FILTER (
        WHERE actual_read_ids IS NOT DISTINCT FROM position_ids
    )=6)::integer)
    AS discovery09_synthetic_position_red_714_of_720
FROM discovery09_permutation_actual;

SELECT 1/((min(rank1) FILTER (
    WHERE actual_read_ids IS DISTINCT FROM position_ids
)=7)::integer)
    AS discovery09_synthetic_first_red_rank_7
FROM discovery09_permutation_actual;

SELECT count(*) FILTER (
    WHERE actual_pours IS DISTINCT FROM normative_pours
) AS discovery09_synthetic_numeric_red_rows
FROM discovery09_permutation_actual;

SELECT 1/((count(*) FILTER (
    WHERE actual_pours IS DISTINCT FROM normative_pours
)>0)::integer)
    AS discovery09_synthetic_numeric_expected_red_observed
FROM discovery09_permutation_actual;

CREATE TEMP TABLE discovery09_real_metrics AS
SELECT
    count(*) AS rows_seen,
    count(DISTINCT case_id) AS cases_seen,
    count(DISTINCT (case_id,drop_index)) AS unique_rows,
    count(*) FILTER (
        WHERE actual_read_ids IS DISTINCT FROM position_ids
    ) AS position_red_rows,
    count(*) FILTER (
        WHERE actual_pours IS DISTINCT FROM normative_pours
    ) AS numeric_red_rows
FROM discovery09_real_actual;

SELECT 1/((rows_seen=184 AND cases_seen=4 AND unique_rows=184
    AND position_red_rows=184)::integer)
    AS discovery09_real_position_red_184_of_184
FROM discovery09_real_metrics;

SELECT 1/((count(*)=184
    AND bool_and(actual_order_ids IS NOT DISTINCT FROM order_ids))::integer)
    AS discovery09_real_order_match_184_of_184
FROM discovery09_real_actual;

SELECT 1/((count(*)=184
    AND bool_and(actual_read_ids=ARRAY[1,2,3]::integer[])
    AND bool_and(actual_pours IS NOT DISTINCT FROM fixed_pours))::integer)
    AS discovery09_real_fixed_route_184_of_184
FROM discovery09_real_actual;

SELECT numeric_red_rows AS discovery09_real_numeric_red_rows
FROM discovery09_real_metrics;

SELECT 1/((numeric_red_rows>0)::integer)
    AS discovery09_real_numeric_expected_red_observed
FROM discovery09_real_metrics;

\copy (SELECT rank1,raw_drop,actual_order_ids,actual_read_ids,actual_pours,position_ids,normative_pours,fixed_pours FROM discovery09_permutation_actual ORDER BY rank1) TO '/evidence/discovery09_permutation_actual.csv' CSV HEADER
\copy (SELECT case_id,drop_index,raw_drop,actual_order_ids,actual_read_ids,actual_pours,position_ids,normative_pours,fixed_pours FROM discovery09_real_actual ORDER BY case_id,drop_index) TO '/evidence/discovery09_real_actual.csv' CSV HEADER

SELECT 1/((count(*)=(SELECT count(*) FROM discovery09_before_functions)
    AND bool_and(definition=pg_get_functiondef(oid)))::integer)
    AS discovery09_previous_definitions_unchanged
FROM discovery09_before_functions;

SELECT 1/((count(*)=1
    AND bool_and(p.proname='legacy_fixed_bowl_pour_probe_discovery09'))::integer)
    AS discovery09_new_function_1
FROM pg_proc p
JOIN pg_namespace n ON n.oid=p.pronamespace
WHERE n.nspname='pastafari_sql_tamil'
  AND NOT EXISTS (
      SELECT 1 FROM discovery09_before_functions b WHERE b.oid=p.oid
  );

SELECT 1/((count(*)=1
    AND bool_and(l.lanname='sql' AND p.provolatile='i' AND p.proisstrict))::integer)
    AS discovery09_sql_immutable_strict
FROM pg_proc p
JOIN pg_namespace n ON n.oid=p.pronamespace
JOIN pg_language l ON l.oid=p.prolang
WHERE n.nspname='pastafari_sql_tamil'
  AND p.proname='legacy_fixed_bowl_pour_probe_discovery09';

SELECT 1/((position('order_patch_from_value_patch08' IN pg_get_functiondef(
        'pastafari_sql_tamil.legacy_fixed_bowl_pour_probe_discovery09(numeric[],numeric,integer)'::regprocedure
    ))>0
    AND position('p_bowls[1]' IN pg_get_functiondef(
        'pastafari_sql_tamil.legacy_fixed_bowl_pour_probe_discovery09(numeric[],numeric,integer)'::regprocedure
    ))>0
    AND position('p_bowls[2]' IN pg_get_functiondef(
        'pastafari_sql_tamil.legacy_fixed_bowl_pour_probe_discovery09(numeric[],numeric,integer)'::regprocedure
    ))>0
    AND position('p_bowls[3]' IN pg_get_functiondef(
        'pastafari_sql_tamil.legacy_fixed_bowl_pour_probe_discovery09(numeric[],numeric,integer)'::regprocedure
    ))>0
    AND position('pastafari_sql_tamil_test' IN pg_get_functiondef(
        'pastafari_sql_tamil.legacy_fixed_bowl_pour_probe_discovery09(numeric[],numeric,integer)'::regprocedure
    ))=0
    AND position('bowl_order_from_drop' IN pg_get_functiondef(
        'pastafari_sql_tamil.legacy_fixed_bowl_pour_probe_discovery09(numeric[],numeric,integer)'::regprocedure
    ))=0
    AND to_regnamespace('pastafari_sql_tamil_test') IS NULL)::integer)
    AS discovery09_route_scope;

SELECT 1/((to_regprocedure(
        'pastafari_sql_tamil.install_order_aliases(integer[])'
    ) IS NULL
    AND to_regprocedure(
        'pastafari_sql_tamil.bowl_by_legacy_position(numeric[],integer)'
    ) IS NULL
    AND to_regprocedure(
        'pastafari_sql_tamil.patched_pours(numeric,integer,numeric[],integer[])'
    ) IS NULL
    AND NOT EXISTS (
        SELECT 1 FROM pg_proc p
        JOIN pg_namespace n ON n.oid=p.pronamespace
        WHERE n.nspname='pastafari_sql_tamil'
          AND p.proname IN ('vault_old','pending_bowl_updates','in_place_bowl_update_patch')
    ))::integer)
    AS discovery09_patch09_and_patch10_absent;

WITH probes AS (
    SELECT old_bowls,raw_drop,stone_index AS p_i
    FROM discovery09_permutation_expected
    WHERE rank1 IN (1,7,720)
    UNION ALL
    SELECT old_bowls,raw_drop,drop_index
    FROM discovery09_real_expected
    WHERE case_id='foundation_equal' AND drop_index IN (1,46)
), repeated_calls AS (
    SELECT
        a.order_ids AS order_a,
        a.read_ids AS read_a,
        a.pours AS pours_a,
        b.order_ids AS order_b,
        b.read_ids AS read_b,
        b.pours AS pours_b
    FROM probes p
    CROSS JOIN LATERAL pastafari_sql_tamil.legacy_fixed_bowl_pour_probe_discovery09(
        p.old_bowls,p.raw_drop,p.p_i
    ) AS a
    CROSS JOIN LATERAL pastafari_sql_tamil.legacy_fixed_bowl_pour_probe_discovery09(
        p.old_bowls,p.raw_drop,p.p_i
    ) AS b
)
SELECT 1/((count(*)=5 AND bool_and(
    order_a IS NOT DISTINCT FROM order_b
    AND read_a IS NOT DISTINCT FROM read_b
    AND pours_a IS NOT DISTINCT FROM pours_b
))::integer)
    AS discovery09_repeated_invocation_exact
FROM repeated_calls;

COMMIT;
