-- Stage29 PATCH14 isolated dispatcher. Never changes the PATCH13 function.
CREATE FUNCTION pastafari_sql_tamil.wide_pick_patch14(p_first numeric,p_n numeric,p_step integer)
RETURNS TABLE(places integer,space numeric,initial_wide numeric,accepted_x numeric,
 selected_id numeric,digit_reads integer,advances numeric,short_ring_reads numeric)
LANGUAGE plpgsql IMMUTABLE STRICT AS $$
DECLARE m CONSTANT numeric := 170141183460469231731687303715884105727;
 v_n numeric; v_first numeric; v_space numeric:=m; v_places integer:=1;
 v_wide numeric:=1; weight numeric:=1; digit numeric; v_limit numeric;
 v_accepted numeric; v_advances numeric:=0; j integer;
BEGIN
 IF p_first::text IN ('NaN','Infinity','-Infinity') OR p_n::text IN ('NaN','Infinity','-Infinity')
 OR p_first NOT BETWEEN 1 AND m OR p_n<1 OR p_first<>trunc(p_first)
 OR p_n<>trunc(p_n) OR p_step NOT IN (-1,1) THEN RETURN; END IF;
 v_n:=trunc(p_n); v_first:=trunc(p_first);
 IF v_n<=m THEN
   RETURN QUERY SELECT 1,m,v_first,s.accepted_x,s.selected_id,NULL::integer,NULL::numeric,s.ring_reads
   FROM pastafari_sql_tamil.patched_small_pick_patch13(v_first,v_n,p_step) s;
   RETURN;
 END IF;
 -- PostgreSQL numeric allows 131072 integer digits. M^3428 has 131056,
 -- M^3429 has 131094. Inputs requiring an unrepresentable space fail explicitly.
 IF length(v_n::text)>131056 THEN
   RAISE EXCEPTION 'PATCH14 ring space exceeds PostgreSQL numeric representation' USING ERRCODE='22003';
 END IF;
 WHILE v_space<v_n LOOP
   IF v_places=3428 THEN
     RAISE EXCEPTION 'PATCH14 ring space exceeds PostgreSQL numeric representation' USING ERRCODE='22003';
   END IF;
   v_space:=v_space*m; v_places:=v_places+1;
 END LOOP;
 FOR j IN 0..v_places-1 LOOP
   digit:=mod(mod(v_first-1+p_step*j,m)+m,m);
   v_wide:=v_wide+digit*weight;
   IF j<v_places-1 THEN weight:=weight*m; END IF;
 END LOOP;
 v_limit:=div(v_space,v_n)*v_n;
 v_accepted:=v_wide;
 IF v_wide>v_limit THEN
   IF p_step=-1 THEN v_accepted:=v_limit; v_advances:=v_wide-v_limit;
   ELSE v_accepted:=1; v_advances:=v_space-v_wide+1; END IF;
 END IF;
 RETURN QUERY SELECT v_places,v_space,v_wide,v_accepted,mod(v_accepted-1,v_n)+1,
 v_places,v_advances,NULL::numeric;
END
$$;
