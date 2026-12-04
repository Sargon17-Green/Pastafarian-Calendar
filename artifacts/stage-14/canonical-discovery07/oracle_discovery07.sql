-- Reference DB only. Read the independent branch normative table and recurrence.
-- Fixtures are synthetic distinct inputs, plus the previously frozen real cases.
CREATE TEMP TABLE discovery07_normative_rows AS
SELECT g,ARRAY[
 pastafari_sql_tamil_test.visible_grind_coeff(g,1),
 pastafari_sql_tamil_test.visible_grind_coeff(g,2),
 pastafari_sql_tamil_test.visible_grind_coeff(g,3),
 pastafari_sql_tamil_test.visible_grind_coeff(g,4),
 pastafari_sql_tamil_test.visible_grind_kind(g)] AS row_value
FROM generate_series(1,11) g;
SELECT 1/((count(*)=11 AND count(DISTINCT row_value)=11
 AND bool_and(cardinality(row_value)=5 AND array_position(row_value,NULL::integer) IS NULL))::integer)
 AS discovery07_normative_rows_11 FROM discovery07_normative_rows;
\copy (SELECT * FROM discovery07_normative_rows ORDER BY g) TO '/evidence/discovery07_normative_rows.csv' CSV HEADER

-- Compute canonical and shifted traces independently of candidate lookup;
-- use only reference table functions and SAVE. Stop shifted lane at 10;
-- the absent next row is a separate domain observation, not an invented value.
CREATE TEMP TABLE discovery07_expected_trace AS
WITH RECURSIVE f(case_id,seed,p1,p3,p7,stones) AS (
 VALUES ('a',2::numeric,3::numeric,5::numeric,7::numeric,ARRAY[11,13,17,19,23]::numeric[]),
        ('b',29::numeric,31::numeric,37::numeric,41::numeric,ARRAY[43,47,53,59,61]::numeric[])
), lanes AS (
 SELECT f.*,shift FROM f CROSS JOIN (VALUES(0),(1)) l(shift)
), chain(case_id,shift,g,x,p1,p3,p7,stones) AS (
 SELECT case_id,shift,0,seed,p1,p3,p7,stones FROM lanes
 UNION ALL
 SELECT c.case_id,c.shift,c.g+1,
 pastafari_sql_tamil_test.save_value(
 c.x*c.x+r.row_value[1]*c.x+r.row_value[2]*c.p1+
 r.row_value[3]*c.p3+r.row_value[4]*c.p7+c.stones[r.row_value[5]]),
 c.p1,c.p3,c.p7,c.stones
 FROM chain c JOIN discovery07_normative_rows r ON r.g=c.g+1+c.shift
 WHERE c.g<11
)
SELECT case_id,shift,g,x FROM chain WHERE g>0;
SELECT 1/((count(*)=42 AND bool_and(x IS NOT NULL))::integer)
 AS discovery07_normative_trace_42 FROM discovery07_expected_trace;
\copy (SELECT * FROM discovery07_expected_trace ORDER BY case_id,shift,g) TO '/evidence/discovery07_expected_trace.csv' CSV HEADER
