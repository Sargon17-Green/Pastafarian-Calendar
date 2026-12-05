CREATE TEMP TABLE patch11_expected(
 case_id text PRIMARY KEY,trace jsonb,order_at_46_latch integer[],
 queried_order integer[],final_bowls numeric[]);
\copy patch11_expected FROM '/evidence/patch11_expected.csv' CSV HEADER

CREATE TEMP TABLE patch11_actual AS
WITH inputs AS (
 SELECT case_id,array_agg(raw_drop ORDER BY drop_index) AS drops
 FROM discovery11_input GROUP BY case_id
)
SELECT i.case_id,x.*
FROM inputs i
JOIN discovery11_input b ON b.case_id=i.case_id AND b.drop_index=1
CROSS JOIN LATERAL pastafari_sql_tamil.legacy_order_memory_latch_patch11(b.old_bowls,i.drops) x;

SELECT 1/((count(*)=4 AND bool_and(
 a.trace=e.trace AND a.order_at_46_latch=e.order_at_46_latch
 AND a.queried_order=e.queried_order AND a.final_bowls=e.final_bowls
 AND jsonb_array_length(a.trace)=58))::integer)
 AS patch11_candidate_232_of_232
FROM patch11_actual a JOIN patch11_expected e USING(case_id);

SELECT 1/((count(*)=4 AND bool_and(
 to_jsonb(order_at_46_latch)=trace->45->'order_memory'))::integer)
 AS patch11_latch_4_of_4
FROM patch11_actual;

SELECT 1/((count(*)=232
 AND count(*) FILTER (WHERE pos<=45 AND jsonb_typeof(item->'order_at_46_latch')='null')=180
 AND count(*) FILTER (WHERE pos>=46 AND item->'order_at_46_latch'=to_jsonb(a.order_at_46_latch))=52)::integer)
 AS patch11_pre_latch_null_180_of_180_and_post_latch_constant_52_of_52
FROM patch11_actual a
CROSS JOIN LATERAL jsonb_array_elements(a.trace) WITH ORDINALITY AS j(item,pos);

SELECT 1/((count(*)=4 AND bool_and(trace->57->>'source_kind'='STIR'
 AND trace->57->>'source_index'='12'
 AND trace->57->'order_memory'=to_jsonb(queried_order)))::integer)
 AS patch11_current_memory_stir12
FROM patch11_actual;

SELECT 1/((count(*)=1 AND bool_and(order_at_46_latch=ARRAY[4,5,2,3,6,1]
 AND queried_order=ARRAY[1,6,5,2,4,3]))::integer)
 AS patch11_anchor_latch_exact
FROM patch11_actual WHERE case_id='foundation_equal';

SELECT 1/((NOT EXISTS(SELECT 1 FROM patch11_before b LEFT JOIN pg_proc p ON p.oid=b.oid
 WHERE p.oid IS NULL OR pg_get_functiondef(p.oid) IS DISTINCT FROM b.definition))::integer)
 AS patch11_previous_definitions_unchanged;

SELECT 1/((count(*)=1 AND bool_and(p.proname='legacy_order_memory_latch_patch11'
 AND l.lanname='sql' AND p.provolatile='i' AND p.proisstrict))::integer)
 AS patch11_single_immutable_strict_function
FROM pg_proc p
JOIN pg_namespace n ON n.oid=p.pronamespace
JOIN pg_language l ON l.oid=p.prolang
LEFT JOIN patch11_before b ON b.oid=p.oid
WHERE n.nspname='pastafari_sql_tamil' AND p.prokind='f' AND b.oid IS NULL;

SELECT 1/((NOT EXISTS(
 SELECT 1 FROM pastafari_sql_tamil.legacy_order_memory_latch_patch11(
  ARRAY[1,2,3,4,5,6]::numeric[],ARRAY[1]::numeric[]))
 AND NOT EXISTS(
 SELECT 1 FROM pastafari_sql_tamil.legacy_order_memory_latch_patch11(
  ARRAY[1,2,3,4,5,6]::numeric[],
  ARRAY(SELECT 1::numeric FROM generate_series(1,45))))
 AND NOT EXISTS(
 SELECT 1 FROM pastafari_sql_tamil.legacy_order_memory_latch_patch11(
  ARRAY[1,2,3,4,5,NULL]::numeric[],array_fill(1::numeric,ARRAY[46])))
 AND NOT EXISTS(
 SELECT 1 FROM pastafari_sql_tamil.legacy_order_memory_latch_patch11(
  ARRAY[1,2,3,4,5,6.5]::numeric[],array_fill(1::numeric,ARRAY[46])))
)::integer) AS patch11_invalid_inputs;

SELECT 1/((count(*)=1 AND bool_and(
 x.trace=a.trace AND x.order_at_46_latch=a.order_at_46_latch
 AND x.queried_order=a.queried_order AND x.final_bowls=a.final_bowls))::integer)
 AS patch11_repeat_exact
FROM patch11_actual a
CROSS JOIN LATERAL pastafari_sql_tamil.legacy_order_memory_latch_patch11(
 (SELECT old_bowls FROM discovery11_input WHERE case_id=a.case_id AND drop_index=1),
 (SELECT array_agg(raw_drop ORDER BY drop_index) FROM discovery11_input WHERE case_id=a.case_id)
) x
WHERE a.case_id='foundation_equal';

SELECT 1/((NOT EXISTS(
 SELECT 1 FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
 WHERE n.nspname='pastafari_sql_tamil' AND p.proname ILIKE '%patch12%'))::integer)
 AS patch11_patch12_absent;

\copy (SELECT * FROM patch11_actual ORDER BY case_id) TO '/evidence/patch11_actual.csv' CSV HEADER
