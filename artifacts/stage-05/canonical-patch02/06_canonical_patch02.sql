-- திருத்தம் 02: பழைய நாள் குறியீட்டின் முடிவை மட்டும் திருத்து.
CREATE FUNCTION pastafari_sql_tamil.day_tag_patch(p_day numeric)
RETURNS numeric LANGUAGE SQL IMMUTABLE STRICT AS $$
 WITH legacy AS MATERIALIZED (
   SELECT pastafari_sql_tamil.old_day_tag(p_day) AS r
 )
 SELECT CASE WHEN r IS NULL THEN NULL::numeric
             WHEN p_day >= -15055671::numeric THEN r+1
             ELSE r END FROM legacy
$$;
CREATE OR REPLACE FUNCTION pastafari_sql_tamil.day_tag(p_day numeric)
RETURNS numeric LANGUAGE SQL IMMUTABLE STRICT AS $$
 SELECT pastafari_sql_tamil.day_tag_patch(p_day)
$$;
