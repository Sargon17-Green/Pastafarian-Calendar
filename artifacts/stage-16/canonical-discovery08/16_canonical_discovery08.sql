-- கட்டம் 16: SAVE மதிப்பை zero-based permutation rank என்று தவறாகக் கருதும் legacy வழி.
-- இங்கு modulo 720 அல்லது one-based rank மாற்றம் திட்டமிட்டு செய்யப்படவில்லை.
CREATE FUNCTION pastafari_sql_tamil.legacy_permutation_unrank0_discovery08(p_rank0 numeric)
RETURNS integer[]
LANGUAGE SQL
IMMUTABLE
STRICT
AS $$
    WITH RECURSIVE unrank(pos,rank0,remaining,order_ids) AS (
        SELECT 1,p_rank0,
               ARRAY[1,2,3,4,5,6]::integer[],
               ARRAY[]::integer[]
        WHERE p_rank0=trunc(p_rank0)
          AND p_rank0 BETWEEN 0 AND 719
        UNION ALL
        SELECT u.pos+1,
               mod(u.rank0,b.block_size),
               array_remove(
                   u.remaining,
                   u.remaining[(div(u.rank0,b.block_size)::integer)+1]
               ),
               array_append(
                   u.order_ids,
                   u.remaining[(div(u.rank0,b.block_size)::integer)+1]
               )
        FROM unrank u
        CROSS JOIN LATERAL (
            SELECT CASE u.pos
                WHEN 1 THEN 120
                WHEN 2 THEN 24
                WHEN 3 THEN 6
                WHEN 4 THEN 2
                ELSE 1
            END::numeric AS block_size
        ) b
        WHERE u.pos<=6
    )
    SELECT order_ids
    FROM unrank
    WHERE pos=7
$$;

-- வழக்கமான visible-drop மதிப்பே rank0 என்று legacy handler நேரடியாக அனுப்புகிறது.
CREATE FUNCTION pastafari_sql_tamil.legacy_bowl_order_from_drop_discovery08(p_drop numeric)
RETURNS integer[]
LANGUAGE SQL
IMMUTABLE
STRICT
AS $$
    SELECT pastafari_sql_tamil.legacy_permutation_unrank0_discovery08(p_drop)
$$;
