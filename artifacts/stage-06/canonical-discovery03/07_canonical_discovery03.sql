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

-- שכבת handler בשפת SQL: MATERIALIZED מבטיח חישוב legacy יחיד ושומר NULL.
CREATE FUNCTION pastafari_sql_tamil.distance_legacy_handler(p_c_day numeric, p_t_day numeric)
RETURNS numeric
LANGUAGE SQL
IMMUTABLE
STRICT
AS $$
    WITH legacy AS MATERIALIZED (
        SELECT pastafari_sql_tamil.old_distance(p_c_day, p_t_day) AS legacy_distance
    )
    SELECT CASE
        WHEN legacy_distance IS NULL THEN NULL::numeric
        ELSE legacy_distance
    END
    FROM legacy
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
