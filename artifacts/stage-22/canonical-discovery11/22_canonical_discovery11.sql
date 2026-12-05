-- Isolated discovery: no latch, no PATCH12 query successor logic.
CREATE FUNCTION pastafari_sql_tamil.post_stir_exact_discovery11(p_bowls numeric[],p_stir integer)
RETURNS TABLE(order_ids integer[],final_bowls numeric[])
LANGUAGE SQL IMMUTABLE STRICT AS $$
WITH saved AS MATERIALIZED (
 SELECT pastafari_sql_tamil.save_value((SELECT sum(v) FROM unnest(p_bowls) u(v))+149*p_stir) AS s
 WHERE p_stir BETWEEN 1 AND 12 AND array_ndims(p_bowls)=1
   AND array_lower(p_bowls,1)=1 AND cardinality(p_bowls)=6
   AND NOT EXISTS (SELECT 1 FROM unnest(p_bowls) u(v)
      WHERE v IS NULL OR NOT (v BETWEEN 1 AND 170141183460469231731687303715884105727::numeric AND v=trunc(v)))
), ordered AS MATERIALIZED (
 SELECT s,pastafari_sql_tamil.order_patch_from_value_patch08(s) AS ids FROM saved
), writes AS (
 SELECT o.ids,pastafari_sql_tamil.save_value(z*z+7*p_bowls[k.prev_id]*p_bowls[k.next_id]) AS value,k.id
 FROM ordered o CROSS JOIN generate_series(1,6) g(p)
 CROSS JOIN LATERAL (SELECT o.ids[p] AS id,o.ids[1+mod(p+4,6)] AS prev_id,o.ids[1+mod(p,6)] AS next_id) k
 CROSS JOIN LATERAL (SELECT p_bowls[k.id]+3*p_bowls[k.prev_id]+5*p_bowls[k.next_id]+o.s+p_stir+p*p AS z) m
)
SELECT ids,array_agg(value ORDER BY id) FROM writes GROUP BY ids
$$;

CREATE FUNCTION pastafari_sql_tamil.legacy_overwritable_order_memory_discovery11(p_initial numeric[],p_drops numeric[])
RETURNS TABLE(trace jsonb,queried_order integer[],final_bowls numeric[])
LANGUAGE SQL IMMUTABLE STRICT AS $$
WITH RECURSIVE valid AS MATERIALIZED (
 SELECT 1 WHERE array_ndims(p_initial)=1 AND array_lower(p_initial,1)=1 AND cardinality(p_initial)=6
 AND array_ndims(p_drops)=1 AND array_lower(p_drops,1)=1 AND cardinality(p_drops)=46
 AND NOT EXISTS (SELECT 1 FROM unnest(p_initial||p_drops) u(v)
    WHERE v IS NULL OR NOT (v BETWEEN 1 AND 170141183460469231731687303715884105727::numeric AND v=trunc(v)))
), walk(step,bowls,memory,history) AS (
 SELECT 0,p_initial,NULL::integer[],'[]'::jsonb FROM valid
 UNION ALL
 SELECT w.step+1,x.bowls,x.ids,w.history||jsonb_build_array(jsonb_build_object(
  'step',w.step+1,'source_kind',CASE WHEN w.step<46 THEN 'DROP' ELSE 'STIR' END,
  'source_index',CASE WHEN w.step<46 THEN w.step+1 ELSE w.step-45 END,
  'order_memory',x.ids,'bowls',x.bowls,'legacy_scar',x.scar))
 FROM walk w
 CROSS JOIN LATERAL (
  SELECT f.final_bowls AS bowls,f.order_ids AS ids,l.final_bowls AS scar
  FROM (SELECT w.step+1 AS i,p_drops[w.step+1] AS d WHERE w.step<46) g
  CROSS JOIN LATERAL pastafari_sql_tamil.patched_position_pours_patch09(w.bowls,g.d,g.i) a
  CROSS JOIN LATERAL (SELECT ARRAY(SELECT pastafari_sql_tamil.stone_value(g.i,k) FROM generate_series(1,5) s(k) ORDER BY k)::numeric[] AS stones) t
  CROSS JOIN LATERAL pastafari_sql_tamil.snapshot_pending_bowl_stir_patch10(w.bowls,g.d,g.i,t.stones,a.order_ids,a.pours) f
  CROSS JOIN LATERAL pastafari_sql_tamil.legacy_in_place_bowl_stir_probe_discovery10(w.bowls,g.d,g.i,t.stones,a.order_ids,a.pours) l
  UNION ALL
  SELECT s.final_bowls,s.order_ids,NULL::numeric[]
  FROM (SELECT w.step-45 AS i WHERE w.step BETWEEN 46 AND 57) g
  CROSS JOIN LATERAL pastafari_sql_tamil.post_stir_exact_discovery11(w.bowls,g.i) s
 ) x
 WHERE w.step<58
)
SELECT history,memory,bowls FROM walk WHERE step=58
$$;
