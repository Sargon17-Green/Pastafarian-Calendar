-- கண்டறிதல் 02: பழைய நாள் குறியீடு; திருத்தம் சேர்க்கப்படவில்லை.
CREATE FUNCTION pastafari_sql_tamil.old_day_tag(p_day numeric)
RETURNS numeric LANGUAGE SQL IMMUTABLE STRICT AS $$
 SELECT CASE WHEN p_day IN ('NaN'::numeric,'Infinity'::numeric,'-Infinity'::numeric)
 OR p_day <> trunc(p_day) THEN NULL::numeric
 ELSE 2*abs(p_day-(-15055671)::numeric) END
$$;
CREATE FUNCTION pastafari_sql_tamil.day_tag(p_day numeric)
RETURNS numeric LANGUAGE SQL IMMUTABLE STRICT AS $$
 SELECT pastafari_sql_tamil.old_day_tag(p_day)
$$;
