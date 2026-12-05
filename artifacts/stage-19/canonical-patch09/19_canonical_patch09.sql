-- Stage19 / PATCH09: map legacy positions to physical bowl IDs.
-- Stage18's fixed-bowl helper remains unchanged as the preserved legacy scar.

CREATE FUNCTION pastafari_sql_tamil.install_order_aliases_patch09(
    p_order integer[]
)
RETURNS integer[]
LANGUAGE SQL
IMMUTABLE
STRICT
AS $$
    SELECT CASE
        WHEN array_ndims(p_order)=1
         AND array_lower(p_order,1)=1
         AND array_length(p_order,1)=6
         AND NOT EXISTS (SELECT 1 FROM unnest(p_order) AS u(v) WHERE v IS NULL)
         AND (
             SELECT array_agg(v ORDER BY v)
             FROM unnest(p_order) AS u(v)
         ) = ARRAY[1,2,3,4,5,6]::integer[]
        THEN p_order
        ELSE NULL::integer[]
    END
$$;

CREATE FUNCTION pastafari_sql_tamil.bowl_by_legacy_position_patch09(
    p_bowls numeric[],
    p_alias integer[],
    p_position integer
)
RETURNS numeric
LANGUAGE SQL
IMMUTABLE
STRICT
AS $$
    SELECT CASE
        WHEN array_ndims(p_bowls)=1
         AND array_lower(p_bowls,1)=1
         AND array_length(p_bowls,1)=6
         AND NOT EXISTS (SELECT 1 FROM unnest(p_bowls) AS u(v) WHERE v IS NULL)
         AND p_position BETWEEN 1 AND 6
         AND pastafari_sql_tamil.install_order_aliases_patch09(p_alias) IS NOT NULL
        THEN p_bowls[p_alias[p_position]]
        ELSE NULL::numeric
    END
$$;

CREATE FUNCTION pastafari_sql_tamil.patched_position_pours_patch09(
    p_bowls numeric[],
    p_drop numeric,
    p_i integer
)
RETURNS TABLE(
    order_ids integer[],
    alias_ids integer[],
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
          AND p_drop = trunc(p_drop)
          AND p_drop <> 'NaN'::numeric
          AND p_drop >= 0
          AND p_drop <= 170141183460469231731687303715884105727::numeric
          AND array_ndims(p_bowls)=1
          AND array_lower(p_bowls,1)=1
          AND array_length(p_bowls,1)=6
          AND NOT EXISTS (SELECT 1 FROM unnest(p_bowls) AS u(v) WHERE v IS NULL)
    ),
    alias_snapshot AS MATERIALIZED (
        SELECT
            ids,
            pastafari_sql_tamil.install_order_aliases_patch09(ids) AS aliases
        FROM order_snapshot
    ),
    stone_snapshot AS MATERIALIZED (
        SELECT
            ids,
            aliases,
            pastafari_sql_tamil.stone_value(p_i,1) AS wheat,
            pastafari_sql_tamil.stone_value(p_i,2) AS barley,
            pastafari_sql_tamil.stone_value(p_i,3) AS salt
        FROM alias_snapshot
        WHERE aliases IS NOT NULL
    ),
    pour_snapshot AS MATERIALIZED (
        SELECT
            ids,
            aliases,
            ARRAY[aliases[1],aliases[2],aliases[3]]::integer[] AS reads,
            ARRAY[
                pastafari_sql_tamil.save_value(
                    p_drop*p_drop
                    + wheat*pastafari_sql_tamil.bowl_by_legacy_position_patch09(
                        p_bowls,aliases,1
                    )
                    + 3*p_i
                ),
                pastafari_sql_tamil.save_value(
                    p_drop*p_drop
                    + barley*pastafari_sql_tamil.bowl_by_legacy_position_patch09(
                        p_bowls,aliases,2
                    )
                    + 5*p_i
                ),
                pastafari_sql_tamil.save_value(
                    p_drop*p_drop
                    + salt*pastafari_sql_tamil.bowl_by_legacy_position_patch09(
                        p_bowls,aliases,3
                    )
                    + 7*p_i
                ),
                0::numeric,
                0::numeric,
                0::numeric
            ]::numeric[] AS pour_values
        FROM stone_snapshot
    )
    SELECT ids,aliases,reads,pour_values
    FROM pour_snapshot
$$;
