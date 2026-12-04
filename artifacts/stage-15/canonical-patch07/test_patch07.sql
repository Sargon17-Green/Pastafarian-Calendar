\set ON_ERROR_STOP on
BEGIN;

CREATE TEMP TABLE patch07_row_actual AS
SELECT g.grind,
       pastafari_sql_tamil.grind_row_patch07(g.grind) AS actual,
       n.row_value AS normative
FROM generate_series(0,11) AS g(grind)
LEFT JOIN discovery07_normative_rows n ON n.g=g.grind;

SELECT 1/((count(*)=12
    AND bool_and(
        CASE WHEN grind=0
            THEN actual IS NOT DISTINCT FROM ARRAY[0,0,0,0,0]
            ELSE actual IS NOT NULL
                 AND actual IS NOT DISTINCT FROM normative
        END
    )
    AND count(DISTINCT actual) FILTER (WHERE grind BETWEEN 1 AND 11)=11
    AND bool_and(
        cardinality(actual)=5
        AND array_position(actual,NULL::integer) IS NULL
    )
)::integer) AS patch07_rows_12_of_12
FROM patch07_row_actual;

SELECT 1/((count(*)=11
    AND bool_and(actual IS NOT NULL AND actual IS NOT DISTINCT FROM row_value)
    AND count(DISTINCT actual)=11
)::integer) AS patch07_normative_rows_11_of_11
FROM patch07_row_actual
JOIN discovery07_normative_rows n ON n.g=patch07_row_actual.grind
WHERE patch07_row_actual.grind BETWEEN 1 AND 11;

SELECT 1/((pastafari_sql_tamil.grind_row_patch07(0)
                IS NOT DISTINCT FROM ARRAY[0,0,0,0,0]
    AND pastafari_sql_tamil.grind_row_patch07(-1) IS NULL
    AND pastafari_sql_tamil.grind_row_patch07(12) IS NULL
    AND pastafari_sql_tamil.grind_row_patch07(NULL::integer) IS NULL
)::integer) AS patch07_sentinel_bounds;

CREATE TEMP TABLE patch07_trace_actual AS
WITH f(case_id,seed,p1,p3,p7,stones) AS (
    VALUES
      ('a',2::numeric,3::numeric,5::numeric,7::numeric,ARRAY[11,13,17,19,23]::numeric[]),
      ('b',29::numeric,31::numeric,37::numeric,41::numeric,ARRAY[43,47,53,59,61]::numeric[])
)
SELECT f.case_id,t.grind,t.grind_row,t.x,
       e.x AS normative,r.row_value AS normative_row
FROM f
CROSS JOIN LATERAL pastafari_sql_tamil.grind_trace_patch07(
    f.seed,f.p1,f.p3,f.p7,f.stones
) t
JOIN discovery07_expected_trace e
  ON e.case_id=f.case_id AND e.g=t.grind AND e.shift=0
JOIN discovery07_normative_rows r ON r.g=t.grind;

SELECT 1/((count(*)=22
    AND count(DISTINCT case_id)=2
    AND count(*) FILTER (WHERE grind=11)=2
    AND bool_and(
        x IS NOT NULL
        AND x IS NOT DISTINCT FROM normative
        AND grind_row IS NOT DISTINCT FROM normative_row
    )
)::integer) AS patch07_trace_normative_22_of_22
FROM patch07_trace_actual;

CREATE TEMP TABLE patch07_real_actual AS
WITH prod AS MATERIALIZED (
    SELECT case_id,counts,
           pastafari_sql_tamil.hidden_storage_handler05(counts) AS hidden_store
    FROM discovery05_case_counts
)
SELECT prod.case_id,
       pastafari_sql_tamil.one_visible_drop_patch07(
           1,prod.counts,ARRAY[]::numeric[],prod.hidden_store
       ) AS actual,
       pastafari_sql_tamil.one_visible_drop(
           1,prod.counts,ARRAY[]::numeric[]
       ) AS production_control,
       e.normative_value AS normative,
       pastafari_sql_tamil.one_visible_drop_patch07(
           1,prod.counts,ARRAY[]::numeric[],prod.hidden_store
       ) AS repeated
FROM prod
JOIN discovery05_expected e USING(case_id)
WHERE e.drop_index=1;

SELECT 1/((count(*)=4
    AND bool_and(
        actual IS NOT NULL
        AND actual IS NOT DISTINCT FROM production_control
        AND actual IS NOT DISTINCT FROM normative
    )
)::integer) AS patch07_real_production_4_of_4
FROM patch07_real_actual;

SELECT 1/((count(*)=4
    AND bool_and(actual IS NOT DISTINCT FROM repeated)
)::integer) AS patch07_repeat_exact_4_of_4
FROM patch07_real_actual;

SELECT 1/(( 
    (SELECT count(*)=11
        AND count(*) FILTER (WHERE actual IS NULL)=1
        AND bool_and(actual IS NOT DISTINCT FROM shifted)
     FROM discovery07_row_actual)
    AND
    (SELECT count(*)=22
        AND count(*) FILTER (WHERE x IS NULL)=2
        AND bool_and(x IS NOT DISTINCT FROM shifted)
     FROM discovery07_trace_actual)
    AND
    (SELECT count(*)=4
        AND bool_and(actual IS NULL
                     AND control IS NOT DISTINCT FROM normative)
     FROM discovery07_real_actual)
)::integer) AS patch07_legacy_red_preserved;

SELECT 1/(( 
    pastafari_sql_tamil.grind_row_patch07(-1) IS NULL
    AND pastafari_sql_tamil.grind_row_patch07(12) IS NULL
    AND pastafari_sql_tamil.grind_row_patch07(NULL::integer) IS NULL
    AND (SELECT count(*) FROM pastafari_sql_tamil.grind_trace_patch07(
        2,3,5,7,ARRAY[11,13]::numeric[]
    ))=0
    AND (SELECT count(*) FROM pastafari_sql_tamil.grind_trace_patch07(
        2,3,5,7,'[0:4]={11,13,17,19,23}'::numeric[]
    ))=0
    AND (SELECT count(*) FROM pastafari_sql_tamil.grind_trace_patch07(
        2,3,5,7,ARRAY[11,NULL,17,19,23]::numeric[]
    ))=0
    AND (SELECT count(*) FROM pastafari_sql_tamil.grind_trace_patch07(
        2,3,5,7,NULL::numeric[]
    ))=0
    AND NOT EXISTS (
        SELECT 1
        FROM discovery05_case_counts c
        WHERE pastafari_sql_tamil.one_visible_drop_patch07(
                  0,c.counts,ARRAY[]::numeric[],
                  pastafari_sql_tamil.hidden_storage_handler05(c.counts)
              ) IS NOT NULL
           OR pastafari_sql_tamil.one_visible_drop_patch07(
                  47,c.counts,ARRAY[]::numeric[],
                  pastafari_sql_tamil.hidden_storage_handler05(c.counts)
              ) IS NOT NULL
           OR pastafari_sql_tamil.one_visible_drop_patch07(
                  1,c.counts,ARRAY[999]::numeric[],
                  pastafari_sql_tamil.hidden_storage_handler05(c.counts)
              ) IS NOT NULL
           OR pastafari_sql_tamil.one_visible_drop_patch07(
                  1,c.counts,ARRAY[]::numeric[],ARRAY[1,2]::numeric[]
              ) IS NOT NULL
           OR pastafari_sql_tamil.one_visible_drop_patch07(
                  1,NULL::pastafari_sql_tamil.work_counts,
                  ARRAY[]::numeric[],
                  pastafari_sql_tamil.hidden_storage_handler05(c.counts)
              ) IS NOT NULL
    )
)::integer) AS patch07_invalid_domains;

SELECT 1/((count(*)=3
    AND bool_and(p.provolatile='i' AND p.proisstrict AND l.lanname='sql')
)::integer) AS patch07_immutable_strict
FROM pg_proc p
JOIN pg_namespace n ON n.oid=p.pronamespace
JOIN pg_language l ON l.oid=p.prolang
WHERE n.nspname='pastafari_sql_tamil'
  AND p.proname IN (
      'grind_row_patch07',
      'grind_trace_patch07',
      'one_visible_drop_patch07'
  )
  AND p.prokind='f';

SELECT 1/(((
    SELECT count(*) FROM pg_proc p
    JOIN pg_namespace n ON n.oid=p.pronamespace
    WHERE n.nspname='pastafari_sql_tamil' AND p.prokind='f'
) = (SELECT count(*) FROM patch07_before)+3)::integer)
    AS patch07_function_count_plus_three;

SELECT 1/((count(*)=3
    AND bool_and(p.provolatile='i' AND p.proisstrict AND l.lanname='sql')
)::integer) AS patch07_three_new_functions
FROM pg_proc p
JOIN pg_namespace n ON n.oid=p.pronamespace
JOIN pg_language l ON l.oid=p.prolang
WHERE n.nspname='pastafari_sql_tamil'
  AND p.prokind='f'
  AND NOT EXISTS (SELECT 1 FROM patch07_before b WHERE b.oid=p.oid);

SELECT 1/((position('[0:11][1:5]' IN pg_get_functiondef(
        'pastafari_sql_tamil.grind_row_patch07(integer)'::regprocedure
    ))>0
    AND position('{0,0,0,0,0}' IN pg_get_functiondef(
        'pastafari_sql_tamil.grind_row_patch07(integer)'::regprocedure
    ))>0
    AND position('grind_row_patch07' IN pg_get_functiondef(
        'pastafari_sql_tamil.grind_trace_patch07(numeric,numeric,numeric,numeric,numeric[])'::regprocedure
    ))>0
    AND position('legacy_grind_row_discovery07' IN pg_get_functiondef(
        'pastafari_sql_tamil.grind_trace_patch07(numeric,numeric,numeric,numeric,numeric[])'::regprocedure
    ))=0
    AND position('grind_trace_patch07' IN pg_get_functiondef(
        'pastafari_sql_tamil.one_visible_drop_patch07(integer,pastafari_sql_tamil.work_counts,numeric[],numeric[])'::regprocedure
    ))>0
    AND position('prior_value_patch06' IN pg_get_functiondef(
        'pastafari_sql_tamil.one_visible_drop_patch07(integer,pastafari_sql_tamil.work_counts,numeric[],numeric[])'::regprocedure
    ))>0
    AND position('legacy_grind_trace_discovery07' IN pg_get_functiondef(
        'pastafari_sql_tamil.one_visible_drop_patch07(integer,pastafari_sql_tamil.work_counts,numeric[],numeric[])'::regprocedure
    ))=0
    AND position('pastafari_sql_tamil_test' IN (
        pg_get_functiondef('pastafari_sql_tamil.grind_row_patch07(integer)'::regprocedure)
        || pg_get_functiondef('pastafari_sql_tamil.grind_trace_patch07(numeric,numeric,numeric,numeric,numeric[])'::regprocedure)
        || pg_get_functiondef('pastafari_sql_tamil.one_visible_drop_patch07(integer,pastafari_sql_tamil.work_counts,numeric[],numeric[])'::regprocedure)
    ))=0
)::integer) AS patch07_route_scope;

SELECT 1/((count(*)=(SELECT count(*) FROM patch07_before)
    AND bool_and(definition=pg_get_functiondef(oid))
)::integer) AS patch07_previous_definitions_unchanged
FROM patch07_before;

\copy (SELECT * FROM patch07_row_actual ORDER BY grind) TO '/evidence/patch07_row_actual.csv' CSV HEADER
\copy (SELECT * FROM patch07_trace_actual ORDER BY case_id,grind) TO '/evidence/patch07_trace_actual.csv' CSV HEADER
\copy (SELECT * FROM patch07_real_actual ORDER BY case_id) TO '/evidence/patch07_real_actual.csv' CSV HEADER

COMMIT;
