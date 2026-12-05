-- Deliberately preserve the assumed legacy fixed-name successor rule for discovery.
CREATE FUNCTION pastafari_sql_tamil.old_next_bowl_fixed_name_discovery12(p_queried_id integer)
RETURNS integer
LANGUAGE SQL IMMUTABLE STRICT AS $$
 SELECT CASE WHEN p_queried_id=6 THEN 1 ELSE p_queried_id+1 END
$$;

-- The diagnostic query wrapper delegates to the legacy fixed-name rule.
-- The latch is carried as context only; it is not used to select the ID.
CREATE FUNCTION pastafari_sql_tamil.legacy_next_bowl_query_discovery12(
 p_order_at_46_latch integer[],p_queried_id integer)
RETURNS TABLE(legacy_next_id integer,order_context integer[])
LANGUAGE SQL IMMUTABLE STRICT AS $$
 SELECT pastafari_sql_tamil.old_next_bowl_fixed_name_discovery12(p_queried_id),
        p_order_at_46_latch
$$;
