BEGIN;
CREATE TEMP TABLE patch04_legacy_actual AS
WITH RECURSIVE t(i,v) AS (
  SELECT 1,ARRAY[17,29,43,71,101]::numeric[]
  UNION ALL
  SELECT i+1,pastafari_sql_tamil.stone_legacy_handler(i+1,v) FROM t WHERE i<46
)
SELECT i,v AS actual FROM t;

CREATE TEMP TABLE patch04_results AS
SELECT e.i,e.legacy,e.normative,t.stone_values AS actual
FROM discovery04_expected e
FULL JOIN pastafari_sql_tamil.stone_table_through_legacy_builder() t ON t.stone_index=e.i;

SELECT i,actual,normative,actual=normative AS normative_match
FROM patch04_results ORDER BY i;

SELECT 1/((count(*)=46 AND count(DISTINCT i)=46
 AND bool_and(actual IS NOT NULL AND legacy IS NOT NULL AND normative IS NOT NULL
              AND actual=normative AND cardinality(actual)=5))::integer)
 AS patch04_green_rows_46_of_46
FROM patch04_results;

SELECT 1/((count(*)=230
 AND count(*) FILTER (WHERE actual[k]=normative[k])=230
 AND bool_and(actual[k] IS NOT NULL AND actual[k]=trunc(actual[k])
              AND actual[k] BETWEEN 1 AND 170141183460469231731687303715884105727::numeric))::integer)
 AS patch04_green_fields_230_of_230
FROM patch04_results CROSS JOIN generate_series(1,5) g(k);

SELECT 1/((count(*)=230
 AND count(*) FILTER (WHERE l.actual[k]=e.legacy[k])=230
 AND bool_and(l.actual[k] IS NOT NULL))::integer)
 AS legacy_preserved_230_of_230
FROM patch04_legacy_actual l
JOIN discovery04_expected e USING(i)
CROSS JOIN generate_series(1,5) g(k);

SELECT 1/((count(*)=46
 AND count(*) FILTER (WHERE l.actual<>e.normative)=45
 AND count(*) FILTER (WHERE l.actual=e.normative)=1)::integer)
 AS legacy_red_rows_45_of_46
FROM patch04_legacy_actual l JOIN discovery04_expected e USING(i);

SELECT 1/((count(*)=230
 AND count(*) FILTER (WHERE l.actual[k]<>e.normative[k])=224
 AND count(*) FILTER (WHERE l.actual[k]=e.normative[k])=6)::integer)
 AS legacy_red_fields_224_of_230
FROM patch04_legacy_actual l
JOIN discovery04_expected e USING(i)
CROSS JOIN generate_series(1,5) g(k);

SELECT 1/((count(*)=1 AND bool_and(actual=ARRAY[17,29,43,71,101]::numeric[]))::integer)
 AS seed_control
FROM patch04_results WHERE i=1;

SELECT 1/((count(*)=1 AND bool_and(r.actual=e.normative
 AND l.actual[1]=e.normative[1] AND l.actual[2:5]<>e.normative[2:5]))::integer)
 AS first_transition_control
FROM patch04_results r
JOIN patch04_legacy_actual l USING(i)
JOIN discovery04_expected e USING(i)
WHERE r.i=2;

SELECT 1/((position('stone_legacy_handler' IN pg_get_functiondef(
 'pastafari_sql_tamil.stone_patch(integer,numeric[])'::regprocedure))>0
 AND position('unnest' IN pg_get_functiondef(
 'pastafari_sql_tamil.stone_patch(integer,numeric[])'::regprocedure))>0
 AND position('garbage' IN pg_get_functiondef(
 'pastafari_sql_tamil.stone_patch(integer,numeric[])'::regprocedure))>0
 AND position('cardinality' IN pg_get_functiondef(
 'pastafari_sql_tamil.stone_patch(integer,numeric[])'::regprocedure))>0)::integer)
 AS legacy_call_retained_on_clone;

SELECT 1/((count(*)=1 AND bool_and(l.lanname='sql' AND p.provolatile='i' AND p.proisstrict))::integer)
 AS patch04_sql_immutable_strict
FROM pg_proc p
JOIN pg_namespace n ON n.oid=p.pronamespace
JOIN pg_language l ON l.oid=p.prolang
WHERE n.nspname='pastafari_sql_tamil' AND p.proname='stone_patch';

SELECT 1/((count(*)=(SELECT count(*) FROM patch04_before)
 AND bool_and(CASE
   WHEN proname='stone_table_through_legacy_builder'
     THEN position('stone_patch' IN pg_get_functiondef(oid))>0
   ELSE pg_get_functiondef(oid)=def
 END))::integer)
 AS all_previous_definitions_unchanged
FROM patch04_before;

SELECT 1/((position('stone_patch' IN pg_get_functiondef(
 'pastafari_sql_tamil.stone_table_through_legacy_builder()'::regprocedure))>0
 AND position('stone_legacy_handler' IN pg_get_functiondef(
 'pastafari_sql_tamil.stone_patch(integer,numeric[])'::regprocedure))>0
 AND position('mutate_stones_wrong' IN pg_get_functiondef(
 'pastafari_sql_tamil.stone_legacy_handler(integer,numeric[])'::regprocedure))>0
 AND to_regnamespace('pastafari_sql_tamil_test') IS NULL
 AND (SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
      WHERE n.nspname='pastafari_sql_tamil' AND p.prokind='f')
     =(SELECT count(*)+1 FROM patch04_before)
 AND NOT EXISTS(SELECT 1 FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
                WHERE n.nspname='pastafari_sql_tamil' AND p.proname LIKE 'stone_patch%'
                  AND p.proname<>'stone_patch'))::integer)
 AS patch04_route_scope;

WITH a AS MATERIALIZED (
  SELECT * FROM pastafari_sql_tamil.stone_table_through_legacy_builder()
), b AS MATERIALIZED (
  SELECT * FROM pastafari_sql_tamil.stone_table_through_legacy_builder()
)
SELECT 1/((NOT EXISTS(
  SELECT 1 FROM a FULL JOIN b USING(stone_index)
  WHERE a.stone_index IS NULL OR b.stone_index IS NULL
     OR a.stone_values IS DISTINCT FROM b.stone_values
))::integer) AS repeated_invocation_exact;
COMMIT;
