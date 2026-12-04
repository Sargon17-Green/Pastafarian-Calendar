\set ON_ERROR_STOP on
BEGIN;

-- Import the independently generated 138-row index oracle.
CREATE TEMP TABLE discovery06_index_expected(
    i integer NOT NULL,
    back integer NOT NULL,
    slot integer NOT NULL,
    legacy_expected numeric,
    corrected_expected numeric,
    PRIMARY KEY(i,back)
);
\copy discovery06_index_expected FROM '/evidence/discovery06_index_expected.csv' CSV HEADER

CREATE TEMP TABLE discovery06_index_actual AS
SELECT
    e.i,e.back,e.slot,e.legacy_expected,e.corrected_expected,
    pastafari_sql_tamil.legacy_prior_discovery06(
        f.visible_prefix,e.i,e.back
    ) AS actual_legacy,
    pastafari_sql_tamil.prior_value_patch05(
        f.visible_prefix,f.hidden_reversed,e.slot
    ) AS actual_stage11_corrected
FROM discovery06_index_expected e
CROSS JOIN discovery06_index_fixture f;

SELECT 1/((count(*)=138
    AND count(DISTINCT (i,back))=138
    AND count(*) FILTER (WHERE actual_legacy IS NULL)=11
    AND count(*) FILTER (WHERE actual_legacy IS NOT NULL)=127
    AND coalesce(bool_and(
        actual_legacy IS NOT DISTINCT FROM legacy_expected
    ),false)
)::integer) AS discovery06_legacy_index_11_null_127_visible
FROM discovery06_index_actual;

SELECT 1/((count(*)=138
    AND count(*) FILTER (WHERE actual_stage11_corrected IS NULL)=0
    AND coalesce(bool_and(
        actual_stage11_corrected IS NOT DISTINCT FROM corrected_expected
    ),false)
)::integer) AS discovery06_stage11_corrected_index_138_of_138
FROM discovery06_index_actual;

SELECT 1/((count(*) FILTER (WHERE slot>=1)=127
    AND count(*) FILTER (WHERE slot>=1 AND
        actual_legacy IS DISTINCT FROM actual_stage11_corrected)=0
)::integer) AS discovery06_positive_history_unchanged_127_of_127
FROM discovery06_index_actual;

SELECT 1/((count(*) FILTER (WHERE slot<=0)=11
    AND count(*) FILTER (WHERE slot<=0 AND
        actual_stage11_corrected IS DISTINCT FROM corrected_expected)=0
    AND count(DISTINCT corrected_expected) FILTER (WHERE slot<=0)=7
)::integer) AS discovery06_hidden_control_distinct_11_of_11
FROM discovery06_index_actual;

\copy (SELECT i,back,slot,legacy_expected,actual_legacy,corrected_expected,actual_stage11_corrected FROM discovery06_index_actual ORDER BY i,back) TO '/evidence/discovery06_index_actual.csv' CSV HEADER

-- The independent fixture itself must be non-null, one-based, and distinct.
SELECT 1/((cardinality(visible_prefix)=46
    AND (SELECT count(DISTINCT v) FROM unnest(visible_prefix) AS u(v))=46
    AND cardinality(hidden_reversed)=7
    AND cardinality(hidden_logical)=7
    AND (SELECT count(DISTINCT v) FROM unnest(hidden_reversed) AS u(v))=7
    AND (SELECT count(DISTINCT v) FROM unnest(hidden_logical) AS u(v))=7
)::integer) AS discovery06_index_fixture_distinct
FROM discovery06_index_fixture;
-- Canonical raw-index boundary and out-of-domain behavior, separately from
-- the real route's i=1..46 and back={1,3,7} domain.
SELECT 1/((pastafari_sql_tamil.legacy_prior_discovery06(visible_prefix,1,1) IS NULL
    AND pastafari_sql_tamil.legacy_prior_discovery06(visible_prefix,1,7) IS NULL
    AND pastafari_sql_tamil.legacy_prior_discovery06(visible_prefix,1,8) IS NULL
    AND pastafari_sql_tamil.legacy_prior_discovery06(visible_prefix,0,1) IS NULL
    AND pastafari_sql_tamil.legacy_prior_discovery06(visible_prefix,48,1) IS NULL
    AND pastafari_sql_tamil.legacy_prior_discovery06(visible_prefix,NULL::integer,1) IS NULL
    AND pastafari_sql_tamil.legacy_prior_discovery06(visible_prefix,1,NULL::integer) IS NULL
    AND pastafari_sql_tamil.legacy_prior_discovery06(NULL::numeric[],1,1) IS NULL
)::integer) AS discovery06_legacy_index_boundaries
FROM discovery06_index_fixture;

-- Run the historical legacy route, accepted Stage11 control, and current
-- production control on the four frozen Stage10 day-pairs (184 rows).
CREATE TEMP TABLE discovery06_outputs AS
WITH outputs AS MATERIALIZED (
    SELECT case_id,counts,
           pastafari_sql_tamil.visible_drops_discovery06(counts) AS actual_legacy,
           pastafari_sql_tamil.visible_drops_patch05(counts) AS actual_stage11,
           pastafari_sql_tamil.visible_drops(counts) AS actual_current
    FROM discovery05_case_counts
)
SELECT
    e.case_id,e.drop_index,e.legacy_value,e.normative_value,
    o.actual_legacy[e.drop_index] AS actual_legacy,
    o.actual_stage11[e.drop_index] AS actual_stage11,
    o.actual_current[e.drop_index] AS actual_current,
    cardinality(o.actual_legacy) AS legacy_array_length
FROM discovery05_expected e
JOIN outputs o USING(case_id);

SELECT 1/((count(*)=184
    AND count(DISTINCT case_id)=4
    AND count(DISTINCT drop_index)=46
    AND count(*) FILTER (WHERE actual_legacy IS NULL)=184
    AND count(*) FILTER (WHERE actual_legacy IS NOT NULL)=0
    AND count(*) FILTER (WHERE legacy_array_length=46)=184
    AND count(*) FILTER (WHERE normative_value IS NULL)=0
)::integer) AS discovery06_legacy_history_expected_red_184_null_of_184
FROM discovery06_outputs;

SELECT 1/((count(*)=184
    AND count(*) FILTER (WHERE actual_stage11 IS NULL)=0
    AND coalesce(bool_and(actual_stage11=normative_value),false)
)::integer) AS discovery06_stage11_corrected_control_184_of_184
FROM discovery06_outputs;

SELECT 1/((count(*)=184
    AND count(*) FILTER (WHERE actual_current IS NULL)=0
    AND coalesce(bool_and(actual_current=normative_value),false)
)::integer) AS discovery06_current_production_control_184_of_184
FROM discovery06_outputs;

\copy (SELECT case_id,drop_index,legacy_value,normative_value,actual_legacy,actual_stage11,actual_current,legacy_array_length FROM discovery06_outputs ORDER BY case_id,drop_index) TO '/evidence/discovery06_visible_outputs.csv' CSV HEADER
\copy (SELECT case_id,count(*) AS row_count, count(*) FILTER (WHERE actual_legacy IS NULL) AS legacy_nulls, count(*) FILTER (WHERE actual_stage11=normative_value) AS stage11_normative_matches FROM discovery06_outputs GROUP BY case_id ORDER BY case_id) TO '/evidence/discovery06_case_summary.csv' CSV HEADER

-- Invalid route domains must return NULL rather than invent a value.
SELECT 1/(((
    SELECT pastafari_sql_tamil.one_visible_drop_discovery06(
        0,counts,ARRAY[]::numeric[]
    ) IS NULL
    AND pastafari_sql_tamil.one_visible_drop_discovery06(
        47,counts,ARRAY(SELECT i::numeric FROM generate_series(1,46) AS g(i))
    ) IS NULL
    AND pastafari_sql_tamil.one_visible_drop_discovery06(
        2,counts,ARRAY[]::numeric[]
    ) IS NULL
    AND pastafari_sql_tamil.visible_drops_discovery06(
        NULL::pastafari_sql_tamil.work_counts
    ) IS NULL
    FROM discovery05_case_counts ORDER BY case_id LIMIT 1
)::integer)) AS discovery06_invalid_route_domains;

WITH a AS MATERIALIZED (
    SELECT case_id,
           pastafari_sql_tamil.visible_drops_discovery06(counts) AS v
    FROM discovery05_case_counts
), b AS MATERIALIZED (
    SELECT case_id,
           pastafari_sql_tamil.visible_drops_discovery06(counts) AS v
    FROM discovery05_case_counts
)
SELECT 1/((NOT EXISTS(
    SELECT 1 FROM a FULL JOIN b USING(case_id)
    WHERE a.case_id IS NULL OR b.case_id IS NULL OR a.v IS DISTINCT FROM b.v
))::integer) AS discovery06_repeated_invocation_exact;

SELECT 1/((count(*)=3
    AND coalesce(bool_and(
        l.lanname='sql' AND p.provolatile='i' AND p.proisstrict
    ),false)
)::integer) AS discovery06_sql_immutable_strict
FROM pg_proc p
JOIN pg_namespace n ON n.oid=p.pronamespace
JOIN pg_language l ON l.oid=p.prolang
WHERE n.nspname='pastafari_sql_tamil'
  AND p.proname IN (
    'legacy_prior_discovery06',
    'one_visible_drop_discovery06',
    'visible_drops_discovery06'
  );

SELECT 1/(((
    (SELECT count(*) FROM pg_proc p
     JOIN pg_namespace n ON n.oid=p.pronamespace
     WHERE n.nspname='pastafari_sql_tamil' AND p.prokind='f')
      =(SELECT count(*)+3 FROM discovery06_before)
    AND (SELECT count(*) FROM pg_proc p
         JOIN pg_namespace n ON n.oid=p.pronamespace
         WHERE n.nspname='pastafari_sql_tamil'
           AND p.proname IN (
             'legacy_prior_discovery06',
             'one_visible_drop_discovery06',
             'visible_drops_discovery06'
           ))=3
    AND to_regnamespace('pastafari_sql_tamil_test') IS NULL
    AND position('p_visible[p_i - p_back]' IN pg_get_functiondef(
      'pastafari_sql_tamil.legacy_prior_discovery06(numeric[],integer,integer)'::regprocedure))>0
    AND position('hidden' IN pg_get_functiondef(
      'pastafari_sql_tamil.legacy_prior_discovery06(numeric[],integer,integer)'::regprocedure))=0
    AND (
      length(pg_get_functiondef(
        'pastafari_sql_tamil.one_visible_drop_discovery06(integer,pastafari_sql_tamil.work_counts,numeric[])'::regprocedure))
      - length(replace(pg_get_functiondef(
        'pastafari_sql_tamil.one_visible_drop_discovery06(integer,pastafari_sql_tamil.work_counts,numeric[])'::regprocedure),
        'legacy_prior_discovery06',''))
    ) / length('legacy_prior_discovery06') = 3
    AND position('prior_value_patch05' IN pg_get_functiondef(
      'pastafari_sql_tamil.one_visible_drop_discovery06(integer,pastafari_sql_tamil.work_counts,numeric[])'::regprocedure))=0
    AND position('hidden_value_patch05' IN pg_get_functiondef(
      'pastafari_sql_tamil.one_visible_drop_discovery06(integer,pastafari_sql_tamil.work_counts,numeric[])'::regprocedure))=0
    AND position('one_visible_drop_discovery06' IN pg_get_functiondef(
      'pastafari_sql_tamil.visible_drops_discovery06(pastafari_sql_tamil.work_counts)'::regprocedure))>0
    AND position('visible_drops_patch05' IN pg_get_functiondef(
      'pastafari_sql_tamil.visible_drops_discovery06(pastafari_sql_tamil.work_counts)'::regprocedure))=0
    AND NOT EXISTS (
      SELECT 1 FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
      WHERE n.nspname='pastafari_sql_tamil' AND p.proname LIKE '%patch06%'
    )
)::integer)) AS discovery06_route_scope;

SELECT 1/((count(*)=(SELECT count(*) FROM discovery06_before)
    AND coalesce(bool_and(def=pg_get_functiondef(oid)),false)
)::integer) AS discovery06_previous_definitions_unchanged
FROM discovery06_before;

COMMIT;
