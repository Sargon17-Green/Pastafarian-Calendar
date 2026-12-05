-- Independent reference only; candidate_prod never loads this file.
CREATE TEMP TABLE patch09_edge_expected AS
WITH edge_values(raw_drop) AS (
    VALUES
      (0::numeric),
      (1::numeric),
      (720::numeric),
      (721::numeric),
      (1440::numeric),
      (1441::numeric),
      (1000000000000000000000000000000::numeric),
      (170141183460469231731687303715884105726::numeric),
      (170141183460469231731687303715884105727::numeric)
)
SELECT
    raw_drop,
    pastafari_sql_tamil_test.bowl_order_from_drop(raw_drop) AS normative_order
FROM edge_values;

SELECT 1/((count(*)=9
    AND count(DISTINCT raw_drop)=9
    AND bool_and(cardinality(normative_order)=6)
    AND bool_and(array_length(normative_order,1)=6)
)::integer) AS patch09_edge_oracle_9_of_9
FROM patch09_edge_expected;

\copy (SELECT raw_drop,normative_order FROM patch09_edge_expected ORDER BY raw_drop) TO '/evidence/patch09_edge_expected.csv' CSV HEADER
