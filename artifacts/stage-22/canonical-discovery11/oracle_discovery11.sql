-- Independent reference only; no production namespace call.
CREATE TEMP TABLE discovery11_input AS
SELECT case_id,drop_index,raw_drop,old_bowls,stones FROM discovery10_real_expected;
SELECT 1/((count(*)=184 AND count(DISTINCT (case_id,drop_index))=184 AND count(DISTINCT case_id)=4)::integer)
AS discovery11_input_184_of_184 FROM discovery11_input;
\copy (SELECT * FROM discovery11_input ORDER BY case_id,drop_index) TO '/evidence/discovery11_input.csv' CSV HEADER
CREATE TEMP TABLE discovery11_expected AS
WITH RECURSIVE inputs AS (
 SELECT case_id,array_agg(raw_drop ORDER BY drop_index) AS drops FROM discovery11_input GROUP BY case_id
), walk(case_id,step,bowls,ids,scar,drops) AS (
 SELECT i.case_id,0,b.old_bowls,NULL::integer[],NULL::numeric[],i.drops
 FROM inputs i JOIN discovery11_input b ON b.case_id=i.case_id AND b.drop_index=1
 UNION ALL
 SELECT w.case_id,w.step+1,
 CASE WHEN w.step<46 THEN pastafari_sql_tamil_test.bowl_round(w.bowls,w.drops[w.step+1],w.step+1)
 ELSE pastafari_sql_tamil_test.post_stir_round(w.bowls,w.step-45) END,
 CASE WHEN w.step<46 THEN pastafari_sql_tamil_test.bowl_order_from_drop(w.drops[w.step+1])
 ELSE pastafari_sql_tamil_test.bowl_order_from_drop(pastafari_sql_tamil_test.save_value((SELECT sum(v) FROM unnest(w.bowls) u(v))+149*(w.step-45))) END,
 e.legacy_final_bowls,w.drops
 FROM walk w LEFT JOIN discovery10_real_expected e ON e.case_id=w.case_id AND e.drop_index=w.step+1 AND w.step<46
 WHERE w.step<58
), histories AS (
 SELECT case_id,jsonb_agg(jsonb_build_object('step',step,'source_kind',CASE WHEN step<=46 THEN 'DROP' ELSE 'STIR' END,
 'source_index',CASE WHEN step<=46 THEN step ELSE step-46 END,'order_memory',ids,'bowls',bowls,'legacy_scar',scar) ORDER BY step) AS trace
 FROM walk WHERE step>0 GROUP BY case_id
)
SELECT h.case_id,h.trace,w.ids AS queried_order,w.bowls AS final_bowls
FROM histories h JOIN walk w ON w.case_id=h.case_id AND w.step=58;
SELECT 1/((count(*)=4 AND bool_and(jsonb_array_length(trace)=58 AND trace->57->>'source_kind'='STIR'
 AND trace->57->>'source_index'='12'))::integer) AS discovery11_reference_232_steps FROM discovery11_expected;
SELECT 1/((count(*)=3 AND count(*) FILTER (WHERE (trace->45->'order_memory'->>(p-1))::integer=queried_order[p])=0)::integer)
AS discovery11_reference_three_red FROM discovery11_expected CROSS JOIN unnest(ARRAY[1,2,6]) u(p) WHERE case_id='foundation_equal';
\copy (SELECT * FROM discovery11_expected ORDER BY case_id) TO '/evidence/discovery11_expected.csv' CSV HEADER
