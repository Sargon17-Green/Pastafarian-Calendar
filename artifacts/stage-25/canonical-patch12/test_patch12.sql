CREATE TEMP TABLE patch12_expected(
 case_id text,queried_id integer,order_at_46_latch integer[],
 expected_next_id integer,legacy_next_id integer,
 PRIMARY KEY(case_id,queried_id));
\copy patch12_expected FROM '/evidence/patch12_expected.csv' CSV HEADER

CREATE TEMP TABLE patch12_actual AS
SELECT d.case_id,d.queried_id,x.selected_next_id,x.legacy_next_id,x.order_context
FROM discovery12_actual d
CROSS JOIN LATERAL pastafari_sql_tamil.next_bowl_query_patch12(
 d.order_context,d.queried_id) x;

SELECT 1/((count(*)=24 AND count(DISTINCT (case_id,queried_id))=24
 AND bool_and(a.selected_next_id=e.expected_next_id
 AND a.legacy_next_id=e.legacy_next_id
 AND a.order_context=e.order_at_46_latch))::integer)
 AS patch12_candidate_24_queries
FROM patch12_actual a JOIN patch12_expected e USING(case_id,queried_id);

SELECT 1/((count(*) FILTER (WHERE a.selected_next_id=e.expected_next_id)=24
 AND count(*) FILTER (WHERE a.selected_next_id<>e.expected_next_id)=0)::integer)
 AS patch12_selected_successor_24_of_24
FROM patch12_actual a JOIN patch12_expected e USING(case_id,queried_id);

SELECT 1/((count(*) FILTER (WHERE a.legacy_next_id=e.expected_next_id)=5
 AND count(*) FILTER (WHERE a.legacy_next_id<>e.expected_next_id)=19)::integer)
 AS patch12_legacy_mismatch_19_of_24
FROM patch12_actual a JOIN patch12_expected e USING(case_id,queried_id);

SELECT 1/((count(*) FILTER (WHERE a.legacy_next_id=e.expected_next_id)=5)::integer)
 AS patch12_legacy_match_5_of_24
FROM patch12_actual a JOIN patch12_expected e USING(case_id,queried_id);

SELECT 1/((NOT EXISTS(SELECT 1 FROM patch12_before b LEFT JOIN pg_proc p ON p.oid=b.oid
 WHERE p.oid IS NULL OR pg_get_functiondef(p.oid) IS DISTINCT FROM b.definition))::integer)
 AS patch12_previous_definitions_unchanged;

SELECT 1/((count(*)=1 AND bool_and(p.provolatile='i' AND p.proisstrict AND l.lanname='sql'))::integer)
 AS patch12_single_immutable_strict_function
FROM pg_proc p
JOIN pg_namespace n ON n.oid=p.pronamespace
JOIN pg_language l ON l.oid=p.prolang
LEFT JOIN patch12_before b ON b.oid=p.oid
WHERE n.nspname='pastafari_sql_tamil' AND p.prokind='f' AND b.oid IS NULL;

SELECT 1/((NOT EXISTS(
 SELECT 1 FROM pastafari_sql_tamil.next_bowl_query_patch12(
  ARRAY[1,2,3,4,5]::integer[],1))
 AND NOT EXISTS(
 SELECT 1 FROM pastafari_sql_tamil.next_bowl_query_patch12(
  ARRAY[1,2,3,4,5,NULL]::integer[],1))
 AND NOT EXISTS(
 SELECT 1 FROM pastafari_sql_tamil.next_bowl_query_patch12(
  ARRAY[1,2,2,4,5,6]::integer[],1))
 AND NOT EXISTS(
 SELECT 1 FROM pastafari_sql_tamil.next_bowl_query_patch12(
  array_fill(1,ARRAY[6],ARRAY[0]),1))
 AND NOT EXISTS(
 SELECT 1 FROM pastafari_sql_tamil.next_bowl_query_patch12(NULL::integer[],1))
 AND NOT EXISTS(
 SELECT 1 FROM pastafari_sql_tamil.next_bowl_query_patch12(
  ARRAY[1,2,3,4,5,6]::integer[],NULL::integer))
 AND (SELECT selected_next_id IS NULL
      FROM pastafari_sql_tamil.next_bowl_query_patch12(
       ARRAY[1,2,3,4,5,6]::integer[],7))
)::integer) AS patch12_invalid_inputs;

SELECT 1/((count(*)=1 AND bool_and(x.selected_next_id=a.selected_next_id
 AND x.legacy_next_id=a.legacy_next_id AND x.order_context=a.order_context))::integer)
 AS patch12_repeat_exact
FROM patch12_actual a
CROSS JOIN LATERAL pastafari_sql_tamil.next_bowl_query_patch12(
 a.order_context,a.queried_id) x
WHERE a.case_id='foundation_equal' AND a.queried_id=1;

SELECT 1/((NOT EXISTS(
 SELECT 1 FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
 WHERE n.nspname='pastafari_sql_tamil' AND p.proname ILIKE '%patch13%'))::integer)
 AS patch12_patch13_absent;

\copy (SELECT * FROM patch12_actual ORDER BY case_id,queried_id) TO '/evidence/patch12_actual.csv' CSV HEADER
