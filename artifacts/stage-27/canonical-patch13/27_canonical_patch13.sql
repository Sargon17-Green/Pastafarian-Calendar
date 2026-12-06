-- Stage27 PATCH13: same answer ring; legacy pick only after rejection.
CREATE FUNCTION pastafari_sql_tamil.patched_small_pick_patch13(p_first numeric,p_n numeric,p_step integer)
RETURNS TABLE(accepted_x numeric,selected_id numeric,ring_reads numeric)
LANGUAGE plpgsql IMMUTABLE STRICT AS $$
DECLARE m CONSTANT numeric := 170141183460469231731687303715884105727;
        lim numeric; x numeric; reads numeric := 1;
BEGIN
 IF p_first NOT BETWEEN 1 AND m OR p_n NOT BETWEEN 1 AND m
    OR p_first<>trunc(p_first) OR p_n<>trunc(p_n) OR p_step NOT IN (-1,1) THEN
   RETURN;
 END IF;
 lim := div(m,p_n)*p_n;
 x := p_first;
 WHILE x>lim LOOP
   x := x+p_step;
   IF x>m THEN x:=1; ELSIF x<1 THEN x:=m; END IF;
   reads := reads+1;
 END LOOP;
 RETURN QUERY SELECT x,pastafari_sql_tamil.biased_legacy_pick_discovery13(x,p_n),reads;
END
$$;
