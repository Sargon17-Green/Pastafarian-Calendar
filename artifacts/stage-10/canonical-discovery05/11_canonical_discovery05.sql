-- Stage10 DISCOVERY05: reversed hidden storage is intentional; PATCH05 is absent.
CREATE FUNCTION pastafari_sql_tamil.hidden_storage_legacy05(
    p_counts pastafari_sql_tamil.work_counts
)
RETURNS numeric[] LANGUAGE SQL IMMUTABLE STRICT AS $$
    SELECT ARRAY[
        pastafari_sql_tamil.hidden_drop(7,p_counts),
        pastafari_sql_tamil.hidden_drop(6,p_counts),
        pastafari_sql_tamil.hidden_drop(5,p_counts),
        pastafari_sql_tamil.hidden_drop(4,p_counts),
        pastafari_sql_tamil.hidden_drop(3,p_counts),
        pastafari_sql_tamil.hidden_drop(2,p_counts),
        pastafari_sql_tamil.hidden_drop(1,p_counts)
    ]::numeric[]
$$;

-- One materialized manager call per 46-drop build; it validates length only.
CREATE FUNCTION pastafari_sql_tamil.hidden_storage_handler05(
    p_counts pastafari_sql_tamil.work_counts
)
RETURNS numeric[] LANGUAGE SQL IMMUTABLE STRICT AS $$
    WITH legacy AS MATERIALIZED (
        SELECT pastafari_sql_tamil.hidden_storage_legacy05(p_counts) AS stored
    )
    SELECT stored
    FROM legacy
    WHERE cardinality(stored)=7
$$;

-- Deliberately wrong legacy assumption: slot k is read as hidden k.
-- Because storage is [hidden7,...,hidden1], this returns hidden(8-k).
CREATE FUNCTION pastafari_sql_tamil.hidden_value_legacy05(
    p_store numeric[],p_k integer
)
RETURNS numeric LANGUAGE SQL IMMUTABLE STRICT AS $$
    SELECT p_store[p_k]
    WHERE cardinality(p_store)=7 AND p_k BETWEEN 1 AND 7
$$;

CREATE FUNCTION pastafari_sql_tamil.prior_value_legacy05(
    p_visible numeric[],p_hidden_store numeric[],p_slot integer
)
RETURNS numeric LANGUAGE SQL IMMUTABLE STRICT AS $$
    SELECT CASE
        WHEN p_slot>=1 THEN p_visible[p_slot]
        WHEN p_slot BETWEEN -6 AND 0
            THEN pastafari_sql_tamil.hidden_value_legacy05(p_hidden_store,1-p_slot)
        ELSE NULL::numeric
    END
$$;

-- Same visible-drop arithmetic as production; only hidden history resolution differs.
CREATE FUNCTION pastafari_sql_tamil.one_visible_drop_legacy05(
    p_i integer,
    p_counts pastafari_sql_tamil.work_counts,
    p_prefix numeric[],
    p_hidden_store numeric[]
)
RETURNS numeric LANGUAGE SQL IMMUTABLE STRICT AS $$
    WITH RECURSIVE previous AS (
        SELECT
            pastafari_sql_tamil.prior_value_legacy05(p_prefix,p_hidden_store,p_i-1) AS p1,
            pastafari_sql_tamil.prior_value_legacy05(p_prefix,p_hidden_store,p_i-3) AS p3,
            pastafari_sql_tamil.prior_value_legacy05(p_prefix,p_hidden_store,p_i-7) AS p7
        WHERE p_i BETWEEN 1 AND 46
          AND coalesce(array_length(p_prefix,1),0)=p_i-1
          AND cardinality(p_hidden_store)=7
    ), stone AS MATERIALIZED (
        SELECT pastafari_sql_tamil.stone_state(p_i) AS stone_data
        FROM previous
    ), seed AS (
        SELECT pastafari_sql_tamil.save_value(
            (stone_data).wheat*(p_counts).action
            + (stone_data).barley*(p_counts).target
            + (stone_data).salt*(p_counts).distance
            + (stone_data).bitter*(p_counts).connection
            + (stone_data).red*(p_counts).direction
            + p1+3*p3+5*p7+p_i
        ) AS x,p1,p3,p7,
          (stone_data).wheat AS wheat,
          (stone_data).barley AS barley,
          (stone_data).salt AS salt,
          (stone_data).bitter AS bitter,
          (stone_data).red AS red
        FROM previous CROSS JOIN stone
    ), chain(step,x,p1,p3,p7,wheat,barley,salt,bitter,red) AS (
        SELECT 0,x,p1,p3,p7,wheat,barley,salt,bitter,red FROM seed
        UNION ALL
        SELECT step+1,pastafari_sql_tamil.save_value(
            x*x
            + pastafari_sql_tamil.visible_grind_coeff(step+1,1)*x
            + pastafari_sql_tamil.visible_grind_coeff(step+1,2)*p1
            + pastafari_sql_tamil.visible_grind_coeff(step+1,3)*p3
            + pastafari_sql_tamil.visible_grind_coeff(step+1,4)*p7
            + CASE pastafari_sql_tamil.visible_grind_kind(step+1)
                WHEN 1 THEN wheat
                WHEN 2 THEN barley
                WHEN 3 THEN salt
                WHEN 4 THEN bitter
                WHEN 5 THEN red
                ELSE NULL::numeric
              END
        ),p1,p3,p7,wheat,barley,salt,bitter,red
        FROM chain WHERE step<11
    )
    SELECT x FROM chain WHERE step=11
$$;

-- The hidden store is materialized once and carried through the real 46-step route.
CREATE FUNCTION pastafari_sql_tamil.visible_drops_legacy05(
    p_counts pastafari_sql_tamil.work_counts
)
RETURNS numeric[] LANGUAGE SQL IMMUTABLE STRICT AS $$
    WITH RECURSIVE hidden AS MATERIALIZED (
        SELECT pastafari_sql_tamil.hidden_storage_handler05(p_counts) AS stored
    ), drops(i,vals,stored) AS (
        SELECT 0,ARRAY[]::numeric[],stored FROM hidden
        UNION ALL
        SELECT i+1,
               array_append(vals,pastafari_sql_tamil.one_visible_drop_legacy05(
                   i+1,p_counts,vals,stored
               )),
               stored
        FROM drops
        WHERE i<46
    )
    SELECT vals FROM drops WHERE i=46
$$;
