CREATE TEMP TABLE discovery12_expected(
 case_id text,queried_id integer,order_at_46_latch integer[],
 expected_next_id integer,legacy_next_id integer,
 PRIMARY KEY(case_id,queried_id));
\copy discovery12_expected FROM '/evidence/discovery12_expected.csv' CSV HEADER

CREATE TEMP TABLE discovery12_actual AS
SELECT a.case_id,q.queried_id,x.legacy_next_id,x.order_context
FROM patch11_actual a
CROSS JOIN generate_series(1,6) q(queried_id)
CROSS JOIN LATERAL pastafari_sql_tamil.legacy_next_bowl_query_discovery12(
 a.order_at_46_latch,q.queried_id) x;

SELECT 1/((count(*)=24 AND count(DISTINCT (case_id,queried_id))=24
 AND bool_and(a.order_context=e.order_at_46_latch
 AND a.legacy_next_id=e.legacy_next_id))::integer)
 AS discovery12_candidate_24_queries
FROM discovery12_actual a JOIN discovery12_expected e USING(case_id,queried_id);

SELECT 1/((count(*) FILTER (WHERE a.legacy_next_id=e.expected_next_id)=5
 AND count(*) FILTER (WHERE a.legacy_next_id<>e.expected_next_id)=19)::integer)
 AS discovery12_red_19_of_24
FROM discovery12_actual a JOIN discovery12_expected e USING(case_id,queried_id);

SELECT 1/((count(*) FILTER (WHERE a.legacy_next_id=e.expected_next_id)=5)::integer)
 AS discovery12_match_5_of_24
FROM discovery12_actual a JOIN discovery12_expected e USING(case_id,queried_id);

SELECT 1/((count(*)=4 AND bool_and(
 matches=CASE case_id WHEN 'foundation_equal' THEN 3 WHEN 'before_after' THEN 1
 WHEN 'after_before' THEN 1 WHEN 'modulus_gap' THEN 0 END
 AND mismatches=6-matches))::integer)
 AS discovery12_case_counts
FROM (
 SELECT a.case_id,count(*) FILTER (WHERE a.legacy_next_id=e.expected_next_id) AS matches,
        count(*) FILTER (WHERE a.legacy_next_id<>e.expected_next_id) AS mismatches
 FROM discovery12_actual a JOIN discovery12_expected e USING(case_id,queried_id)
 GROUP BY a.case_id
) s;

SELECT 1/((NOT EXISTS(SELECT 1 FROM discovery12_before b LEFT JOIN pg_proc p ON p.oid=b.oid
 WHERE p.oid IS NULL OR pg_get_functiondef(p.oid) IS DISTINCT FROM b.definition))::integer)
 AS discovery12_previous_definitions_unchanged;

SELECT 1/((count(*)=2 AND bool_and(p.provolatile='i' AND p.proisstrict AND l.lanname='sql'))::integer)
 AS discovery12_two_immutable_strict_functions
FROM pg_proc p
JOIN pg_namespace n ON n.oid=p.pronamespace
JOIN pg_language l ON l.oid=p.prolang
LEFT JOIN discovery12_before b ON b.oid=p.oid
WHERE n.nspname='pastafari_sql_tamil' AND p.prokind='f' AND b.oid IS NULL;

SELECT 1/((pastafari_sql_tamil.old_next_bowl_fixed_name_discovery12(6)=1
 AND pastafari_sql_tamil.old_next_bowl_fixed_name_discovery12(1)=2
 AND pastafari_sql_tamil.old_next_bowl_fixed_name_discovery12(0)=1
 AND pastafari_sql_tamil.old_next_bowl_fixed_name_discovery12(7)=8)::integer)
 AS discovery12_legacy_id_edges;

SELECT 1/((count(*)=1 AND bool_and(x.legacy_next_id=a.legacy_next_id
 AND x.order_context=a.order_context))::integer)
 AS discovery12_repeat_exact
FROM discovery12_actual a
CROSS JOIN LATERAL pastafari_sql_tamil.legacy_next_bowl_query_discovery12(
 a.order_context,a.queried_id) x
WHERE a.case_id='foundation_equal' AND a.queried_id=1;

SELECT 1/((NOT EXISTS(SELECT 1 FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
 WHERE n.nspname='pastafari_sql_tamil' AND p.proname ILIKE '%patch12%'))::integer)
 AS discovery12_patch12_absent;

\copy (SELECT * FROM discovery12_actual ORDER BY case_id,queried_id) TO '/evidence/discovery12_actual.csv' CSV HEADER
