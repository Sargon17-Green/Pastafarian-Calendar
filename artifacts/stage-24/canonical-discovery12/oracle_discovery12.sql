-- Independent oracle: locate queried_id in the DROP46 latch and take its circular successor.
CREATE TEMP TABLE discovery12_expected AS
WITH query_ids AS (
 SELECT p.case_id,p.order_at_46_latch,q.queried_id,
        array_position(p.order_at_46_latch,q.queried_id) AS latch_position
 FROM patch11_expected p
 CROSS JOIN generate_series(1,6) q(queried_id)
)
SELECT case_id,queried_id,order_at_46_latch,
       order_at_46_latch[(latch_position % cardinality(order_at_46_latch))+1] AS expected_next_id,
       CASE WHEN queried_id=6 THEN 1 ELSE queried_id+1 END AS legacy_next_id
FROM query_ids;

SELECT 1/((count(*)=24 AND count(DISTINCT (case_id,queried_id))=24)::integer)
 AS discovery12_oracle_24_queries
FROM discovery12_expected;

SELECT 1/((count(*) FILTER (WHERE legacy_next_id=expected_next_id)=5
 AND count(*) FILTER (WHERE legacy_next_id<>expected_next_id)=19)::integer)
 AS discovery12_oracle_red_19_of_24
FROM discovery12_expected;

SELECT 1/((count(*)=4 AND bool_and(
 matches=CASE case_id WHEN 'foundation_equal' THEN 3 WHEN 'before_after' THEN 1
 WHEN 'after_before' THEN 1 WHEN 'modulus_gap' THEN 0 END
 AND mismatches=6-matches))::integer)
 AS discovery12_oracle_case_counts
FROM (
 SELECT case_id,count(*) FILTER (WHERE legacy_next_id=expected_next_id) AS matches,
        count(*) FILTER (WHERE legacy_next_id<>expected_next_id) AS mismatches
 FROM discovery12_expected GROUP BY case_id
) s;

\copy (SELECT * FROM discovery12_expected ORDER BY case_id,queried_id) TO '/evidence/discovery12_expected.csv' CSV HEADER
