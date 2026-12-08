\set ON_ERROR_STOP on
-- Run in the same psql session after the accepted Stage32 fixture/test.
CREATE TEMP TABLE patch16_prior_definitions AS
SELECT p.oid, pg_get_functiondef(p.oid) AS definition
FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
WHERE n.nspname='pastafari_sql_tamil' AND p.prokind='f';
\ir 33_canonical_patch16.sql
CREATE TEMP TABLE patch16_actual AS
SELECT a.label,c.* FROM discovery16_arrays a
CROSS JOIN LATERAL pastafari_sql_tamil.year_candidates_patch16(a.days) c;
CREATE TEMP TABLE patch16_expected AS
SELECT a.label,a.pos AS open_pos,b.pos AS close_pos,b.pos-a.pos AS gap_count,b.day-a.day AS day_length
FROM discovery16_points a JOIN discovery16_points b ON a.label=b.label AND b.pos>a.pos
WHERE b.pos-a.pos>=6 AND b.day-a.day BETWEEN 252 AND 5778;
SELECT 1/((count(*)=64 AND NOT EXISTS(SELECT * FROM patch16_actual EXCEPT ALL SELECT * FROM patch16_expected)
AND NOT EXISTS(SELECT * FROM patch16_expected EXCEPT ALL SELECT * FROM patch16_actual))::integer) AS patch16_exact_green FROM patch16_actual;
SELECT 1/((count(*)=67 AND (SELECT count(*) FROM (SELECT * FROM discovery16_legacy EXCEPT ALL SELECT * FROM patch16_actual) q)=3
AND NOT EXISTS(SELECT * FROM patch16_actual EXCEPT ALL SELECT * FROM discovery16_legacy))::integer) AS patch16_legacy_preserved FROM discovery16_legacy;
SELECT 1/((NOT EXISTS(SELECT * FROM patch16_actual EXCEPT ALL SELECT a.label,c.* FROM discovery16_arrays a CROSS JOIN LATERAL pastafari_sql_tamil.year_candidates_patch16(a.days) c)
AND NOT EXISTS(SELECT a.label,c.* FROM discovery16_arrays a CROSS JOIN LATERAL pastafari_sql_tamil.year_candidates_patch16(a.days) c EXCEPT ALL SELECT * FROM patch16_actual))::integer) AS patch16_repeat_exact;
SELECT 1/((NOT EXISTS(SELECT 1 FROM (VALUES(NULL::numeric[]),(ARRAY[]::numeric[]),(ARRAY[1]::numeric[]),(ARRAY[1,1]::numeric[]),(ARRAY[2,1]::numeric[]),(ARRAY[1,NULL]::numeric[]),(ARRAY[1,1.5]::numeric[]),(ARRAY[1,'NaN'::numeric]),(ARRAY[1,'Infinity'::numeric]),(ARRAY[1,'-Infinity'::numeric]),(ARRAY(SELECT i::numeric FROM generate_series(1,34) s(i))), (ARRAY[[1,2],[3,4]]::numeric[]), ('[0:1]={1,2}'::numeric[])) t(days)
CROSS JOIN LATERAL pastafari_sql_tamil.year_candidates_patch16(t.days)))::integer) AS patch16_invalid_inputs;
SELECT 1/((NOT EXISTS(SELECT 1 FROM patch16_prior_definitions b LEFT JOIN pg_proc p ON p.oid=b.oid WHERE p.oid IS NULL OR pg_get_functiondef(p.oid) IS DISTINCT FROM b.definition))::integer) AS patch16_previous_definitions_unchanged;
SELECT 1/((count(*)=1 AND count(*) FILTER(WHERE p.proname='year_candidates_patch16' AND p.provolatile='i' AND p.proisstrict AND l.lanname='sql')=1)::integer) AS patch16_one_function
FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace JOIN pg_language l ON l.oid=p.prolang WHERE n.nspname='pastafari_sql_tamil' AND p.prokind='f' AND NOT EXISTS(SELECT 1 FROM patch16_prior_definitions b WHERE b.oid=p.oid);
\copy (SELECT * FROM patch16_actual ORDER BY label,open_pos,close_pos) TO '/evidence/patch16_actual.csv' CSV HEADER
