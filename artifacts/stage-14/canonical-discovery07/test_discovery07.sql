\set ON_ERROR_STOP on
BEGIN;
CREATE TEMP TABLE discovery07_before AS
SELECT p.oid,pg_get_functiondef(p.oid) AS definition FROM pg_proc p
JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='pastafari_sql_tamil' AND p.prokind='f';
\ir 14_canonical_discovery07.sql
CREATE TEMP TABLE discovery07_normative_rows(g integer PRIMARY KEY,row_value integer[] NOT NULL);
\copy discovery07_normative_rows FROM '/evidence/discovery07_normative_rows.csv' CSV HEADER
CREATE TEMP TABLE discovery07_row_actual AS
SELECT n.g,pastafari_sql_tamil.legacy_grind_row_discovery07(n.g) AS actual,
       n.row_value AS normative,s.row_value AS shifted
FROM generate_series(1,11) g
JOIN discovery07_normative_rows n USING(g)
LEFT JOIN discovery07_normative_rows s ON s.g=n.g+1;
SELECT 1/((count(*)=11 AND bool_and(actual IS NOT DISTINCT FROM shifted)
 AND bool_and(actual IS DISTINCT FROM normative)
 AND count(*) FILTER(WHERE actual IS NULL)=1)::integer) AS discovery07_index_divergence_11
FROM discovery07_row_actual;
SELECT 1/((pastafari_sql_tamil.legacy_grind_row_discovery07(0) =
 (SELECT row_value FROM discovery07_normative_rows WHERE g=1)
 AND pastafari_sql_tamil.legacy_grind_row_discovery07(-1) IS NULL
 AND pastafari_sql_tamil.legacy_grind_row_discovery07(11) IS NULL
 AND pastafari_sql_tamil.legacy_grind_row_discovery07(12) IS NULL
 AND pastafari_sql_tamil.legacy_grind_row_discovery07(NULL) IS NULL)::integer)
 AS discovery07_bounds;
CREATE TEMP TABLE discovery07_expected_trace(case_id text,shift integer,g integer,x numeric NOT NULL,PRIMARY KEY(case_id,shift,g));
\copy discovery07_expected_trace FROM '/evidence/discovery07_expected_trace.csv' CSV HEADER
CREATE TEMP TABLE discovery07_trace_actual AS
WITH f(case_id,seed,p1,p3,p7,stones) AS (
 VALUES ('a',2::numeric,3::numeric,5::numeric,7::numeric,ARRAY[11,13,17,19,23]::numeric[]),
        ('b',29::numeric,31::numeric,37::numeric,41::numeric,ARRAY[43,47,53,59,61]::numeric[])
)
SELECT f.case_id,t.grind,t.grind_row,t.x,n.x AS normative,s.x AS shifted
FROM f CROSS JOIN LATERAL pastafari_sql_tamil.legacy_grind_trace_discovery07(seed,p1,p3,p7,stones) t
JOIN discovery07_expected_trace n ON n.case_id=f.case_id AND n.g=t.grind AND n.shift=0
LEFT JOIN discovery07_expected_trace s ON s.case_id=f.case_id AND s.g=t.grind AND s.shift=1;
SELECT 1/((count(*)=22 AND bool_and(x IS NOT DISTINCT FROM shifted)
 AND count(*) FILTER(WHERE grind=11 AND x IS NULL AND normative IS NOT NULL)=2
 AND count(*) FILTER(WHERE grind<11 AND x IS NOT NULL)=20
 AND count(*) FILTER(WHERE x IS DISTINCT FROM normative)>0)::integer)
 AS discovery07_trace_expected_red FROM discovery07_trace_actual;
-- Actual drop route: run four real first drops, compare to independently
-- archived normative values from the reference lane, not candidate output.
CREATE TEMP TABLE discovery07_real_actual AS
SELECT c.case_id,
 pastafari_sql_tamil.one_visible_drop_discovery07(1,c.counts,ARRAY[]::numeric[],
   pastafari_sql_tamil.hidden_storage_handler05(c.counts)) AS actual,
 pastafari_sql_tamil.one_visible_drop(1,c.counts,ARRAY[]::numeric[]) AS control,
 e.normative_value AS normative
FROM discovery05_case_counts c JOIN discovery05_expected e USING(case_id)
WHERE e.drop_index=1;
SELECT 1/((count(*)=4 AND bool_and(actual IS NULL AND control IS NOT NULL
 AND control=normative))::integer) AS discovery07_real_expected_red_4 FROM discovery07_real_actual;
SELECT 1/((count(*)=(SELECT count(*) FROM discovery07_before)
 AND bool_and(definition=pg_get_functiondef(oid)))::integer)
 AS discovery07_previous_definitions_unchanged FROM discovery07_before;
SELECT 1/((count(*)=3 AND bool_and(p.provolatile='i' AND p.proisstrict AND l.lanname='sql'))::integer)
 AS discovery07_new_functions_3
FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
JOIN pg_language l ON l.oid=p.prolang
WHERE n.nspname='pastafari_sql_tamil' AND p.prokind='f'
AND NOT EXISTS (SELECT 1 FROM discovery07_before b WHERE b.oid=p.oid);
\copy (SELECT * FROM discovery07_row_actual ORDER BY g) TO '/evidence/discovery07_row_actual.csv' CSV HEADER
\copy (SELECT * FROM discovery07_trace_actual ORDER BY case_id,grind) TO '/evidence/discovery07_trace_actual.csv' CSV HEADER
\copy (SELECT * FROM discovery07_real_actual ORDER BY case_id) TO '/evidence/discovery07_real_actual.csv' CSV HEADER
COMMIT;
