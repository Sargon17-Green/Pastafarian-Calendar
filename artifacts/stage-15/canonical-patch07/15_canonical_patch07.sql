-- Stage15 PATCH07: sentinel row-உடன் grind indexing adapter.
-- Stage14 legacy functions மாற்றமின்றி இருக்கும்; இந்த adapter அவற்றைத் தவிர்த்து
-- index 0 sentinel-ஐ வைத்துக்கொண்டு உண்மையான grind rows 1..11-ஐத் தேர்ந்தெடுக்கிறது.

CREATE FUNCTION pastafari_sql_tamil.grind_row_patch07(p_index integer)
RETURNS integer[] LANGUAGE SQL IMMUTABLE STRICT AS $$
    WITH storage(t) AS (
        VALUES (
            '[0:11][1:5]={{0,0,0,0,0},{3,5,7,11,1},{5,7,11,13,2},{7,11,13,17,3},{11,13,17,19,4},{13,17,19,23,5},{17,19,23,29,1},{19,23,29,31,2},{23,29,31,37,3},{29,31,37,41,4},{31,37,41,43,5},{37,41,43,47,1}}'::integer[]
        )
    )
    SELECT CASE
        WHEN array_lower(t,1)=0
         AND array_upper(t,1)=11
         AND array_lower(t,2)=1
         AND array_upper(t,2)=5
         AND p_index BETWEEN 0 AND 11
        THEN ARRAY[
            t[p_index][1],t[p_index][2],t[p_index][3],
            t[p_index][4],t[p_index][5]
        ]
        ELSE NULL::integer[]
    END
    FROM storage
$$;

CREATE FUNCTION pastafari_sql_tamil.grind_trace_patch07(
    p_seed numeric,
    p_prev1 numeric,
    p_prev3 numeric,
    p_prev7 numeric,
    p_stones numeric[]
)
RETURNS TABLE(grind integer,grind_row integer[],x numeric)
LANGUAGE SQL IMMUTABLE STRICT AS $$
    WITH RECURSIVE chain(g,r,v) AS (
        SELECT 0,NULL::integer[],p_seed
        WHERE array_ndims(p_stones)=1
          AND array_lower(p_stones,1)=1
          AND array_upper(p_stones,1)=5
          AND array_position(p_stones,NULL::numeric) IS NULL
        UNION ALL
        SELECT c.g+1,l.r,pastafari_sql_tamil.save_value(
            c.v*c.v
            + l.r[1]*c.v
            + l.r[2]*p_prev1
            + l.r[3]*p_prev3
            + l.r[4]*p_prev7
            + p_stones[l.r[5]]
        )
        FROM chain c
        CROSS JOIN LATERAL (
            SELECT pastafari_sql_tamil.grind_row_patch07(c.g+1) AS r
        ) l
        WHERE c.g<11
          AND l.r IS NOT NULL
          AND l.r[5] BETWEEN 1 AND 5
    )
    SELECT g,r,v
    FROM chain
    WHERE g>=1
    ORDER BY g
$$;

CREATE FUNCTION pastafari_sql_tamil.one_visible_drop_patch07(
    p_i integer,
    p_counts pastafari_sql_tamil.work_counts,
    p_prefix numeric[],
    p_hidden_store numeric[]
)
RETURNS numeric LANGUAGE SQL IMMUTABLE STRICT AS $$
    WITH previous AS MATERIALIZED (
        SELECT
            pastafari_sql_tamil.prior_value_patch06(
                p_prefix,p_hidden_store,p_i,1
            ) AS p1,
            pastafari_sql_tamil.prior_value_patch06(
                p_prefix,p_hidden_store,p_i,3
            ) AS p3,
            pastafari_sql_tamil.prior_value_patch06(
                p_prefix,p_hidden_store,p_i,7
            ) AS p7
        WHERE p_i BETWEEN 1 AND 46
          AND coalesce(array_length(p_prefix,1),0)=p_i-1
          AND array_lower(p_hidden_store,1)=1
          AND array_length(p_hidden_store,1)=7
    ), stone AS MATERIALIZED (
        SELECT p1,p3,p7,
               pastafari_sql_tamil.stone_state(p_i) AS s
        FROM previous
    ), seed AS (
        SELECT
            p1,p3,p7,
            ARRAY[(s).wheat,(s).barley,(s).salt,(s).bitter,(s).red] AS stones,
            pastafari_sql_tamil.save_value(
                (s).wheat*(p_counts).action
                +(s).barley*(p_counts).target
                +(s).salt*(p_counts).distance
                +(s).bitter*(p_counts).connection
                +(s).red*(p_counts).direction
                +p1+3*p3+5*p7+p_i
            ) AS x
        FROM stone
    )
    SELECT t.x
    FROM seed
    CROSS JOIN LATERAL pastafari_sql_tamil.grind_trace_patch07(
        seed.x,seed.p1,seed.p3,seed.p7,seed.stones
    ) t
    WHERE t.grind=11
$$;
