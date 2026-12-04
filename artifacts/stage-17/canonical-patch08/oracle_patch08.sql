-- Independent reference database only.
-- The Stage16 expected-RED lane is retained alongside the normative oracle.
CREATE TEMP TABLE patch08_rank_expected AS
SELECT v::numeric AS raw_value,
       pastafari_sql_tamil_test.bowl_order_from_drop(v::numeric) AS normative,
       CASE WHEN v BETWEEN 1 AND 719
            THEN pastafari_sql_tamil_test.bowl_order_from_number((v+1)::integer)
            ELSE NULL::integer[]
       END AS stage16_legacy_expected
FROM generate_series(1,720) AS g(v);

SELECT 1/((count(*)=720
    AND count(DISTINCT raw_value)=720
    AND count(DISTINCT normative)=720
    AND count(*) FILTER (WHERE stage16_legacy_expected IS NULL)=1
    AND bool_and(cardinality(normative)=6)
)::integer) AS patch08_normative_rank_720_of_720
FROM patch08_rank_expected;

CREATE TEMP TABLE patch08_real_expected AS
SELECT case_id,drop_index,normative_value AS raw_value,
       pastafari_sql_tamil_test.bowl_order_from_drop(normative_value) AS normative,
       CASE WHEN normative_value=trunc(normative_value)
                  AND normative_value BETWEEN 1 AND 719
            THEN pastafari_sql_tamil_test.bowl_order_from_number((normative_value+1)::integer)
            ELSE NULL::integer[]
       END AS stage16_legacy_expected
FROM discovery05_expected;

SELECT 1/((count(*)=184
    AND count(DISTINCT case_id)=4
    AND count(DISTINCT drop_index)=46
    AND bool_and(raw_value BETWEEN 1 AND 170141183460469231731687303715884105727::numeric)
    AND bool_and(normative IS NOT NULL AND cardinality(normative)=6)
)::integer) AS patch08_normative_real_184_of_184
FROM patch08_real_expected;

CREATE TEMP TABLE patch08_edge_expected AS
WITH edge_values(raw_value) AS (
    VALUES
      (721::numeric),
      (1440::numeric),
      (1441::numeric),
      (1000000000000000000000000000000::numeric),
      (170141183460469231731687303715884105726::numeric),
      (170141183460469231731687303715884105727::numeric)
)
SELECT raw_value,
       pastafari_sql_tamil_test.bowl_order_from_drop(raw_value) AS normative,
       NULL::integer[] AS stage16_legacy_expected
FROM edge_values;

SELECT 1/((count(*)=6
    AND bool_and(normative IS NOT NULL AND cardinality(normative)=6)
    AND bool_and(stage16_legacy_expected IS NULL)
)::integer) AS patch08_edge_oracle_6_of_6
FROM patch08_edge_expected;

\copy (SELECT * FROM patch08_rank_expected ORDER BY raw_value) TO '/evidence/patch08_rank_expected.csv' CSV HEADER
\copy (SELECT * FROM patch08_real_expected ORDER BY case_id,drop_index) TO '/evidence/patch08_real_expected.csv' CSV HEADER
\copy (SELECT * FROM patch08_edge_expected ORDER BY raw_value) TO '/evidence/patch08_edge_expected.csv' CSV HEADER
