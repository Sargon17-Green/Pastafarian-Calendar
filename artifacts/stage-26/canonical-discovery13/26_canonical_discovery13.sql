-- Stage26 DISCOVERY13 only: deliberately biased historical modulo selection.
CREATE FUNCTION pastafari_sql_tamil.biased_legacy_pick_discovery13(p_x numeric,p_n numeric)
RETURNS numeric LANGUAGE SQL IMMUTABLE STRICT AS $$
 SELECT mod(p_x-1,p_n)+1
 WHERE p_x=trunc(p_x) AND p_n=trunc(p_n)
   AND p_x BETWEEN 1 AND 170141183460469231731687303715884105727::numeric AND p_n BETWEEN 1 AND 170141183460469231731687303715884105727::numeric
$$;
CREATE FUNCTION pastafari_sql_tamil.legacy_small_pick_route_discovery13(p_first numeric,p_n numeric,p_step integer)
RETURNS TABLE(first_used numeric,selected_id numeric,ring_reads integer)
LANGUAGE SQL IMMUTABLE STRICT AS $$
 SELECT p_first, q.selected, 1
 FROM (SELECT pastafari_sql_tamil.biased_legacy_pick_discovery13(p_first,p_n) AS selected) q
 WHERE p_step IN (-1,1) AND q.selected IS NOT NULL
$$;
