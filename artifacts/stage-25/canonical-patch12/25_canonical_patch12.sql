-- PATCH12: choose the next bowl by position in the captured DROP46 latch.
-- The fixed-name legacy result remains diagnostic only.
CREATE FUNCTION pastafari_sql_tamil.next_bowl_query_patch12(
 p_order_at_46_latch integer[],p_queried_id integer)
RETURNS TABLE(selected_next_id integer,legacy_next_id integer,order_context integer[])
LANGUAGE SQL IMMUTABLE STRICT AS $$
WITH latch_validity AS (
 SELECT (
   array_ndims(p_order_at_46_latch)=1
   AND array_lower(p_order_at_46_latch,1)=1
   AND cardinality(p_order_at_46_latch)=6
   AND NOT EXISTS (
     SELECT 1 FROM unnest(p_order_at_46_latch) AS u(v)
     WHERE v IS NULL OR v NOT BETWEEN 1 AND 6)
   AND (SELECT count(DISTINCT v)=6 FROM unnest(p_order_at_46_latch) AS u(v))
 ) AS valid
), latch_position AS (
 SELECT array_position(p_order_at_46_latch,p_queried_id) AS pos
 FROM latch_validity WHERE valid
)
SELECT CASE WHEN pos IS NULL THEN NULL
            ELSE p_order_at_46_latch[(pos % cardinality(p_order_at_46_latch))+1]
       END,
       pastafari_sql_tamil.old_next_bowl_fixed_name_discovery12(p_queried_id),
       p_order_at_46_latch
FROM latch_position
$$;
