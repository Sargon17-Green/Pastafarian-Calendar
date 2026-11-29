-- திருத்தம் 02: பழைய நாள் குறியீட்டின் முடிவை மட்டும் திருத்து.
CREATE FUNCTION pastafari_sql_tamil.day_tag_patch(p_day numeric)
RETURNS numeric LANGUAGE SQL IMMUTABLE STRICT AS $$
 WITH legacy AS MATERIALIZED (
   SELECT pastafari_sql_tamil.old_day_tag(p_day) AS r
 ),
 incremented AS MATERIALIZED (
   SELECT CASE WHEN p_day >= -15055671::numeric THEN r+1 ELSE r END AS n
   FROM legacy
 )
 SELECT CASE
          WHEN p_day = -15055671::numeric AND n <> 1::numeric
          THEN 1::numeric
          ELSE n
        END
 FROM incremented
$$;
CREATE OR REPLACE FUNCTION pastafari_sql_tamil.day_tag(p_day numeric)
RETURNS numeric LANGUAGE SQL IMMUTABLE STRICT AS $$
 SELECT pastafari_sql_tamil.day_tag_patch(p_day)
$$;
