-- Stage06 DISCOVERY03: legacy distance בין tags; אין כאן את PATCH03.
CREATE FUNCTION pastafari_sql_tamil.old_distance(p_c_day numeric, p_t_day numeric)
RETURNS numeric
LANGUAGE SQL
IMMUTABLE
STRICT
AS $$
    SELECT abs(
        pastafari_sql_tamil.day_tag(p_c_day)
        - pastafari_sql_tamil.day_tag(p_t_day)
    )
$$;

-- שכבת handler של אותו שלב: שומרת את מסלול ה-legacy ואינה מתקנת את ערכו.
CREATE FUNCTION pastafari_sql_tamil.distance_legacy_handler(p_c_day numeric, p_t_day numeric)
RETURNS numeric
LANGUAGE plpgsql
IMMUTABLE
STRICT
AS $$
DECLARE
    v_legacy_distance numeric;
    v_legacy_available boolean;
BEGIN
    v_legacy_distance := pastafari_sql_tamil.old_distance(p_c_day, p_t_day);
    v_legacy_available := v_legacy_distance IS NOT NULL;

    IF NOT v_legacy_available THEN
        RETURN NULL;
    END IF;

    RETURN v_legacy_distance;
END;
$$;

-- זהו המסלול הנקרא בפועל בשלב הגילוי: distance -> handler -> old_distance -> day_tag.
CREATE FUNCTION pastafari_sql_tamil.distance(p_c_day numeric, p_t_day numeric)
RETURNS numeric
LANGUAGE SQL
IMMUTABLE
STRICT
AS $$
    SELECT pastafari_sql_tamil.distance_legacy_handler(p_c_day, p_t_day)
$$;
