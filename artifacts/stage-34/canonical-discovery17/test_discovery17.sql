\set ON_ERROR_STOP on
BEGIN;
SET LOCAL statement_timeout='30s';
CREATE TEMP TABLE prior17 AS SELECT oid,pg_get_functiondef(oid) AS definition FROM pg_proc WHERE pronamespace='pastafari_sql_tamil'::regnamespace AND prokind='f';
\ir 34_canonical_discovery17.sql
CREATE TEMP TABLE points17(label text,pos integer,day numeric);
\copy points17 FROM '/evidence/discovery16_points.csv' CSV HEADER
CREATE TEMP TABLE cases17(label text PRIMARY KEY,days numeric[],c numeric);
INSERT INTO cases17 VALUES
 ('tie',ARRAY[0,42,84,126,168,210,252,294,336,378,420]::numeric[],210),
 ('single',ARRAY[0,42,84,126,168,210,252]::numeric[],210);
INSERT INTO cases17 SELECT 'real',array_agg(day ORDER BY pos),-15055671 FROM points17 WHERE label='real';
CREATE TEMP TABLE actual17 AS SELECT f.label,x.* FROM cases17 f CROSS JOIN LATERAL pastafari_sql_tamil.year5000_legacy_discovery17(f.days,f.c) x;
CREATE TEMP TABLE expected17 AS
SELECT f.label,row_number() OVER(PARTITION BY f.label ORDER BY f.days[b.j]-f.days[a.i],f.days[a.i]) AS candidate_rank,
 a.i AS open_pos,b.j AS close_pos,f.days[b.j]-f.days[a.i] AS day_length
FROM cases17 f CROSS JOIN LATERAL generate_subscripts(f.days,1) a(i)
CROSS JOIN LATERAL generate_subscripts(f.days,1) b(j)
WHERE b.j-a.i>=6 AND f.days[b.j]-f.days[a.i] BETWEEN 252 AND 5778 AND f.days[a.i]<f.c AND f.c<=f.days[b.j];
CREATE TEMP TABLE compare17 AS
SELECT a.label,a.candidate_rank,a.open_pos,a.close_pos,a.day_length,a.source_ord,
 e.open_pos AS expected_open,e.close_pos AS expected_close,
 (a.open_pos,a.close_pos,a.day_length) IS DISTINCT FROM (e.open_pos,e.close_pos,e.day_length) AS differs
FROM actual17 a JOIN expected17 e USING(label,candidate_rank);
SELECT 1/((NOT EXISTS(SELECT label,open_pos,close_pos,day_length FROM actual17 EXCEPT ALL SELECT label,open_pos,close_pos,day_length FROM expected17)
 AND NOT EXISTS(SELECT label,open_pos,close_pos,day_length FROM expected17 EXCEPT ALL SELECT label,open_pos,close_pos,day_length FROM actual17))::integer) AS discovery17_sets_exact;
SELECT 1/((count(*)=15 AND count(*) FILTER(WHERE differs)=12 AND count(*) FILTER(WHERE candidate_rank=1 AND open_pos=5 AND close_pos=11 AND expected_open=1 AND expected_close=7)=1)::integer) AS discovery17_expected_red FROM compare17 WHERE label='tie';
SELECT 1/((count(*)=1 AND NOT bool_or(differs))::integer) AS discovery17_single_green FROM compare17 WHERE label='single';
SELECT 1/((count(*)>0 AND NOT bool_or(differs))::integer) AS discovery17_real_green FROM compare17 WHERE label='real';
SELECT 1/((NOT EXISTS(SELECT * FROM actual17 EXCEPT ALL SELECT f.label,x.* FROM cases17 f CROSS JOIN LATERAL pastafari_sql_tamil.year5000_legacy_discovery17(f.days,f.c) x)
 AND NOT EXISTS(SELECT f.label,x.* FROM cases17 f CROSS JOIN LATERAL pastafari_sql_tamil.year5000_legacy_discovery17(f.days,f.c) x EXCEPT ALL SELECT * FROM actual17))::integer) AS discovery17_repeat_exact;
SELECT 1/((NOT EXISTS(SELECT 1 FROM (VALUES(NULL::numeric),(0.5::numeric),('NaN'::numeric),('Infinity'::numeric),('-Infinity'::numeric)) d(c) CROSS JOIN LATERAL pastafari_sql_tamil.year5000_legacy_discovery17(ARRAY[0,42,84,126,168,210,252]::numeric[],d.c)))::integer) AS discovery17_invalid_day;
SELECT 1/((NOT EXISTS(SELECT 1 FROM prior17 b LEFT JOIN pg_proc p ON p.oid=b.oid WHERE p.oid IS NULL OR pg_get_functiondef(p.oid) IS DISTINCT FROM b.definition))::integer) AS discovery17_prior_unchanged;
SELECT 1/((count(*)=1 AND count(*) FILTER(WHERE p.proname='year5000_legacy_discovery17' AND p.provolatile='i' AND p.proisstrict AND l.lanname='sql')=1)::integer) AS discovery17_one_function FROM pg_proc p JOIN pg_language l ON l.oid=p.prolang WHERE p.pronamespace='pastafari_sql_tamil'::regnamespace AND p.prokind='f' AND NOT EXISTS(SELECT 1 FROM prior17 b WHERE b.oid=p.oid);
SELECT label,count(*) AS total,count(*) FILTER(WHERE differs) AS mismatches FROM compare17 GROUP BY label ORDER BY label;
\copy (SELECT * FROM compare17 ORDER BY label,candidate_rank) TO '/evidence/discovery17_comparison.csv' CSV HEADER
\copy (SELECT * FROM cases17 ORDER BY label) TO '/evidence/discovery17_cases.csv' CSV HEADER
COMMIT;
