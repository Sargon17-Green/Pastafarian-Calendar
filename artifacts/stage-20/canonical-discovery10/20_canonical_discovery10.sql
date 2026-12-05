-- Stage20 / DISCOVERY10: preserve the legacy in-place mutation across all six positions.
-- No frozen read snapshot or deferred pending commit is introduced here.
CREATE FUNCTION pastafari_sql_tamil.legacy_in_place_bowl_stir_probe_discovery10(
    p_bowls numeric[],
    p_drop numeric,
    p_i integer,
    p_stones numeric[],
    p_order integer[],
    p_pours numeric[]
)
RETURNS TABLE(
    order_ids integer[],
    read_ids integer[],
    trace jsonb,
    write_values numeric[],
    final_bowls numeric[]
)
LANGUAGE SQL
IMMUTABLE
STRICT
AS $$
    WITH RECURSIVE order_guard AS MATERIALIZED (
        SELECT pastafari_sql_tamil.order_patch_from_value_patch08(p_drop) AS expected_order
        WHERE p_drop = trunc(p_drop)
          AND p_drop <> 'NaN'::numeric
          AND p_drop >= 1
          AND p_drop <= 170141183460469231731687303715884105727::numeric
    ),
    valid_input AS MATERIALIZED (
        SELECT 1 AS ok
        FROM order_guard g
        WHERE p_i BETWEEN 1 AND 46
          AND array_ndims(p_bowls)=1
          AND array_lower(p_bowls,1)=1
          AND array_length(p_bowls,1)=6
          AND NOT EXISTS (SELECT 1 FROM unnest(p_bowls) AS u(v) WHERE v IS NULL)
          AND array_ndims(p_stones)=1
          AND array_lower(p_stones,1)=1
          AND array_length(p_stones,1)=5
          AND NOT EXISTS (SELECT 1 FROM unnest(p_stones) AS u(v) WHERE v IS NULL)
          AND array_ndims(p_order)=1
          AND array_lower(p_order,1)=1
          AND array_length(p_order,1)=6
          AND NOT EXISTS (SELECT 1 FROM unnest(p_order) AS u(v) WHERE v IS NULL)
          AND p_order IS NOT DISTINCT FROM g.expected_order
          AND array_ndims(p_pours)=1
          AND array_lower(p_pours,1)=1
          AND array_length(p_pours,1)=6
          AND NOT EXISTS (SELECT 1 FROM unnest(p_pours) AS u(v) WHERE v IS NULL)
          AND p_pours[4]=0
          AND p_pours[5]=0
          AND p_pours[6]=0
    ),
    walk(position,bowls,trace,writes) AS (
        SELECT 0::integer,p_bowls,'[]'::jsonb,ARRAY[]::numeric[]
        FROM valid_input
        UNION ALL
        SELECT
            w.position+1,
            ARRAY(
                SELECT CASE
                    WHEN g.bowl_id=ix.id THEN wr.write_value
                    ELSE w.bowls[g.bowl_id]
                END
                FROM generate_series(1,6) AS g(bowl_id)
                ORDER BY g.bowl_id
            ),
            w.trace || jsonb_build_array(jsonb_build_object(
                'position',w.position+1,
                'id',ix.id,
                'prev',ix.prev_id,
                'next',ix.next_id,
                'id_value',w.bowls[ix.id],
                'prev_value',w.bowls[ix.prev_id],
                'next_value',w.bowls[ix.next_id],
                'pour',p_pours[w.position+1],
                'drop',p_drop,
                'stone_kind',ix.stone_kind,
                'stone',p_stones[ix.stone_kind],
                's',calc.s,
                'write_value',wr.write_value
            )),
            array_append(w.writes,wr.write_value)
        FROM walk w
        CROSS JOIN LATERAL (
            SELECT
                p_order[w.position+1] AS id,
                p_order[1+mod(w.position-1+6,6)] AS prev_id,
                p_order[1+mod(w.position+1,6)] AS next_id,
                CASE w.position+1
                    WHEN 1 THEN 1
                    WHEN 2 THEN 2
                    WHEN 3 THEN 3
                    WHEN 4 THEN 4
                    WHEN 5 THEN 5
                    ELSE 1
                END AS stone_kind
        ) AS ix
        CROSS JOIN LATERAL (
            SELECT
                  w.bowls[ix.id]
                + 2*w.bowls[ix.prev_id]
                + 3*w.bowls[ix.next_id]
                + p_pours[w.position+1]
                + p_drop
                + p_stones[ix.stone_kind] AS s
        ) AS calc
        CROSS JOIN LATERAL (
            SELECT pastafari_sql_tamil.save_value(
                calc.s*calc.s
                + 5*w.bowls[ix.prev_id]*w.bowls[ix.next_id]
                + p_i*(w.position+1)
            ) AS write_value
        ) AS wr
        WHERE w.position<6
    )
    SELECT p_order,p_order,w.trace,w.writes,w.bowls
    FROM walk w
    WHERE w.position=6
$$;
