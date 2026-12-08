\set ON_ERROR_STOP on
-- ஏற்கப்பட்ட கட்டம் 32 சோதனையின் அதே அமர்வில் இயக்குக.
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

CREATE TEMP TABLE patch16_edge_fixtures(label text PRIMARY KEY,n integer,total integer,origin numeric);
INSERT INTO patch16_edge_fixtures VALUES ('two',1,42,0),('sixpoints',5,100,0),('floor251',6,251,0),('floor252',6,252,0),('ceiling5778',6,5778,0),('ceiling5779',6,5779,0),('ceiling5780',6,5780,0),('ceiling5781',6,5781,0),('ceiling5782',6,5782,0),('max33',32,16000,0),('wide_positive',7,5778,1000000000000000000000000000000),('wide_negative',7,5778,-1000000000000000000000000000000);
CREATE TEMP TABLE patch16_edge_points AS
SELECT f.label,i+1 AS pos,f.origin+i*(f.total/f.n)+least(i,f.total%f.n) AS day FROM patch16_edge_fixtures f CROSS JOIN LATERAL generate_series(0,f.n) s(i);
CREATE TEMP TABLE patch16_edge_arrays AS SELECT label,array_agg(day ORDER BY pos) AS days FROM patch16_edge_points GROUP BY label;
CREATE TEMP TABLE patch16_edge_actual AS SELECT a.label,c.* FROM patch16_edge_arrays a CROSS JOIN LATERAL pastafari_sql_tamil.year_candidates_patch16(a.days) c;
CREATE TEMP TABLE patch16_edge_expected AS SELECT a.label,a.pos AS open_pos,b.pos AS close_pos,b.pos-a.pos AS gap_count,b.day-a.day AS day_length FROM patch16_edge_points a JOIN patch16_edge_points b ON a.label=b.label AND b.pos>a.pos WHERE b.pos-a.pos>=6 AND b.day-a.day BETWEEN 252 AND 5778;
SELECT 1/((NOT EXISTS(SELECT * FROM patch16_edge_actual EXCEPT ALL SELECT * FROM patch16_edge_expected) AND NOT EXISTS(SELECT * FROM patch16_edge_expected EXCEPT ALL SELECT * FROM patch16_edge_actual))::integer) AS patch16_edges_exact;
SELECT 1/((NOT EXISTS(SELECT 1 FROM (VALUES ('[0:6]={0,42,84,126,168,210,252}'::numeric[]),(ARRAY[[0,42,84,126],[168,210,252,294]]::numeric[])) t(days) CROSS JOIN LATERAL pastafari_sql_tamil.year_candidates_patch16(t.days)))::integer) AS patch16_invalid_shape_strong;
SELECT 1/((NOT EXISTS(SELECT * FROM discovery16_legacy EXCEPT ALL SELECT a.label,c.* FROM discovery16_arrays a CROSS JOIN LATERAL pastafari_sql_tamil.legacy_year_candidates_discovery16(a.days) c) AND NOT EXISTS(SELECT a.label,c.* FROM discovery16_arrays a CROSS JOIN LATERAL pastafari_sql_tamil.legacy_year_candidates_discovery16(a.days) c EXCEPT ALL SELECT * FROM discovery16_legacy))::integer) AS patch16_historical_repeat;
\copy (SELECT * FROM patch16_edge_points ORDER BY label,pos) TO '/evidence/patch16_edge_points.csv' CSV HEADER
\copy (SELECT * FROM patch16_edge_actual ORDER BY label,open_pos,close_pos) TO '/evidence/patch16_edge_actual.csv' CSV HEADER
