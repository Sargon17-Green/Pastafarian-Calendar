-- Carry forward the independent circular-successor oracle from DISCOVERY12.
CREATE TEMP TABLE patch12_expected AS
SELECT case_id,queried_id,order_at_46_latch,expected_next_id,legacy_next_id
FROM discovery12_expected;

SELECT 1/((count(*)=24 AND count(DISTINCT (case_id,queried_id))=24)::integer)
 AS patch12_oracle_24_queries
FROM patch12_expected;

SELECT 1/((count(*) FILTER (WHERE expected_next_id IS NOT NULL)=24)::integer)
 AS patch12_oracle_selected_24_of_24
FROM patch12_expected;

SELECT 1/((count(*) FILTER (WHERE legacy_next_id=expected_next_id)=5
 AND count(*) FILTER (WHERE legacy_next_id<>expected_next_id)=19)::integer)
 AS patch12_oracle_legacy_mismatch_19_of_24
FROM patch12_expected;

\copy (SELECT * FROM patch12_expected ORDER BY case_id,queried_id) TO '/evidence/patch12_expected.csv' CSV HEADER
