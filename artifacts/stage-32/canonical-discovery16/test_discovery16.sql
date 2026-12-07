\set ON_ERROR_STOP on
CREATE TEMP TABLE discovery16_fixtures(label text PRIMARY KEY,n integer,total integer);
INSERT INTO discovery16_fixtures VALUES ('five500',5,500),('six251',6,251),('six252',6,252),('six5778',6,5778),('seven5777',7,5777),('seven5778',7,5778),('seven5779',7,5779),('seven5780',7,5780),('seven5781',7,5781),('seven5782',7,5782),('seven3000',7,3000);
CREATE TEMP TABLE discovery16_points(label text,pos integer,day numeric,PRIMARY KEY(label,pos));
INSERT INTO discovery16_points
SELECT f.label,i+1, -15055671::numeric + i*(f.total/f.n)+least(i,f.total%f.n)
FROM discovery16_fixtures f CROSS JOIN LATERAL generate_series(0,f.n) s(i);
CREATE TEMP TABLE discovery16_real_gaps AS
SELECT k,pastafari_sql_tamil.gate_gap_patch15(k::numeric) AS gap
FROM generate_series(-8,8) s(k) WHERE k<>0;
SELECT 1/((count(*)=16 AND count(*) FILTER(WHERE gap BETWEEN 42 AND 963 AND gap=trunc(gap))=16
AND count(*) FILTER(WHERE (k,gap) IN ((-2,441),(-1,503),(1,345),(2,818)))=4)::integer) AS discovery16_real_gap_controls FROM discovery16_real_gaps;
INSERT INTO discovery16_points
SELECT 'real',s.k+9,-15055671::numeric + CASE WHEN s.k<0 THEN -(SELECT sum(g.gap) FROM discovery16_real_gaps g WHERE g.k BETWEEN s.k AND -1)
WHEN s.k>0 THEN (SELECT sum(g.gap) FROM discovery16_real_gaps g WHERE g.k BETWEEN 1 AND s.k) ELSE 0 END
FROM generate_series(-8,8) AS s(k);
SELECT 1/((count(*)=17 AND count(DISTINCT day)=17)::integer) AS discovery16_real_coordinates_ordered
FROM discovery16_points WHERE label='real';
SELECT 1/((count(*)=16 AND count(*) FILTER(WHERE b.day-a.day=g.gap)=16)::integer) AS discovery16_real_adjacent_gaps_exact
FROM discovery16_points a
JOIN discovery16_points b ON b.label='real' AND a.label='real' AND b.pos=a.pos+1
JOIN discovery16_real_gaps g ON g.k=CASE WHEN a.pos<=8 THEN a.pos-9 ELSE a.pos-8 END;
CREATE TEMP TABLE discovery16_arrays AS SELECT label,array_agg(day ORDER BY pos) AS days FROM discovery16_points GROUP BY label;
CREATE TEMP TABLE discovery16_legacy AS SELECT a.label,c.* FROM discovery16_arrays a CROSS JOIN LATERAL pastafari_sql_tamil.legacy_year_candidates_discovery16(a.days) c;
CREATE TEMP TABLE discovery16_pairs AS
SELECT a.label,a.pos AS open_pos,b.pos AS close_pos,b.pos-a.pos AS gap_count,b.day-a.day AS day_length,
(l.open_pos IS NOT NULL) AS legacy, (b.pos-a.pos>=6 AND b.day-a.day BETWEEN 252 AND 5778) AS normative
FROM discovery16_points a JOIN discovery16_points b ON b.label=a.label AND b.pos>a.pos
LEFT JOIN discovery16_legacy l ON l.label=a.label AND l.open_pos=a.pos AND l.close_pos=b.pos;
SELECT 1/((count(*) FILTER (WHERE label<>'real' AND legacy IS DISTINCT FROM normative)=3
AND count(*) FILTER(WHERE label IN ('seven5779','seven5780','seven5781') AND open_pos=1 AND close_pos=8 AND legacy AND NOT normative)=3
AND count(*) FILTER(WHERE legacy IS DISTINCT FROM (gap_count>=6 AND day_length BETWEEN 252 AND 5781))=0)::integer) AS discovery16_expected_red FROM discovery16_pairs;
SELECT 1/((NOT EXISTS(SELECT * FROM discovery16_legacy EXCEPT ALL SELECT a.label,c.* FROM discovery16_arrays a CROSS JOIN LATERAL pastafari_sql_tamil.legacy_year_candidates_discovery16(a.days) c)
AND NOT EXISTS(SELECT a.label,c.* FROM discovery16_arrays a CROSS JOIN LATERAL pastafari_sql_tamil.legacy_year_candidates_discovery16(a.days) c EXCEPT ALL SELECT * FROM discovery16_legacy))::integer) AS discovery16_repeat_exact;
SELECT 1/((NOT EXISTS(SELECT 1 FROM (VALUES(NULL::numeric[]),(ARRAY[]::numeric[]),(ARRAY[1]::numeric[]),(ARRAY[1,1]::numeric[]),(ARRAY[2,1]::numeric[]),(ARRAY[1,NULL]::numeric[]),(ARRAY[1,1.5]::numeric[]),(ARRAY[1,'NaN'::numeric]),(ARRAY[1,'Infinity'::numeric]),(ARRAY[1,'-Infinity'::numeric]),(ARRAY(SELECT i::numeric FROM generate_series(1,34) s(i)))) t(days)
CROSS JOIN LATERAL pastafari_sql_tamil.legacy_year_candidates_discovery16(t.days)))::integer) AS discovery16_invalid_inputs;
SELECT 1/((NOT EXISTS(SELECT 1 FROM discovery16_prior_definitions b LEFT JOIN pg_proc p ON p.oid=b.oid WHERE p.oid IS NULL OR pg_get_functiondef(p.oid) IS DISTINCT FROM b.definition))::integer) AS discovery16_previous_definitions_unchanged;
SELECT 1/((count(*)=2 AND count(*) FILTER(WHERE p.proname IN ('old_year_candidate_discovery16','legacy_year_candidates_discovery16') AND p.provolatile='i' AND p.proisstrict AND l.lanname='sql')=2)::integer) AS discovery16_two_functions FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace JOIN pg_language l ON l.oid=p.prolang WHERE n.nspname='pastafari_sql_tamil' AND p.prokind='f' AND NOT EXISTS(SELECT 1 FROM discovery16_prior_definitions b WHERE b.oid=p.oid);
\copy (SELECT * FROM discovery16_points ORDER BY label,pos) TO '/evidence/discovery16_points.csv' CSV HEADER
\copy (SELECT * FROM discovery16_real_gaps ORDER BY k) TO '/evidence/discovery16_real_gaps.csv' CSV HEADER
\copy (SELECT * FROM discovery16_pairs ORDER BY label,open_pos,close_pos) TO '/evidence/discovery16_pairs.csv' CSV HEADER
\copy (SELECT * FROM discovery16_legacy ORDER BY label,open_pos,close_pos) TO '/evidence/discovery16_legacy.csv' CSV HEADER
