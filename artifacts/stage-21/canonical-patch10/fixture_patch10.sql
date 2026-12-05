-- Stage20's independent baseline oracle supplies both mutable-legacy and frozen-snapshot values.
CREATE TEMP TABLE patch10_synthetic_input AS
SELECT
    rank1,raw_drop,stone_index,old_bowls,order_ids,stones,pours,
    snapshot_trace AS expected_trace,
    snapshot_writes AS expected_writes,
    snapshot_final_bowls AS expected_final_bowls,
    legacy_trace,legacy_writes,legacy_final_bowls
FROM discovery10_synthetic_expected;

SELECT 1/((count(*)=720
    AND count(DISTINCT rank1)=720
    AND bool_and(cardinality(old_bowls)=6)
    AND bool_and(cardinality(order_ids)=6)
    AND bool_and(cardinality(stones)=5)
    AND bool_and(cardinality(pours)=6)
    AND bool_and(jsonb_array_length(expected_trace)=6)
    AND bool_and(cardinality(expected_writes)=6)
    AND bool_and(cardinality(expected_final_bowls)=6)
)::integer) AS patch10_fixture_synthetic_720_of_720
FROM patch10_synthetic_input;

CREATE TEMP TABLE patch10_real_input AS
SELECT
    case_id,drop_index,raw_drop,stone_index,old_bowls,order_ids,stones,pours,
    snapshot_trace AS expected_trace,
    snapshot_writes AS expected_writes,
    snapshot_final_bowls AS expected_final_bowls,
    legacy_trace,legacy_writes,legacy_final_bowls
FROM discovery10_real_expected;

SELECT 1/((count(*)=184
    AND count(DISTINCT case_id)=4
    AND count(DISTINCT (case_id,drop_index))=184
    AND bool_and(cardinality(old_bowls)=6)
    AND bool_and(cardinality(order_ids)=6)
    AND bool_and(cardinality(stones)=5)
    AND bool_and(cardinality(pours)=6)
    AND bool_and(jsonb_array_length(expected_trace)=6)
    AND bool_and(cardinality(expected_writes)=6)
    AND bool_and(cardinality(expected_final_bowls)=6)
)::integer) AS patch10_fixture_real_184_of_184
FROM patch10_real_input;
