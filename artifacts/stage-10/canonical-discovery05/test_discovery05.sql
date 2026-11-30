\set ON_ERROR_STOP on
BEGIN;

SELECT 1/((pastafari_sql_tamil.save_value(0)=pastafari_sql_tamil.save_modulus()
 AND pastafari_sql_tamil.save_value(pastafari_sql_tamil.save_modulus())=pastafari_sql_tamil.save_modulus()
 AND pastafari_sql_tamil.save_value(1)=1)::integer)
 AS discovery05_patch01_save_restored_3_of_3;

CREATE TEMP TABLE discovery05_expected(
    case_id text NOT NULL,
    drop_index integer NOT NULL,
    legacy_value numeric NOT NULL,
    normative_value numeric NOT NULL,
    PRIMARY KEY(case_id,drop_index)
);
\copy discovery05_expected FROM '/evidence/discovery05_expected.csv' CSV HEADER

CREATE TEMP TABLE discovery05_hidden_expected(
    case_id text NOT NULL,
    k integer NOT NULL,
    legacy_store_value numeric NOT NULL,
    normative_value numeric NOT NULL,
    expected_reversed_value numeric NOT NULL,
    PRIMARY KEY(case_id,k)
);
\copy discovery05_hidden_expected FROM '/evidence/discovery05_hidden_expected.csv' CSV HEADER

CREATE TEMP TABLE discovery05_case_counts AS
SELECT c.case_id,
       pastafari_sql_tamil.work_counts(
           pastafari_sql_tamil.foundation_day()+c.calc_offset,
           pastafari_sql_tamil.foundation_day()+c.target_offset
       ) AS counts
FROM discovery05_case_offsets c;

CREATE TEMP TABLE discovery05_outputs AS
WITH outputs AS MATERIALIZED (
    SELECT case_id,counts,
           pastafari_sql_tamil.visible_drops_legacy05(counts) AS actual_legacy_route,
           pastafari_sql_tamil.visible_drops(counts) AS actual_current_route
    FROM discovery05_case_counts
)
SELECT e.case_id,e.drop_index,e.legacy_value,e.normative_value,
       o.actual_legacy_route[e.drop_index] AS actual_legacy,
       o.actual_current_route[e.drop_index] AS actual_current
FROM discovery05_expected e
JOIN outputs o USING(case_id);

CREATE TEMP TABLE discovery05_hidden_actual AS
SELECT s.case_id,g.k,s.stored[g.k] AS actual_store,
       pastafari_sql_tamil.hidden_drop(g.k,s.counts) AS production_hidden
FROM (
    SELECT case_id,counts,
           pastafari_sql_tamil.hidden_storage_handler05(counts) AS stored
    FROM discovery05_case_counts
) s
CROSS JOIN generate_series(1,7) AS g(k);

SELECT 1/((count(*)=28 AND bool_and(actual_store=legacy_store_value))::integer)
 AS discovery05_hidden_store_reverse_28_of_28
FROM discovery05_hidden_actual a
JOIN discovery05_hidden_expected e USING(case_id,k);

SELECT 1/((count(*)=28 AND bool_and(production_hidden=normative_value))::integer)
 AS discovery05_hidden_production_control_28_of_28
FROM discovery05_hidden_actual a
JOIN discovery05_hidden_expected e USING(case_id,k);

SELECT count(*) FILTER (WHERE actual_store<>normative_value)
 AS discovery05_expected_red_hidden_slots
FROM discovery05_hidden_actual a
JOIN discovery05_hidden_expected e USING(case_id,k);

SELECT 1/((count(*)=28 AND count(*) FILTER (
 WHERE actual_store<>normative_value)>0)::integer)
 AS discovery05_hidden_expected_red_observed
FROM discovery05_hidden_actual a
JOIN discovery05_hidden_expected e USING(case_id,k);

SELECT 1/((count(*)=184 AND bool_and(actual_legacy=legacy_value))::integer)
 AS discovery05_legacy_route_matches_oracle_184_of_184
FROM discovery05_outputs;

SELECT 1/((count(*)=184 AND bool_and(actual_current=normative_value))::integer)
 AS discovery05_current_production_control_184_of_184
FROM discovery05_outputs;

SELECT count(*) FILTER (WHERE actual_legacy<>normative_value)
 AS discovery05_expected_red_rows
FROM discovery05_outputs;

SELECT 1/((count(*)=184 AND count(*) FILTER (
 WHERE actual_legacy<>normative_value)>0)::integer)
 AS discovery05_expected_red_observed
FROM discovery05_outputs;

SELECT case_id,count(*) FILTER (WHERE actual_legacy<>normative_value) AS red_rows
FROM discovery05_outputs
GROUP BY case_id ORDER BY case_id;

SELECT 1/((count(*)=(SELECT count(*) FROM discovery05_before)
 AND bool_and(def=pg_get_functiondef(oid)))::integer)
 AS discovery05_previous_definitions_unchanged
FROM discovery05_before;

SELECT 1/((count(*)=6 AND bool_and(l.lanname='sql'
 AND p.provolatile='i' AND p.proisstrict))::integer)
 AS discovery05_sql_immutable_strict
FROM pg_proc p
JOIN pg_namespace n ON n.oid=p.pronamespace
JOIN pg_language l ON l.oid=p.prolang
WHERE n.nspname='pastafari_sql_tamil'
  AND p.proname IN (
    'hidden_storage_legacy05','hidden_storage_handler05',
    'hidden_value_legacy05','prior_value_legacy05',
    'one_visible_drop_legacy05','visible_drops_legacy05'
  );

SELECT 1/((position('hidden_storage_handler05' IN pg_get_functiondef(
 'pastafari_sql_tamil.visible_drops_legacy05(pastafari_sql_tamil.work_counts)'::regprocedure))>0
 AND position('one_visible_drop_legacy05' IN pg_get_functiondef(
 'pastafari_sql_tamil.visible_drops_legacy05(pastafari_sql_tamil.work_counts)'::regprocedure))>0
 AND position('prior_value_legacy05' IN pg_get_functiondef(
 'pastafari_sql_tamil.one_visible_drop_legacy05(integer,pastafari_sql_tamil.work_counts,numeric[],numeric[])'::regprocedure))>0
 AND position('hidden_value_legacy05' IN pg_get_functiondef(
 'pastafari_sql_tamil.prior_value_legacy05(numeric[],numeric[],integer)'::regprocedure))>0
 AND position('p_store[p_k]' IN pg_get_functiondef(
 'pastafari_sql_tamil.hidden_value_legacy05(numeric[],integer)'::regprocedure))>0
 AND position('8 - p_k' IN pg_get_functiondef(
 'pastafari_sql_tamil.hidden_value_legacy05(numeric[],integer)'::regprocedure))=0
 AND position('8-p_k' IN pg_get_functiondef(
 'pastafari_sql_tamil.hidden_value_legacy05(numeric[],integer)'::regprocedure))=0
 AND to_regnamespace('pastafari_sql_tamil_test') IS NULL
 AND (SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
      WHERE n.nspname='pastafari_sql_tamil' AND p.prokind='f')
     =(SELECT count(*)+6 FROM discovery05_before)
 AND NOT EXISTS(SELECT 1 FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
                WHERE n.nspname='pastafari_sql_tamil' AND p.proname LIKE '%patch05%'))::integer)
 AS discovery05_route_scope;

WITH a AS MATERIALIZED (
    SELECT case_id,pastafari_sql_tamil.visible_drops_legacy05(counts) AS v
    FROM discovery05_case_counts
), b AS MATERIALIZED (
    SELECT case_id,pastafari_sql_tamil.visible_drops_legacy05(counts) AS v
    FROM discovery05_case_counts
)
SELECT 1/((NOT EXISTS(
    SELECT 1 FROM a FULL JOIN b USING(case_id)
    WHERE a.case_id IS NULL OR b.case_id IS NULL OR a.v IS DISTINCT FROM b.v
))::integer) AS discovery05_repeated_invocation_exact;

COMMIT;
