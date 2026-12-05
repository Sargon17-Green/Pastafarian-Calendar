-- Independent PL/pgSQL oracle. This file runs only in baseline_ref.
-- It computes both the sequential mutable legacy behavior and the frozen-snapshot comparator.
CREATE OR REPLACE FUNCTION pastafari_sql_tamil_test.stir_reference_discovery10(
    p_bowls numeric[],
    p_drop numeric,
    p_i integer,
    p_stones numeric[],
    p_order integer[],
    p_pours numeric[]
)
RETURNS TABLE(
    legacy_trace jsonb,
    legacy_writes numeric[],
    legacy_final_bowls numeric[],
    snapshot_trace jsonb,
    snapshot_writes numeric[],
    snapshot_final_bowls numeric[]
)
LANGUAGE plpgsql
IMMUTABLE
STRICT
AS $$
DECLARE
    v_mutable numeric[] := p_bowls;
    v_snapshot numeric[] := p_bowls;
    v_pending numeric[] := p_bowls;
    v_position integer;
    v_id integer;
    v_prev integer;
    v_next integer;
    v_stone_kind integer;
    v_s numeric;
    v_write numeric;
    v_snapshot_s numeric;
    v_snapshot_write numeric;
BEGIN
    legacy_trace := '[]'::jsonb;
    legacy_writes := ARRAY[]::numeric[];
    snapshot_trace := '[]'::jsonb;
    snapshot_writes := ARRAY[]::numeric[];

    FOR v_position IN 1..6 LOOP
        v_id := p_order[v_position];
        v_prev := p_order[1 + mod(v_position - 2 + 6,6)];
        v_next := p_order[1 + mod(v_position,6)];
        v_stone_kind := CASE v_position
            WHEN 1 THEN 1
            WHEN 2 THEN 2
            WHEN 3 THEN 3
            WHEN 4 THEN 4
            WHEN 5 THEN 5
            ELSE 1
        END;

        v_s :=
              v_mutable[v_id]
            + 2*v_mutable[v_prev]
            + 3*v_mutable[v_next]
            + p_pours[v_position]
            + p_drop
            + p_stones[v_stone_kind];

        v_write := pastafari_sql_tamil_test.save_value(
            v_s*v_s
            + 5*v_mutable[v_prev]*v_mutable[v_next]
            + p_i*v_position
        );

        legacy_trace := legacy_trace || jsonb_build_array(jsonb_build_object(
            'position',v_position,
            'id',v_id,
            'prev',v_prev,
            'next',v_next,
            'id_value',v_mutable[v_id],
            'prev_value',v_mutable[v_prev],
            'next_value',v_mutable[v_next],
            'pour',p_pours[v_position],
            'drop',p_drop,
            'stone_kind',v_stone_kind,
            'stone',p_stones[v_stone_kind],
            's',v_s,
            'write_value',v_write
        ));
        legacy_writes := array_append(legacy_writes,v_write);
        v_mutable[v_id] := v_write;

        v_snapshot_s :=
              v_snapshot[v_id]
            + 2*v_snapshot[v_prev]
            + 3*v_snapshot[v_next]
            + p_pours[v_position]
            + p_drop
            + p_stones[v_stone_kind];

        v_snapshot_write := pastafari_sql_tamil_test.save_value(
            v_snapshot_s*v_snapshot_s
            + 5*v_snapshot[v_prev]*v_snapshot[v_next]
            + p_i*v_position
        );

        snapshot_trace := snapshot_trace || jsonb_build_array(jsonb_build_object(
            'position',v_position,
            'id',v_id,
            'prev',v_prev,
            'next',v_next,
            'id_value',v_snapshot[v_id],
            'prev_value',v_snapshot[v_prev],
            'next_value',v_snapshot[v_next],
            'pour',p_pours[v_position],
            'drop',p_drop,
            'stone_kind',v_stone_kind,
            'stone',p_stones[v_stone_kind],
            's',v_snapshot_s,
            'write_value',v_snapshot_write
        ));
        snapshot_writes := array_append(snapshot_writes,v_snapshot_write);
        v_pending[v_id] := v_snapshot_write;
    END LOOP;

    legacy_final_bowls := v_mutable;
    snapshot_final_bowls := v_pending;
    RETURN NEXT;
END;
$$;

CREATE TEMP TABLE discovery10_synthetic_expected AS
SELECT
    i.*,
    o.legacy_trace,
    o.legacy_writes,
    o.legacy_final_bowls,
    o.snapshot_trace,
    o.snapshot_writes,
    o.snapshot_final_bowls
FROM discovery10_synthetic_input i
CROSS JOIN LATERAL pastafari_sql_tamil_test.stir_reference_discovery10(
    i.old_bowls,i.raw_drop,i.stone_index,i.stones,i.order_ids,i.pours
) o;

CREATE TEMP TABLE discovery10_real_expected AS
SELECT
    i.*,
    o.legacy_trace,
    o.legacy_writes,
    o.legacy_final_bowls,
    o.snapshot_trace,
    o.snapshot_writes,
    o.snapshot_final_bowls
FROM discovery10_real_input i
CROSS JOIN LATERAL pastafari_sql_tamil_test.stir_reference_discovery10(
    i.old_bowls,i.raw_drop,i.stone_index,i.stones,i.order_ids,i.pours
) o;

SELECT 1/((count(*)=720
    AND count(DISTINCT rank1)=720
    AND bool_and(jsonb_array_length(legacy_trace)=6)
    AND bool_and(cardinality(legacy_writes)=6)
    AND bool_and(cardinality(legacy_final_bowls)=6)
    AND bool_and(cardinality(snapshot_final_bowls)=6)
)::integer) AS discovery10_oracle_synthetic_720_of_720
FROM discovery10_synthetic_expected;

SELECT count(*) FILTER (
    WHERE legacy_final_bowls IS DISTINCT FROM snapshot_final_bowls
) AS discovery10_oracle_synthetic_final_red_rows
FROM discovery10_synthetic_expected;

SELECT count(*) FILTER (
    WHERE legacy_trace IS DISTINCT FROM snapshot_trace
) AS discovery10_oracle_synthetic_trace_red_rows
FROM discovery10_synthetic_expected;

SELECT min(g.position) AS discovery10_oracle_synthetic_first_trace_divergence_position
FROM discovery10_synthetic_expected e
CROSS JOIN generate_series(1,6) AS g(position)
WHERE e.legacy_trace->(g.position-1) IS DISTINCT FROM e.snapshot_trace->(g.position-1);

SELECT 1/((count(*) FILTER (
    WHERE legacy_final_bowls IS DISTINCT FROM snapshot_final_bowls
)>0)::integer) AS discovery10_oracle_synthetic_expected_red_observed
FROM discovery10_synthetic_expected;

SELECT 1/((count(*)=184
    AND count(DISTINCT case_id)=4
    AND count(DISTINCT (case_id,drop_index))=184
    AND bool_and(jsonb_array_length(legacy_trace)=6)
    AND bool_and(cardinality(legacy_writes)=6)
    AND bool_and(cardinality(legacy_final_bowls)=6)
    AND bool_and(cardinality(snapshot_final_bowls)=6)
)::integer) AS discovery10_oracle_real_184_of_184
FROM discovery10_real_expected;

SELECT count(*) FILTER (
    WHERE legacy_final_bowls IS DISTINCT FROM snapshot_final_bowls
) AS discovery10_oracle_real_final_red_rows
FROM discovery10_real_expected;

SELECT count(*) FILTER (
    WHERE legacy_trace IS DISTINCT FROM snapshot_trace
) AS discovery10_oracle_real_trace_red_rows
FROM discovery10_real_expected;

SELECT min(g.position) AS discovery10_oracle_real_first_trace_divergence_position
FROM discovery10_real_expected e
CROSS JOIN generate_series(1,6) AS g(position)
WHERE e.legacy_trace->(g.position-1) IS DISTINCT FROM e.snapshot_trace->(g.position-1);

SELECT 1/((count(*) FILTER (
    WHERE legacy_final_bowls IS DISTINCT FROM snapshot_final_bowls
)>0)::integer) AS discovery10_oracle_real_expected_red_observed
FROM discovery10_real_expected;

\copy (SELECT rank1,raw_drop,stone_index,old_bowls,order_ids,stones,pours,legacy_trace,legacy_writes,legacy_final_bowls,snapshot_trace,snapshot_writes,snapshot_final_bowls FROM discovery10_synthetic_expected ORDER BY rank1) TO '/evidence/discovery10_synthetic_expected.csv' CSV HEADER
\copy (SELECT case_id,drop_index,raw_drop,stone_index,old_bowls,order_ids,stones,pours,legacy_trace,legacy_writes,legacy_final_bowls,snapshot_trace,snapshot_writes,snapshot_final_bowls FROM discovery10_real_expected ORDER BY case_id,drop_index) TO '/evidence/discovery10_real_expected.csv' CSV HEADER
