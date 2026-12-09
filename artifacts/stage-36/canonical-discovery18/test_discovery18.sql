\set ON_ERROR_STOP on
\timing on
BEGIN;
SET LOCAL statement_timeout='120s';
CREATE TEMP TABLE prior18 AS SELECT oid,pg_get_functiondef(oid) AS definition FROM pg_proc WHERE pronamespace='pastafari_sql_tamil'::regnamespace AND prokind='f';
\ir 36_canonical_discovery18.sql
CREATE TEMP TABLE years18(label text,yr numeric,o numeric,k numeric,PRIMARY KEY(label,yr),CHECK(k-o BETWEEN 252 AND 5778));
INSERT INTO years18 VALUES ('synthetic',4998,-1800,-1000),('synthetic',4999,-1000,0),('synthetic',5000,0,730),('synthetic',5001,730,982),('synthetic',5002,982,2500);
CREATE TEMP TABLE seed18 AS SELECT pastafari_sql_tamil.foundation_day() AS c,pastafari_sql_tamil.year5000(pastafari_sql_tamil.foundation_day()) AS y;
SELECT 1/((count(*)=1 AND coalesce(bool_and(y=ROW(5000,-4,4,-15057703,-15053459)::pastafari_sql_tamil.year_rec),false))::integer) AS discovery18_real_seed FROM seed18;
CREATE TEMP TABLE actual_chain18(c numeric,y pastafari_sql_tamil.year_rec);
INSERT INTO actual_chain18 SELECT c,y FROM seed18;
INSERT INTO actual_chain18 SELECT c,pastafari_sql_tamil.next_year(c,y) FROM seed18;
INSERT INTO actual_chain18 SELECT c,pastafari_sql_tamil.previous_year(c,y) FROM seed18;
SELECT 1/((count(*)=3 AND count(y)=3 AND bool_and((y).close_gate_index-(y).open_gate_index>=6 AND (y).close_gate_day-(y).open_gate_day BETWEEN 252 AND 5778))::integer) AS discovery18_real_chain FROM actual_chain18;
INSERT INTO years18 SELECT 'real',(y).year_number,(y).open_gate_day,(y).close_gate_day FROM actual_chain18;
SELECT 1/((NOT EXISTS(SELECT 1 FROM (SELECT *,lag(k) OVER(PARTITION BY label ORDER BY yr) AS prev_k,lag(yr) OVER(PARTITION BY label ORDER BY yr) AS prev_yr FROM years18) s WHERE prev_k IS NOT NULL AND (prev_k<>o OR prev_yr+1<>yr)))::integer) AS discovery18_contiguous;
CREATE TEMP TABLE results18 AS
SELECT y.label,t.day AS target,y.yr AS expected,pastafari_sql_tamil.old_jump_guess_discovery18(ROW(a.yr,-4,4,a.o,a.k)::pastafari_sql_tamil.year_rec,t.day) AS legacy
FROM years18 y JOIN years18 a ON a.label=y.label AND a.yr=5000
CROSS JOIN LATERAL generate_series(y.o+1,y.k,1::numeric) t(day);
SELECT 1/((count(*)=4300 AND count(*) FILTER(WHERE expected<>legacy)>0 AND count(*) FILTER(WHERE expected=legacy)>0)::integer) AS discovery18_synthetic_red FROM results18 WHERE label='synthetic';
SELECT 1/((count(*)=1 AND coalesce(bool_and(expected=5000 AND legacy=5011),false))::integer) AS discovery18_real_close_red FROM results18 WHERE label='real' AND target=-15053459;
CREATE TEMP TABLE wrapper18 AS SELECT c,(y).close_gate_day AS target,pastafari_sql_tamil.year5000_jump_discovery18(c,(y).close_gate_day) AS legacy FROM seed18;
CREATE TEMP TABLE norm18 AS SELECT c,target,legacy,pastafari_sql_tamil.find_target_year(c,target) AS authoritative FROM wrapper18;
SELECT 1/((count(*)=1 AND coalesce(bool_and(legacy=5011 AND (authoritative).year_number=5000 AND (authoritative).close_gate_day=target),false))::integer) AS discovery18_actual_path_red FROM norm18;
SELECT 1/((count(*)=1 AND coalesce(bool_and(expected=4999 AND legacy=4999),false))::integer) AS discovery18_negative_floor FROM results18 WHERE label='synthetic' AND target=0;
SELECT 1/((NOT EXISTS(SELECT 1 FROM prior18 b LEFT JOIN pg_proc p ON p.oid=b.oid WHERE p.oid IS NULL OR pg_get_functiondef(p.oid) IS DISTINCT FROM b.definition))::integer) AS discovery18_prior_unchanged;
SELECT 1/((count(*)=2 AND count(*) FILTER(WHERE p.proname='old_jump_guess_discovery18' AND p.provolatile='i' AND p.proisstrict AND l.lanname='sql')=1 AND count(*) FILTER(WHERE p.proname='year5000_jump_discovery18' AND p.provolatile='s' AND p.proisstrict AND l.lanname='sql')=1)::integer) AS discovery18_two_functions FROM pg_proc p JOIN pg_language l ON l.oid=p.prolang WHERE p.pronamespace='pastafari_sql_tamil'::regnamespace AND p.prokind='f' AND NOT EXISTS(SELECT 1 FROM prior18 b WHERE b.oid=p.oid);
SELECT 1/((NOT EXISTS(SELECT 1 FROM (VALUES (NULL::numeric),(0.5::numeric),('NaN'::numeric),('Infinity'::numeric),('-Infinity'::numeric)) v(t) WHERE pastafari_sql_tamil.old_jump_guess_discovery18(ROW(5000,-4,4,0,730)::pastafari_sql_tamil.year_rec,v.t) IS NOT NULL))::integer) AS discovery18_invalid;
SELECT label,count(*) AS total,count(*) FILTER(WHERE expected<>legacy) AS mismatches FROM results18 GROUP BY label ORDER BY label;
\copy (SELECT * FROM years18 ORDER BY label,yr) TO '/evidence/discovery18_years.csv' CSV HEADER
\copy (SELECT * FROM results18 ORDER BY label,target) TO '/evidence/discovery18_results.csv' CSV HEADER
\copy (SELECT c,target,legacy,(authoritative).year_number AS normative FROM norm18) TO '/evidence/discovery18_actual_path.csv' CSV HEADER
COMMIT;
