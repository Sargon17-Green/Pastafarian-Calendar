CREATE TEMP TABLE discovery11_input(case_id text,drop_index integer,raw_drop numeric,old_bowls numeric[],stones numeric[]);
\copy discovery11_input FROM '/evidence/discovery11_input.csv' CSV HEADER
CREATE TEMP TABLE discovery11_expected(case_id text PRIMARY KEY,trace jsonb,queried_order integer[],final_bowls numeric[]);
\copy discovery11_expected FROM '/evidence/discovery11_expected.csv' CSV HEADER
CREATE TEMP TABLE discovery11_actual AS
WITH inputs AS (SELECT case_id,array_agg(raw_drop ORDER BY drop_index) AS drops FROM discovery11_input GROUP BY case_id)
SELECT i.case_id,x.* FROM inputs i JOIN discovery11_input b ON b.case_id=i.case_id AND b.drop_index=1
CROSS JOIN LATERAL pastafari_sql_tamil.legacy_overwritable_order_memory_discovery11(b.old_bowls,i.drops) x;
SELECT 1/((count(*)=4 AND count(DISTINCT a.case_id)=4 AND bool_and(a.trace=e.trace AND a.queried_order=e.queried_order
 AND a.final_bowls=e.final_bowls AND jsonb_array_length(a.trace)=58))::integer) AS discovery11_candidate_232_steps
FROM discovery11_actual a JOIN discovery11_expected e USING(case_id);
SELECT 1/((count(*)=232 AND count(*) FILTER (WHERE step<=46 AND row->>'source_kind'='DROP' AND (row->>'source_index')::integer=step
 AND jsonb_typeof(row->'legacy_scar')='array')=184
 AND count(*) FILTER (WHERE step>46 AND row->>'source_kind'='STIR' AND (row->>'source_index')::integer=step-46
 AND jsonb_typeof(row->'legacy_scar')='null')=48)::integer) AS discovery11_memory_58_each
FROM discovery11_actual a CROSS JOIN LATERAL jsonb_array_elements(a.trace) WITH ORDINALITY j(row,step);
SELECT 1/((count(*)=4 AND bool_and(trace->57->>'source_kind'='STIR' AND trace->57->>'source_index'='12'
 AND trace->57->'order_memory'=to_jsonb(queried_order) AND trace->57->'bowls'=to_jsonb(final_bowls)))::integer) AS discovery11_reads_stir12
FROM discovery11_actual;
SELECT 1/((count(*)=3 AND count(*) FILTER (WHERE (trace->45->'order_memory'->>(p-1))::integer=queried_order[p])=0
 AND bool_and(trace->45->'order_memory'='[4,5,2,3,6,1]'::jsonb AND queried_order=ARRAY[1,6,5,2,4,3]))::integer)
AS discovery11_expected_red_3_of_3 FROM discovery11_actual CROSS JOIN unnest(ARRAY[1,2,6]) u(p) WHERE case_id='foundation_equal';
SELECT case_id,p AS position,(trace->45->'order_memory'->>(p-1))::integer AS drop46,queried_order[p] AS stir12,
 (trace->45->'order_memory'->>(p-1))::integer=queried_order[p] AS matches
FROM discovery11_actual CROSS JOIN unnest(ARRAY[1,2,6]) u(p) ORDER BY case_id,p;
SELECT 1/((NOT EXISTS(SELECT 1 FROM discovery11_before b LEFT JOIN pg_proc p ON p.oid=b.oid
 WHERE p.oid IS NULL OR pg_get_functiondef(p.oid) IS DISTINCT FROM b.definition))::integer) AS discovery11_previous_definitions_unchanged;
SELECT 1/((count(*)=2 AND bool_and(p.proname IN ('post_stir_exact_discovery11','legacy_overwritable_order_memory_discovery11')
 AND l.lanname='sql' AND p.provolatile='i' AND p.proisstrict))::integer) AS discovery11_two_immutable_strict_functions
FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace JOIN pg_language l ON l.oid=p.prolang
LEFT JOIN discovery11_before b ON b.oid=p.oid
WHERE n.nspname='pastafari_sql_tamil' AND p.prokind='f' AND b.oid IS NULL;
SELECT 1/((NOT EXISTS (SELECT 1 FROM pastafari_sql_tamil.legacy_overwritable_order_memory_discovery11(ARRAY[1,2,3,4,5,6]::numeric[],ARRAY[1]::numeric[]))
 AND NOT EXISTS (SELECT 1 FROM pastafari_sql_tamil.post_stir_exact_discovery11(ARRAY[1,2,3,4,5,6]::numeric[],13))
 AND NOT EXISTS (SELECT 1 FROM pastafari_sql_tamil.post_stir_exact_discovery11(ARRAY[1,2,3,4,5,NULL]::numeric[],1)))::integer) AS discovery11_invalid_inputs;
SELECT 1/((count(*)=1 AND bool_and(x.trace=a.trace AND x.queried_order=a.queried_order AND x.final_bowls=a.final_bowls))::integer)
AS discovery11_repeat_exact FROM discovery11_actual a
CROSS JOIN LATERAL pastafari_sql_tamil.legacy_overwritable_order_memory_discovery11(
 (SELECT old_bowls FROM discovery11_input WHERE case_id=a.case_id AND drop_index=1),
 (SELECT array_agg(raw_drop ORDER BY drop_index) FROM discovery11_input WHERE case_id=a.case_id)) x
WHERE a.case_id='foundation_equal';
\copy (SELECT * FROM discovery11_actual ORDER BY case_id) TO '/evidence/discovery11_actual.csv' CSV HEADER
