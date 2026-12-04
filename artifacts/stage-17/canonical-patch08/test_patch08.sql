\set ON_ERROR_STOP on
BEGIN;

CREATE TEMP TABLE patch08_rank_expected(
    raw_value numeric PRIMARY KEY,
    normative integer[] NOT NULL,
    stage16_legacy_expected integer[]
);
\copy patch08_rank_expected FROM '/evidence/patch08_rank_expected.csv' CSV HEADER

CREATE TEMP TABLE patch08_real_expected(
    case_id text NOT NULL,
    drop_index integer NOT NULL,
    raw_value numeric NOT NULL,
    normative integer[] NOT NULL,
    stage16_legacy_expected integer[],
    PRIMARY KEY(case_id,drop_index)
);
\copy patch08_real_expected FROM '/evidence/patch08_real_expected.csv' CSV HEADER

CREATE TEMP TABLE patch08_edge_expected(
    raw_value numeric PRIMARY KEY,
    normative integer[] NOT NULL,
    stage16_legacy_expected integer[]
);
\copy patch08_edge_expected FROM '/evidence/patch08_edge_expected.csv' CSV HEADER

CREATE TEMP TABLE patch08_rank_actual AS
SELECT e.raw_value,e.normative,e.stage16_legacy_expected,
       s.actual AS stage16_legacy_actual,
       pastafari_sql_tamil.order_patch_from_value_patch08(e.raw_value) AS actual
FROM patch08_rank_expected e
JOIN discovery08_rank_actual s USING(raw_value);

SELECT 1/((count(*)=720
    AND count(DISTINCT raw_value)=720
    AND bool_and(actual IS NOT DISTINCT FROM normative)
    AND bool_and(stage16_legacy_actual IS NOT DISTINCT FROM stage16_legacy_expected)
    AND bool_and(actual IS DISTINCT FROM stage16_legacy_actual)
    AND count(*) FILTER (WHERE actual IS NULL)=0
)::integer) AS patch08_rank_expected_green_720_of_720
FROM patch08_rank_actual;

CREATE TEMP TABLE patch08_real_actual AS
SELECT e.case_id,e.drop_index,e.raw_value,e.normative,e.stage16_legacy_expected,
       d.normative_value AS prior_normative_drop,
       s.raw_value AS stage16_legacy_raw,
       s.actual AS stage16_legacy_actual,
       pastafari_sql_tamil.order_patch_from_value_patch08(e.raw_value) AS actual
FROM patch08_real_expected e
JOIN discovery05_expected d USING(case_id,drop_index)
JOIN discovery08_real_actual s USING(case_id,drop_index);

SELECT 1/((count(*)=184
    AND count(DISTINCT case_id)=4
    AND count(DISTINCT drop_index)=46
    AND bool_and(raw_value IS NOT DISTINCT FROM prior_normative_drop)
    AND bool_and(raw_value IS NOT DISTINCT FROM stage16_legacy_raw)
    AND bool_and(actual IS NOT DISTINCT FROM normative)
    AND bool_and(stage16_legacy_actual IS NOT DISTINCT FROM stage16_legacy_expected)
    AND bool_and(actual IS DISTINCT FROM stage16_legacy_actual)
    AND count(*) FILTER (WHERE actual IS NULL)=0
)::integer) AS patch08_real_expected_green_184_of_184
FROM patch08_real_actual;

CREATE TEMP TABLE patch08_edge_actual AS
SELECT e.raw_value,e.normative,e.stage16_legacy_expected,
       s.actual AS stage16_legacy_actual,
       pastafari_sql_tamil.order_patch_from_value_patch08(e.raw_value) AS actual
FROM patch08_edge_expected e
JOIN discovery08_edge_actual s USING(raw_value);

SELECT 1/((count(*)=6
    AND bool_and(actual IS NOT DISTINCT FROM normative)
    AND bool_and(stage16_legacy_actual IS NOT DISTINCT FROM stage16_legacy_expected)
    AND bool_and(actual IS DISTINCT FROM stage16_legacy_actual)
    AND count(*) FILTER (WHERE actual IS NULL)=0
)::integer) AS patch08_edge_expected_green_6_of_6
FROM patch08_edge_actual;

SELECT 1/(( 
    pastafari_sql_tamil.order_patch_from_value_patch08(1)=ARRAY[1,2,3,4,5,6]::integer[]
    AND pastafari_sql_tamil.order_patch_from_value_patch08(720)=ARRAY[6,5,4,3,2,1]::integer[]
    AND pastafari_sql_tamil.order_patch_from_value_patch08(721)=ARRAY[1,2,3,4,5,6]::integer[]
    AND pastafari_sql_tamil.order_patch_from_value_patch08(0)=ARRAY[6,5,4,3,2,1]::integer[]
    AND pastafari_sql_tamil.order_patch_from_value_patch08(1.5) IS NULL
    AND pastafari_sql_tamil.order_patch_from_value_patch08(NULL::numeric) IS NULL
)::integer) AS patch08_boundaries;

SELECT 1/((count(*)=(SELECT count(*) FROM patch08_before)
    AND bool_and(definition=pg_get_functiondef(oid))
)::integer) AS patch08_previous_definitions_unchanged
FROM patch08_before;

SELECT 1/((count(*)=1
    AND bool_and(p.proname='order_patch_from_value_patch08')
)::integer) AS patch08_new_functions_1
FROM pg_proc p
JOIN pg_namespace n ON n.oid=p.pronamespace
WHERE n.nspname='pastafari_sql_tamil'
  AND p.prokind='f'
  AND NOT EXISTS (SELECT 1 FROM patch08_before b WHERE b.oid=p.oid);

SELECT 1/((count(*)=1
    AND bool_and(p.provolatile='i' AND p.proisstrict AND l.lanname='sql')
)::integer) AS patch08_sql_immutable_strict
FROM pg_proc p
JOIN pg_namespace n ON n.oid=p.pronamespace
JOIN pg_language l ON l.oid=p.prolang
WHERE n.nspname='pastafari_sql_tamil'
  AND p.proname='order_patch_from_value_patch08';

SELECT 1/(( 
    position('pastafari_sql_tamil.regular_mod' IN pg_get_functiondef(
      'pastafari_sql_tamil.order_patch_from_value_patch08(numeric)'::regprocedure
    ))>0
    AND position('p_drop - 1' IN pg_get_functiondef(
      'pastafari_sql_tamil.order_patch_from_value_patch08(numeric)'::regprocedure
    ))>0
    AND position('+ 1 AS order_number' IN pg_get_functiondef(
      'pastafari_sql_tamil.order_patch_from_value_patch08(numeric)'::regprocedure
    ))>0
    AND position('one_based' IN pg_get_functiondef(
      'pastafari_sql_tamil.order_patch_from_value_patch08(numeric)'::regprocedure
    ))>0
    AND position('legacy_rank0' IN pg_get_functiondef(
      'pastafari_sql_tamil.order_patch_from_value_patch08(numeric)'::regprocedure
    ))>0
    AND position('order_number - 1' IN pg_get_functiondef(
      'pastafari_sql_tamil.order_patch_from_value_patch08(numeric)'::regprocedure
    ))>0
    AND position('legacy_permutation_unrank0_discovery08' IN pg_get_functiondef(
      'pastafari_sql_tamil.order_patch_from_value_patch08(numeric)'::regprocedure
    ))>0
    AND position('pastafari_sql_tamil_test' IN pg_get_functiondef(
      'pastafari_sql_tamil.order_patch_from_value_patch08(numeric)'::regprocedure
    ))=0
    AND position('bowl_order_from_drop(' IN pg_get_functiondef(
      'pastafari_sql_tamil.order_patch_from_value_patch08(numeric)'::regprocedure
    ))=0
)::integer) AS patch08_chain_explicit;

SELECT 1/(( 
    bool_and(stage16_legacy_actual IS NOT DISTINCT FROM stage16_legacy_expected)
    AND bool_and(actual IS DISTINCT FROM stage16_legacy_actual)
)::integer) AS patch08_legacy_red_preserved
FROM (
    SELECT stage16_legacy_actual,stage16_legacy_expected,actual FROM patch08_rank_actual
    UNION ALL
    SELECT stage16_legacy_actual,stage16_legacy_expected,actual FROM patch08_real_actual
    UNION ALL
    SELECT stage16_legacy_actual,stage16_legacy_expected,actual FROM patch08_edge_actual
) all_rows;

\copy (SELECT * FROM patch08_rank_actual ORDER BY raw_value) TO '/evidence/patch08_rank_actual.csv' CSV HEADER
\copy (SELECT * FROM patch08_real_actual ORDER BY case_id,drop_index) TO '/evidence/patch08_real_actual.csv' CSV HEADER
\copy (SELECT * FROM patch08_edge_actual ORDER BY raw_value) TO '/evidence/patch08_edge_actual.csv' CSV HEADER

COMMIT;
