\set ON_ERROR_STOP on
BEGIN;

-- Reuse the Stage10 independent-oracle exports and its four frozen day-pairs.
SELECT 1/((count(*)=4)::integer) AS patch05_four_frozen_cases
FROM discovery05_case_counts;

CREATE TEMP TABLE patch05_outputs AS
WITH outputs AS MATERIALIZED (
    SELECT case_id,counts,
           pastafari_sql_tamil.visible_drops_patch05(counts) AS actual_patch,
           pastafari_sql_tamil.visible_drops_legacy05(counts) AS actual_legacy,
           pastafari_sql_tamil.visible_drops(counts) AS actual_current
    FROM discovery05_case_counts
)
SELECT e.case_id,e.drop_index,e.legacy_value,e.normative_value,
       o.actual_patch[e.drop_index] AS actual_patch,
       array_length(o.actual_patch,1) AS actual_patch_length,
       o.actual_legacy[e.drop_index] AS actual_legacy,
       o.actual_current[e.drop_index] AS actual_current
FROM discovery05_expected e
JOIN outputs o USING(case_id);

CREATE TEMP TABLE patch05_hidden_actual AS
SELECT s.case_id,g.k,s.stored[g.k] AS actual_store,
       pastafari_sql_tamil.hidden_value_patch05(s.stored,g.k) AS actual_hidden,
       pastafari_sql_tamil.prior_value_patch05(
           ARRAY[]::numeric[],s.stored,1-g.k
       ) AS actual_prior,
       pastafari_sql_tamil.hidden_drop(g.k,s.counts) AS production_hidden
FROM (
    SELECT case_id,counts,
           pastafari_sql_tamil.hidden_storage_handler05(counts) AS stored
    FROM discovery05_case_counts
) s
CROSS JOIN generate_series(1,7) AS g(k);

SELECT 1/((count(*)=28 AND count(*) FILTER (WHERE actual_hidden IS NULL)=0
 AND coalesce(bool_and(actual_hidden=normative_value),false))::integer)
 AS patch05_hidden_lookup_28_of_28
FROM patch05_hidden_actual a
JOIN discovery05_hidden_expected e USING(case_id,k);

SELECT 1/((count(*)=28 AND count(*) FILTER (WHERE actual_prior IS NULL)=0
 AND coalesce(bool_and(actual_prior=normative_value),false))::integer)
 AS patch05_prior_history_28_of_28
FROM patch05_hidden_actual a
JOIN discovery05_hidden_expected e USING(case_id,k);

SELECT 1/((count(*)=28 AND count(*) FILTER (WHERE production_hidden IS NULL)=0
 AND coalesce(bool_and(production_hidden=normative_value),false))::integer)
 AS patch05_production_hidden_control_28_of_28
FROM patch05_hidden_actual a
JOIN discovery05_hidden_expected e USING(case_id,k);

-- The Stage10 store and legacy lookup remain exactly as observed: 24/28 hidden RED.
SELECT 1/((count(*)=28 AND count(*) FILTER (WHERE actual_store IS NULL)=0
 AND count(*) FILTER (WHERE actual_store<>normative_value)=24
 AND coalesce(bool_and(actual_store=legacy_store_value),false)
 AND coalesce(bool_and(actual_store=expected_reversed_value),false))::integer)
 AS patch05_hidden_legacy_red_24_of_28
FROM patch05_hidden_actual a
JOIN discovery05_hidden_expected e USING(case_id,k);

SELECT 1/((count(*)=184 AND count(DISTINCT case_id)=4
 AND count(DISTINCT drop_index)=46
 AND count(*) FILTER (WHERE actual_patch IS NULL)=0
 AND coalesce(bool_and(actual_patch=normative_value),false))::integer)
 AS patch05_corrected_route_184_of_184
FROM patch05_outputs;

SELECT 1/((count(*)=184 AND count(*) FILTER (WHERE actual_legacy IS NULL)=0
 AND coalesce(bool_and(actual_legacy=legacy_value),false))::integer)
 AS patch05_legacy_route_preserved_184_of_184
FROM patch05_outputs;

SELECT 1/((count(*)=184
 AND count(*) FILTER (WHERE actual_legacy<>normative_value)=184)::integer)
 AS patch05_legacy_expected_red_184_of_184
FROM patch05_outputs;

SELECT 1/((count(*)=184 AND count(*) FILTER (WHERE actual_current IS NULL)=0
 AND coalesce(bool_and(actual_current=normative_value),false))::integer)
 AS patch05_current_production_control_184_of_184
FROM patch05_outputs;

-- Positive visible-prefix lookups are byte-for-byte/value-for-value unchanged.
WITH prefix AS MATERIALIZED (
    SELECT ARRAY(SELECT i::numeric FROM generate_series(1,46) AS g(i)) AS visible,
           ARRAY[101,102,103,104,105,106,107]::numeric[] AS hidden
), checks AS (
    SELECT pastafari_sql_tamil.prior_value_patch05(visible,hidden,slot) AS patched,
           pastafari_sql_tamil.prior_value_legacy05(visible,hidden,slot) AS legacy
    FROM prefix CROSS JOIN generate_series(1,46) AS g(slot)
)
SELECT 1/((count(*)=46 AND count(*) FILTER (
    WHERE patched IS NULL OR legacy IS NULL OR patched IS DISTINCT FROM legacy
)=0)::integer)
 AS patch05_positive_prefix_46_of_46
FROM checks;

SELECT 1/((count(*)=184 AND count(*) FILTER (
    WHERE actual_patch_length IS NULL OR actual_patch_length<>46
)=0)::integer)
 AS patch05_output_length_46_of_46
FROM patch05_outputs;

SELECT 1/((count(*)=184 AND count(*) FILTER (
    WHERE actual_patch IS NULL OR actual_patch NOT BETWEEN 1 AND pastafari_sql_tamil.save_modulus()
)=0)::integer)
 AS patch05_output_bounds_184_of_184
FROM patch05_outputs;

WITH a AS MATERIALIZED (
    SELECT case_id,pastafari_sql_tamil.visible_drops_patch05(counts) AS v
    FROM discovery05_case_counts
), b AS MATERIALIZED (
    SELECT case_id,pastafari_sql_tamil.visible_drops_patch05(counts) AS v
    FROM discovery05_case_counts
)
SELECT 1/((NOT EXISTS(
    SELECT 1 FROM a FULL JOIN b USING(case_id)
    WHERE a.case_id IS NULL OR b.case_id IS NULL OR a.v IS DISTINCT FROM b.v
))::integer) AS patch05_repeated_invocation_exact;

SELECT 1/((count(*)=(SELECT count(*) FROM patch05_before)
 AND coalesce(bool_and(def=pg_get_functiondef(oid)),false))::integer)
 AS patch05_previous_definitions_unchanged
FROM patch05_before;

SELECT 1/((count(*)=4 AND coalesce(bool_and(
    l.lanname='sql' AND p.provolatile='i' AND p.proisstrict
),false))::integer)
 AS patch05_sql_immutable_strict
FROM pg_proc p
JOIN pg_namespace n ON n.oid=p.pronamespace
JOIN pg_language l ON l.oid=p.prolang
WHERE n.nspname='pastafari_sql_tamil'
  AND p.proname IN (
    'hidden_value_patch05','prior_value_patch05',
    'one_visible_drop_patch05','visible_drops_patch05'
  );

SELECT 1/(((
    (SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
      WHERE n.nspname='pastafari_sql_tamil' AND p.prokind='f')
      =(SELECT count(*)+4 FROM patch05_before)
    AND to_regnamespace('pastafari_sql_tamil_test') IS NULL
    AND position('8 - p_k' IN pg_get_functiondef(
      'pastafari_sql_tamil.hidden_value_patch05(numeric[],integer)'::regprocedure))>0
    AND position('p_store[p_k]' IN pg_get_functiondef(
      'pastafari_sql_tamil.hidden_value_patch05(numeric[],integer)'::regprocedure))=0
    AND position('hidden_value_patch05' IN pg_get_functiondef(
      'pastafari_sql_tamil.prior_value_patch05(numeric[],numeric[],integer)'::regprocedure))>0
    AND position('prior_value_legacy05' IN pg_get_functiondef(
      'pastafari_sql_tamil.prior_value_patch05(numeric[],numeric[],integer)'::regprocedure))>0
    AND position('prior_value_patch05' IN pg_get_functiondef(
      'pastafari_sql_tamil.one_visible_drop_patch05(integer,pastafari_sql_tamil.work_counts,numeric[],numeric[])'::regprocedure))>0
    AND (
      length(pg_get_functiondef(
        'pastafari_sql_tamil.one_visible_drop_patch05(integer,pastafari_sql_tamil.work_counts,numeric[],numeric[])'::regprocedure))
      - length(replace(pg_get_functiondef(
        'pastafari_sql_tamil.one_visible_drop_patch05(integer,pastafari_sql_tamil.work_counts,numeric[],numeric[])'::regprocedure),
        'prior_value_patch05',''))
    ) / length('prior_value_patch05') = 3
    AND position('hidden AS MATERIALIZED' IN pg_get_functiondef(
      'pastafari_sql_tamil.visible_drops_patch05(pastafari_sql_tamil.work_counts)'::regprocedure))>0
    AND position('hidden_storage_handler05' IN pg_get_functiondef(
      'pastafari_sql_tamil.visible_drops_patch05(pastafari_sql_tamil.work_counts)'::regprocedure))>0
    AND position('one_visible_drop_patch05' IN pg_get_functiondef(
      'pastafari_sql_tamil.visible_drops_patch05(pastafari_sql_tamil.work_counts)'::regprocedure))>0
    AND (
      length(pg_get_functiondef(
        'pastafari_sql_tamil.visible_drops_patch05(pastafari_sql_tamil.work_counts)'::regprocedure))
      - length(replace(pg_get_functiondef(
        'pastafari_sql_tamil.visible_drops_patch05(pastafari_sql_tamil.work_counts)'::regprocedure),
        'hidden_storage_handler05',''))
    ) / length('hidden_storage_handler05') = 1
    AND NOT EXISTS (
      SELECT 1 FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
      WHERE n.nspname='pastafari_sql_tamil'
        AND p.proname IN ('hidden_value_patch05','prior_value_patch05',
          'one_visible_drop_patch05','visible_drops_patch05')
        AND position('pastafari_sql_tamil_test' IN pg_get_functiondef(p.oid))>0
    )
)::integer)) AS patch05_route_scope;

SELECT 1/(( 
    pastafari_sql_tamil.hidden_value_patch05(ARRAY[1,2,3,4,5,6]::numeric[],1) IS NULL
    AND pastafari_sql_tamil.hidden_value_patch05(ARRAY[1,2,3,4,5,6,7]::numeric[],0) IS NULL
    AND pastafari_sql_tamil.hidden_value_patch05(ARRAY[1,2,3,4,5,6,7]::numeric[],8) IS NULL
    AND pastafari_sql_tamil.prior_value_patch05(
        ARRAY[1,2]::numeric[],ARRAY[1,2,3,4,5,6,7]::numeric[],-7
    ) IS NULL
    AND pastafari_sql_tamil.prior_value_patch05(
        ARRAY[1,2]::numeric[],ARRAY[1,2,3,4,5,6,7]::numeric[],47
    ) IS NULL
    AND pastafari_sql_tamil.one_visible_drop_patch05(
        0,pastafari_sql_tamil.work_counts(0,0),ARRAY[]::numeric[],
        ARRAY[1,2,3,4,5,6,7]::numeric[]
    ) IS NULL
    AND pastafari_sql_tamil.one_visible_drop_patch05(
        47,pastafari_sql_tamil.work_counts(0,0),ARRAY[]::numeric[],
        ARRAY[1,2,3,4,5,6,7]::numeric[]
    ) IS NULL
    AND pastafari_sql_tamil.one_visible_drop_patch05(
        2,pastafari_sql_tamil.work_counts(0,0),ARRAY[]::numeric[],
        ARRAY[1,2,3,4,5,6,7]::numeric[]
    ) IS NULL
    AND pastafari_sql_tamil.one_visible_drop_patch05(
        1,pastafari_sql_tamil.work_counts(0,0),ARRAY[]::numeric[],
        ARRAY[1,2,3,4,5,6]::numeric[]
    ) IS NULL
    AND pastafari_sql_tamil.visible_drops_patch05(
        NULL::pastafari_sql_tamil.work_counts
    ) IS NULL
    AND pastafari_sql_tamil.hidden_value_patch05(NULL::numeric[],1) IS NULL
    AND pastafari_sql_tamil.prior_value_patch05(
        NULL::numeric[],ARRAY[1,2,3,4,5,6,7]::numeric[],0
    ) IS NULL
)::integer) AS patch05_invalid_domains;

COMMIT;
