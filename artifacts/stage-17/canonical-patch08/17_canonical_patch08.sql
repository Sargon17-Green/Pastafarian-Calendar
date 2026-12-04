-- PATCH08 preserves the old zero-based unrank primitive.
-- Keep the explicit -1 / +1 / -1 chain; do not algebraically simplify it.
CREATE FUNCTION pastafari_sql_tamil.order_patch_from_value_patch08(p_drop numeric)
RETURNS integer[]
LANGUAGE SQL
IMMUTABLE
STRICT
AS $$
    WITH one_based AS MATERIALIZED (
        SELECT pastafari_sql_tamil.regular_mod(p_drop - 1, 720::numeric) + 1 AS order_number
    ),
    legacy_rank0 AS MATERIALIZED (
        SELECT order_number - 1 AS rank0
        FROM one_based
    )
    SELECT pastafari_sql_tamil.legacy_permutation_unrank0_discovery08(rank0)
    FROM legacy_rank0
$$;
