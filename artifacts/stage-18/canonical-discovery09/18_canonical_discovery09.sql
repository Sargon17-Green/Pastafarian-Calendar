-- Stage18 / DISCOVERY09: חשיפת קריאות קערה לפי מזהים פיזיים קבועים.
-- סדר PATCH08 מחושב ונחשף; קריאות המזיגה נשארות בכוונה 1,2,3.
CREATE FUNCTION pastafari_sql_tamil.legacy_fixed_bowl_pour_probe_discovery09(
    p_bowls numeric[],
    p_drop numeric,
    p_i integer
)
RETURNS TABLE(
    order_ids integer[],
    read_ids integer[],
    pours numeric[]
)
LANGUAGE SQL
IMMUTABLE
STRICT
AS $$
    WITH order_snapshot AS MATERIALIZED (
        SELECT pastafari_sql_tamil.order_patch_from_value_patch08(p_drop) AS ids
        WHERE p_i BETWEEN 1 AND 46
          AND cardinality(p_bowls)=6
    ),
    fixed_bowl_reads AS MATERIALIZED (
        SELECT
            ARRAY[1,2,3]::integer[] AS ids,
            ARRAY[
                pastafari_sql_tamil.save_value(
                    p_drop*p_drop
                    + pastafari_sql_tamil.stone_value(p_i,1)*p_bowls[1]
                    + 3*p_i
                ),
                pastafari_sql_tamil.save_value(
                    p_drop*p_drop
                    + pastafari_sql_tamil.stone_value(p_i,2)*p_bowls[2]
                    + 5*p_i
                ),
                pastafari_sql_tamil.save_value(
                    p_drop*p_drop
                    + pastafari_sql_tamil.stone_value(p_i,3)*p_bowls[3]
                    + 7*p_i
                ),
                0::numeric,
                0::numeric,
                0::numeric
            ]::numeric[] AS values
    )
    SELECT order_snapshot.ids, fixed_bowl_reads.ids, fixed_bowl_reads.values
    FROM order_snapshot
    CROSS JOIN fixed_bowl_reads
$$;
