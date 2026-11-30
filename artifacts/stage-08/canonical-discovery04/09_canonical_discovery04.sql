-- Stage08 DISCOVERY04: intentionally sequential mutation, no snapshot patch.
CREATE FUNCTION pastafari_sql_tamil.mutate_stones_wrong(p_i integer,p_s numeric[])
RETURNS numeric[] LANGUAGE SQL IMMUTABLE STRICT AS $$
    WITH w AS MATERIALIZED (
      SELECT pastafari_sql_tamil.save_value(p_s[1]*p_s[1]+3*p_s[2]+p_i) AS x
    ), b AS MATERIALIZED (
      SELECT pastafari_sql_tamil.save_value(p_s[2]*p_s[2]+5*p_s[3]+w.x) AS x FROM w
    ), s AS MATERIALIZED (
      SELECT pastafari_sql_tamil.save_value(p_s[3]*p_s[3]+7*p_s[4]+b.x) AS x FROM b
    ), m AS MATERIALIZED (
      SELECT pastafari_sql_tamil.save_value(p_s[4]*p_s[4]+11*p_s[5]+s.x) AS x FROM s
    ), r AS MATERIALIZED (
      SELECT pastafari_sql_tamil.save_value(p_s[5]*p_s[5]+13*w.x+m.x) AS x FROM w,m
    )
    SELECT ARRAY[w.x,b.x,s.x,m.x,r.x] FROM w,b,s,m,r
$$;
CREATE FUNCTION pastafari_sql_tamil.stone_legacy_handler(p_i integer,p_s numeric[])
RETURNS numeric[] LANGUAGE SQL IMMUTABLE STRICT AS $$
    WITH legacy AS MATERIALIZED (
        SELECT pastafari_sql_tamil.mutate_stones_wrong(p_i,p_s) AS v
    ) SELECT v FROM legacy
$$;
CREATE FUNCTION pastafari_sql_tamil.stone_table_through_legacy_builder()
RETURNS TABLE(stone_index integer,stone_values numeric[]) LANGUAGE SQL IMMUTABLE AS $$
    WITH RECURSIVE t(i,v) AS (
      SELECT 1,ARRAY[17,29,43,71,101]::numeric[]
      UNION ALL
      SELECT i+1,pastafari_sql_tamil.stone_legacy_handler(i+1,v) FROM t WHERE i<46
    ) SELECT i,v FROM t ORDER BY i
$$;
