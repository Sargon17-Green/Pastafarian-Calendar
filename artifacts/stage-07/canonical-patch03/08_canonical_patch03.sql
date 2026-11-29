-- Stage07 PATCH03: legacy tag-distance fallback to chronological distance, then +1.
CREATE FUNCTION pastafari_sql_tamil.distance_patch(p_c_day numeric, p_t_day numeric)
RETURNS numeric
LANGUAGE SQL
IMMUTABLE
STRICT
AS $$
    WITH legacy AS MATERIALIZED (
        SELECT pastafari_sql_tamil.old_distance(p_c_day, p_t_day) AS d
    ),
    chronological AS MATERIALIZED (
        SELECT abs(p_t_day - p_c_day) AS chronological_distance
    ),
    resolved AS MATERIALIZED (
        SELECT CASE
            WHEN d IS NULL THEN NULL::numeric
            WHEN d <> chronological_distance THEN chronological_distance
            ELSE d
        END AS d
        FROM legacy
        CROSS JOIN chronological
    )
    SELECT d + 1::numeric
    FROM resolved
$$;

CREATE OR REPLACE FUNCTION pastafari_sql_tamil.distance(p_c_day numeric, p_t_day numeric)
RETURNS numeric
LANGUAGE SQL
IMMUTABLE
STRICT
AS $$
    SELECT pastafari_sql_tamil.distance_patch(p_c_day, p_t_day)
$$;
