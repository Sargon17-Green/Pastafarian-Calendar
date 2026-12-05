-- Independent latch expectation: derive from Stage22's normative reference trace.
CREATE TEMP TABLE patch11_expected AS
SELECT d.case_id,
       (SELECT jsonb_agg(item||jsonb_build_object(
          'order_at_46_latch',
          CASE WHEN pos<46 THEN 'null'::jsonb ELSE d.trace->45->'order_memory' END
        ) ORDER BY pos)
        FROM jsonb_array_elements(d.trace) WITH ORDINALITY AS e(item,pos)) AS trace,
       ARRAY(SELECT value::integer
             FROM jsonb_array_elements_text(d.trace->45->'order_memory')
                  WITH ORDINALITY AS v(value,pos)
             ORDER BY pos) AS order_at_46_latch,
       d.queried_order,
       d.final_bowls
FROM discovery11_expected d;

SELECT 1/((count(*)=4 AND bool_and(jsonb_array_length(trace)=58
 AND to_jsonb(order_at_46_latch)=trace->45->'order_memory'))::integer)
 AS patch11_oracle_latch_4_of_4
FROM patch11_expected;

SELECT 1/((count(*)=232
 AND count(*) FILTER (WHERE pos<=45 AND jsonb_typeof(item->'order_at_46_latch')='null')=180
 AND count(*) FILTER (WHERE pos>=46 AND item->'order_at_46_latch'=to_jsonb(p.order_at_46_latch))=52)::integer)
 AS patch11_oracle_trace_232_of_232
FROM patch11_expected p
CROSS JOIN LATERAL jsonb_array_elements(p.trace) WITH ORDINALITY AS j(item,pos);

SELECT 1/((count(*)=4 AND bool_and(trace->57->>'source_kind'='STIR'
 AND trace->57->>'source_index'='12'
 AND trace->57->'order_memory'=to_jsonb(queried_order)))::integer)
 AS patch11_oracle_stir12_memory_preserved_4_of_4
FROM patch11_expected;

SELECT 1/((count(*)=1 AND bool_and(order_at_46_latch=ARRAY[4,5,2,3,6,1]
 AND queried_order=ARRAY[1,6,5,2,4,3]))::integer)
 AS patch11_oracle_anchor_latch_exact
FROM patch11_expected WHERE case_id='foundation_equal';

\copy (SELECT * FROM patch11_expected ORDER BY case_id) TO '/evidence/patch11_expected.csv' CSV HEADER
