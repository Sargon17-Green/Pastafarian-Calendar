\set ON_ERROR_STOP on
\timing on
BEGIN;
SET LOCAL statement_timeout='30s';
CREATE TEMP TABLE patch17_prior AS SELECT oid,pg_get_functiondef(oid) AS definition FROM pg_proc WHERE pronamespace='pastafari_sql_tamil'::regnamespace AND prokind='f';
\ir 35_canonical_patch17.sql
CREATE TEMP TABLE p17_cases(label text PRIMARY KEY,days numeric[],c numeric);
\copy p17_cases FROM '/evidence/discovery17_cases.csv' CSV HEADER
INSERT INTO p17_cases
SELECT 'grid_'||n||'_'||c, ARRAY(SELECT (i*42)::numeric FROM generate_series(0,n) i),c*42
FROM generate_series(6,32) n CROSS JOIN LATERAL generate_series(1,n) c;
INSERT INTO p17_cases VALUES ('empty',ARRAY[0,42,84,126,168,210]::numeric[],210),('outside',ARRAY[0,42,84,126,168,210,252]::numeric[],0);
CREATE TEMP TABLE p17_expected AS
SELECT f.label,row_number() OVER(PARTITION BY f.label ORDER BY f.days[b.j]-f.days[a.i],f.days[a.i]) AS candidate_rank,
 a.i AS open_pos,b.j AS close_pos,f.days[b.j]-f.days[a.i] AS day_length
FROM p17_cases f CROSS JOIN LATERAL generate_subscripts(f.days,1) a(i)
CROSS JOIN LATERAL generate_subscripts(f.days,1) b(j)
WHERE b.j-a.i>=6 AND f.days[b.j]-f.days[a.i] BETWEEN 252 AND 5778 AND f.days[a.i]<f.c AND f.c<=f.days[b.j];
CREATE TEMP TABLE p17_legacy AS SELECT f.label,x.* FROM p17_cases f CROSS JOIN LATERAL pastafari_sql_tamil.year5000_legacy_discovery17(f.days,f.c) x;
CREATE TEMP TABLE p17_actual AS SELECT f.label,x.* FROM p17_cases f CROSS JOIN LATERAL pastafari_sql_tamil.year5000_rank_patch17(f.days,f.c) x;
-- வரிசை விசைகளைப் பூட்டி, தற்காலிக அட்டவணைகளின் புள்ளிவிவரங்களை உருவாக்குதல்.
CREATE UNIQUE INDEX ON p17_expected(label,candidate_rank);
CREATE UNIQUE INDEX ON p17_legacy(label,candidate_rank);
CREATE UNIQUE INDEX ON p17_actual(label,candidate_rank);
ANALYZE p17_expected;
ANALYZE p17_legacy;
ANALYZE p17_actual;
SELECT 1/((NOT EXISTS(SELECT label,candidate_rank,open_pos,close_pos,day_length FROM p17_actual EXCEPT ALL SELECT * FROM p17_expected)
 AND NOT EXISTS(SELECT * FROM p17_expected EXCEPT ALL SELECT label,candidate_rank,open_pos,close_pos,day_length FROM p17_actual))::integer) AS patch17_all_green;
SELECT 1/((NOT EXISTS(SELECT label,open_pos,close_pos,day_length,source_ord FROM p17_actual EXCEPT ALL SELECT label,open_pos,close_pos,day_length,source_ord FROM p17_legacy)
 AND NOT EXISTS(SELECT label,open_pos,close_pos,day_length,source_ord FROM p17_legacy EXCEPT ALL SELECT label,open_pos,close_pos,day_length,source_ord FROM p17_actual))::integer) AS patch17_members_preserved;
-- ஒவ்வொரு தரவரிசையின் நீளமும் இரு திசைத் தொகுப்பு ஒப்பீட்டில் சமமாக இருக்க வேண்டும்.
SELECT 1/((NOT EXISTS(SELECT label,candidate_rank,day_length FROM p17_actual EXCEPT ALL SELECT label,candidate_rank,day_length FROM p17_legacy)
 AND NOT EXISTS(SELECT label,candidate_rank,day_length FROM p17_legacy EXCEPT ALL SELECT label,candidate_rank,day_length FROM p17_actual))::integer) AS patch17_only_equal_length_runs;
SELECT 1/((count(*)=15 AND count(*) FILTER(WHERE (a.open_pos,a.close_pos) IS DISTINCT FROM (b.open_pos,b.close_pos))=12)::integer) AS patch17_legacy_red_retained FROM p17_actual a JOIN p17_legacy b USING(label,candidate_rank) WHERE a.label='tie';
SELECT 1/((NOT EXISTS(SELECT 1 FROM patch17_prior b LEFT JOIN pg_proc p ON p.oid=b.oid WHERE p.oid IS NULL OR pg_get_functiondef(p.oid) IS DISTINCT FROM b.definition))::integer) AS patch17_prior_unchanged;
SELECT 1/((count(*)=1 AND count(*) FILTER(WHERE p.proname='year5000_rank_patch17' AND p.provolatile='i' AND p.proisstrict AND l.lanname='sql')=1)::integer) AS patch17_one_function FROM pg_proc p JOIN pg_language l ON l.oid=p.prolang WHERE p.pronamespace='pastafari_sql_tamil'::regnamespace AND p.prokind='f' AND NOT EXISTS(SELECT 1 FROM patch17_prior b WHERE b.oid=p.oid);
SELECT 1/((NOT EXISTS(SELECT * FROM p17_actual EXCEPT ALL SELECT f.label,x.* FROM p17_cases f CROSS JOIN LATERAL pastafari_sql_tamil.year5000_rank_patch17(f.days,f.c) x)
 AND NOT EXISTS(SELECT f.label,x.* FROM p17_cases f CROSS JOIN LATERAL pastafari_sql_tamil.year5000_rank_patch17(f.days,f.c) x EXCEPT ALL SELECT * FROM p17_actual))::integer) AS patch17_repeat_exact;
SELECT 1/((NOT EXISTS(SELECT 1 FROM (VALUES(NULL::numeric),(0.5::numeric),('NaN'::numeric),('Infinity'::numeric),('-Infinity'::numeric)) d(c) CROSS JOIN LATERAL pastafari_sql_tamil.year5000_rank_patch17(ARRAY[0,42,84,126,168,210,252]::numeric[],d.c)))::integer) AS patch17_invalid_day;
SELECT count(*) AS patch17_cases FROM p17_cases;
SELECT count(*) AS patch17_positions FROM p17_actual;
\copy (SELECT * FROM p17_cases ORDER BY label) TO '/evidence/patch17_cases.csv' CSV HEADER
\copy (SELECT * FROM p17_actual ORDER BY label,candidate_rank) TO '/evidence/patch17_actual.csv' CSV HEADER
\copy (SELECT * FROM p17_legacy ORDER BY label,candidate_rank) TO '/evidence/patch17_legacy.csv' CSV HEADER
COMMIT;
