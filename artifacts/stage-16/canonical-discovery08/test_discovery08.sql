\set ON_ERROR_STOP on
BEGIN;

CREATE TEMP TABLE discovery08_rank_expected(
    raw_value numeric PRIMARY KEY,
    normative integer[] NOT NULL,
    legacy_expected integer[]
);
\copy discovery08_rank_expected FROM '/evidence/discovery08_rank_expected.csv' CSV HEADER

CREATE TEMP TABLE discovery08_real_expected(
    case_id text NOT NULL,
    drop_index integer NOT NULL,
    raw_value numeric NOT NULL,
    normative integer[] NOT NULL,
    legacy_expected integer[],
    PRIMARY KEY(case_id,drop_index)
);
\copy discovery08_real_expected FROM '/evidence/discovery08_real_expected.csv' CSV HEADER

CREATE TEMP TABLE discovery08_edge_expected(
    raw_value numeric PRIMARY KEY,
    normative integer[] NOT NULL,
    legacy_expected integer[]
);
\copy discovery08_edge_expected FROM '/evidence/discovery08_edge_expected.csv' CSV HEADER

CREATE TEMP TABLE discovery08_rank_actual AS
SELECT e.raw_value,e.normative,e.legacy_expected,
       pastafari_sql_tamil.legacy_bowl_order_from_drop_discovery08(e.raw_value) AS actual
FROM discovery08_rank_expected e;

SELECT 1/((count(*)=720
    AND count(DISTINCT raw_value)=720
    AND bool_and(actual IS NOT DISTINCT FROM legacy_expected)
    AND bool_and(actual IS DISTINCT FROM normative)
    AND count(*) FILTER (WHERE actual IS NULL)=1
)::integer) AS discovery08_rank_expected_red_720_of_720
FROM discovery08_rank_actual;

CREATE TEMP TABLE discovery08_real_actual AS
SELECT e.case_id,e.drop_index,e.raw_value,e.normative,e.legacy_expected,
       d.normative_value AS prior_normative_drop,
       pastafari_sql_tamil.legacy_bowl_order_from_drop_discovery08(e.raw_value) AS actual
FROM discovery08_real_expected e
JOIN discovery05_expected d USING(case_id,drop_index);

SELECT 1/((count(*)=184
    AND count(DISTINCT case_id)=4
    AND count(DISTINCT drop_index)=46
    AND bool_and(raw_value IS NOT DISTINCT FROM prior_normative_drop)
    AND bool_and(actual IS NOT DISTINCT FROM legacy_expected)
    AND bool_and(actual IS DISTINCT FROM normative)
)::integer) AS discovery08_real_expected_red_184_of_184
FROM discovery08_real_actual;

CREATE TEMP TABLE discovery08_edge_actual AS
SELECT e.raw_value,e.normative,e.legacy_expected,
       pastafari_sql_tamil.legacy_bowl_order_from_drop_discovery08(e.raw_value) AS actual
FROM discovery08_edge_expected e;

SELECT 1/((count(*)=6
    AND bool_and(actual IS NULL)
    AND bool_and(legacy_expected IS NULL)
    AND bool_and(normative IS NOT NULL)
)::integer) AS discovery08_edge_expected_red_6_of_6
FROM discovery08_edge_actual;

SELECT 1/(( 
    pastafari_sql_tamil.legacy_permutation_unrank0_discovery08(0)=ARRAY[1,2,3,4,5,6]::integer[]
    AND pastafari_sql_tamil.legacy_permutation_unrank0_discovery08(719)=ARRAY[6,5,4,3,2,1]::integer[]
    AND pastafari_sql_tamil.legacy_permutation_unrank0_discovery08(720) IS NULL
    AND pastafari_sql_tamil.legacy_permutation_unrank0_discovery08(721) IS NULL
    AND pastafari_sql_tamil.legacy_permutation_unrank0_discovery08(-1) IS NULL
    AND pastafari_sql_tamil.legacy_permutation_unrank0_discovery08(1.5) IS NULL
    AND pastafari_sql_tamil.legacy_permutation_unrank0_discovery08(NULL::numeric) IS NULL
    AND pastafari_sql_tamil.legacy_bowl_order_from_drop_discovery08(NULL::numeric) IS NULL
)::integer) AS discovery08_boundaries;

SELECT 1/((count(*)=(SELECT count(*) FROM discovery08_before)
    AND bool_and(definition=pg_get_functiondef(oid))
)::integer) AS discovery08_previous_definitions_unchanged
FROM discovery08_before;

SELECT 1/((count(*)=2
    AND bool_and(p.proname IN (
        'legacy_permutation_unrank0_discovery08',
        'legacy_bowl_order_from_drop_discovery08'
    ))
)::integer) AS discovery08_new_functions_2
FROM pg_proc p
JOIN pg_namespace n ON n.oid=p.pronamespace
WHERE n.nspname='pastafari_sql_tamil'
  AND p.prokind='f'
  AND NOT EXISTS (SELECT 1 FROM discovery08_before b WHERE b.oid=p.oid);

SELECT 1/((count(*)=2
    AND bool_and(p.provolatile='i' AND p.proisstrict AND l.lanname='sql')
)::integer) AS discovery08_sql_immutable_strict
FROM pg_proc p
JOIN pg_namespace n ON n.oid=p.pronamespace
JOIN pg_language l ON l.oid=p.prolang
WHERE n.nspname='pastafari_sql_tamil'
  AND p.proname IN (
      'legacy_permutation_unrank0_discovery08',
      'legacy_bowl_order_from_drop_discovery08'
  );

SELECT 1/(( 
    position(
      'legacy_permutation_unrank0_discovery08'
      IN pg_get_functiondef(
        'pastafari_sql_tamil.legacy_bowl_order_from_drop_discovery08(numeric)'::regprocedure
      )
    )>0
    AND position(
      'pastafari_sql_tamil_test'
      IN pg_get_functiondef(
        'pastafari_sql_tamil.legacy_bowl_order_from_drop_discovery08(numeric)'::regprocedure
      )
    )=0
    AND position(
      'regular_mod'
      IN pg_get_functiondef(
        'pastafari_sql_tamil.legacy_bowl_order_from_drop_discovery08(numeric)'::regprocedure
      )
    )=0
    AND position(
      'bowl_order_from_drop('
      IN pg_get_functiondef(
        'pastafari_sql_tamil.legacy_bowl_order_from_drop_discovery08(numeric)'::regprocedure
      )
    )=0
)::integer) AS discovery08_route_scope;

\copy (SELECT * FROM discovery08_rank_actual ORDER BY raw_value) TO '/evidence/discovery08_rank_actual.csv' CSV HEADER
\copy (SELECT * FROM discovery08_real_actual ORDER BY case_id,drop_index) TO '/evidence/discovery08_real_actual.csv' CSV HEADER
\copy (SELECT * FROM discovery08_edge_actual ORDER BY raw_value) TO '/evidence/discovery08_edge_actual.csv' CSV HEADER

COMMIT;
