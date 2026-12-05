-- Stage20's independent PL/pgSQL frozen-snapshot result is the Stage21 reference.
SELECT 1/((count(*)=720
    AND count(DISTINCT rank1)=720
    AND bool_and(jsonb_array_length(expected_trace)=6)
    AND bool_and(cardinality(expected_writes)=6)
    AND bool_and(cardinality(expected_final_bowls)=6)
)::integer) AS patch10_oracle_synthetic_720_of_720
FROM patch10_synthetic_input;

SELECT count(*) FILTER (
    WHERE expected_final_bowls IS DISTINCT FROM legacy_final_bowls
) AS patch10_oracle_synthetic_legacy_final_red_rows
FROM patch10_synthetic_input;

SELECT count(*) FILTER (
    WHERE expected_trace IS DISTINCT FROM legacy_trace
) AS patch10_oracle_synthetic_legacy_trace_red_rows
FROM patch10_synthetic_input;

SELECT min(g.position) AS patch10_oracle_synthetic_first_legacy_divergence_position
FROM patch10_synthetic_input e
CROSS JOIN generate_series(1,6) AS g(position)
WHERE e.expected_trace->(g.position-1) IS DISTINCT FROM e.legacy_trace->(g.position-1);

WITH first_diff AS (
    SELECT rank1,min(g.position) AS first_position
    FROM patch10_synthetic_input e
    CROSS JOIN generate_series(1,6) AS g(position)
    WHERE e.expected_trace->(g.position-1) IS DISTINCT FROM e.legacy_trace->(g.position-1)
    GROUP BY rank1
)
SELECT 1/((count(*)=720 AND bool_and(first_position=2))::integer) AS patch10_oracle_synthetic_first_divergence_position_2
FROM first_diff;

SELECT 1/((count(*) FILTER (
    WHERE expected_final_bowls IS DISTINCT FROM legacy_final_bowls
)=720)::integer) AS patch10_oracle_synthetic_legacy_red_preserved_720_of_720
FROM patch10_synthetic_input;

SELECT 1/((count(*) FILTER (
    WHERE expected_trace IS DISTINCT FROM legacy_trace
)=720)::integer) AS patch10_oracle_synthetic_trace_red_preserved_720_of_720
FROM patch10_synthetic_input;

SELECT 1/((count(*)=184
    AND count(DISTINCT case_id)=4
    AND count(DISTINCT (case_id,drop_index))=184
    AND bool_and(jsonb_array_length(expected_trace)=6)
    AND bool_and(cardinality(expected_writes)=6)
    AND bool_and(cardinality(expected_final_bowls)=6)
)::integer) AS patch10_oracle_real_184_of_184
FROM patch10_real_input;

SELECT count(*) FILTER (
    WHERE expected_final_bowls IS DISTINCT FROM legacy_final_bowls
) AS patch10_oracle_real_legacy_final_red_rows
FROM patch10_real_input;

SELECT count(*) FILTER (
    WHERE expected_trace IS DISTINCT FROM legacy_trace
) AS patch10_oracle_real_legacy_trace_red_rows
FROM patch10_real_input;

SELECT min(g.position) AS patch10_oracle_real_first_legacy_divergence_position
FROM patch10_real_input e
CROSS JOIN generate_series(1,6) AS g(position)
WHERE e.expected_trace->(g.position-1) IS DISTINCT FROM e.legacy_trace->(g.position-1);

WITH first_diff AS (
    SELECT case_id,drop_index,min(g.position) AS first_position
    FROM patch10_real_input e
    CROSS JOIN generate_series(1,6) AS g(position)
    WHERE e.expected_trace->(g.position-1) IS DISTINCT FROM e.legacy_trace->(g.position-1)
    GROUP BY case_id,drop_index
)
SELECT 1/((count(*)=184 AND bool_and(first_position=2))::integer) AS patch10_oracle_real_first_divergence_position_2
FROM first_diff;

SELECT 1/((count(*) FILTER (
    WHERE expected_final_bowls IS DISTINCT FROM legacy_final_bowls
)=184)::integer) AS patch10_oracle_real_legacy_red_preserved_184_of_184
FROM patch10_real_input;

SELECT 1/((count(*) FILTER (
    WHERE expected_trace IS DISTINCT FROM legacy_trace
)=184)::integer) AS patch10_oracle_real_trace_red_preserved_184_of_184
FROM patch10_real_input;

\copy (SELECT rank1,raw_drop,stone_index,old_bowls,order_ids,stones,pours,expected_trace,expected_writes,expected_final_bowls,legacy_trace,legacy_writes,legacy_final_bowls FROM patch10_synthetic_input ORDER BY rank1) TO '/evidence/patch10_synthetic_expected.csv' CSV HEADER
\copy (SELECT case_id,drop_index,raw_drop,stone_index,old_bowls,order_ids,stones,pours,expected_trace,expected_writes,expected_final_bowls,legacy_trace,legacy_writes,legacy_final_bowls FROM patch10_real_input ORDER BY case_id,drop_index) TO '/evidence/patch10_real_expected.csv' CSV HEADER
