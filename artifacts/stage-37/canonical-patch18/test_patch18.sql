\set ON_ERROR_STOP on
\timing on
BEGIN;
SET LOCAL statement_timeout='120s';

-- சோதனைக்கு முன் உள்ள production function வரையறைகளை உறையவைத்தல்.
CREATE TEMP TABLE p18_prior AS
SELECT oid,pg_get_functiondef(oid) AS definition
FROM pg_proc
WHERE pronamespace='pastafari_sql_tamil'::regnamespace
  AND prokind='f';

CREATE TEMP TABLE p18_years(label text,yr numeric,o numeric,k numeric);
\copy p18_years FROM '/evidence/discovery18_years.csv' CSV HEADER
CREATE UNIQUE INDEX ON p18_years(label,yr);

CREATE TEMP TABLE p18_actual_path(c numeric,target numeric,legacy numeric,normative numeric);
\copy p18_actual_path FROM '/evidence/discovery18_actual_path.csv' CSV HEADER

SELECT 1/((count(*)=8
  AND count(*) FILTER (WHERE label='real')=3
  AND count(*) FILTER (WHERE label='synthetic')=5
  AND bool_and(yr IS NOT NULL AND o IS NOT NULL AND k IS NOT NULL
               AND o<k AND k-o BETWEEN 252 AND 5778)
  AND NOT EXISTS (
    SELECT 1 FROM (
      SELECT label,yr,o,k,
             lag(yr) OVER (PARTITION BY label ORDER BY yr) AS prev_yr,
             lag(k) OVER (PARTITION BY label ORDER BY yr) AS prev_k
      FROM p18_years
    ) AS chain
    WHERE prev_yr IS NOT NULL AND (yr<>prev_yr+1 OR o<>prev_k)
  ))::integer) AS patch18_stage36_fixture_shape
FROM p18_years;

SELECT 1/((count(*)=1
  AND bool_and(c=pastafari_sql_tamil.foundation_day()
    AND target=(SELECT k FROM p18_years WHERE label='real' AND yr=5000)
    AND legacy=5011 AND normative=5000))::integer)
  AS patch18_stage36_anchor_fixture
FROM p18_actual_path;

SELECT 1/((pastafari_sql_tamil.year5000(pastafari_sql_tamil.foundation_day())
  = ROW(5000,-4,4,-15057703,-15053459)::pastafari_sql_tamil.year_rec)::integer)
  AS patch18_stage36_anchor_reproduced;

CREATE TEMP TABLE p18_anchor AS
SELECT a.c,y.o+1 AS first_day
FROM p18_actual_path AS a
CROSS JOIN p18_years AS y
WHERE y.label='real' AND y.yr=5000;

SELECT 1/((count(*) FILTER (WHERE label='real')=3
  AND (SELECT k FROM p18_years WHERE label='real' AND yr=4999)
      =(SELECT o FROM p18_years WHERE label='real' AND yr=5000)
  AND (SELECT k FROM p18_years WHERE label='real' AND yr=5000)
      =(SELECT o FROM p18_years WHERE label='real' AND yr=5001)
  AND (SELECT count(*) FROM p18_actual_path)=1
  AND (SELECT count(*) FROM p18_anchor)=1)::integer)
  AS patch18_three_year_chain
FROM p18_years;

CREATE TEMP TABLE p18_targets(label text PRIMARY KEY,target numeric NOT NULL);
INSERT INTO p18_targets VALUES
  ('previous_first',(SELECT o+1 FROM p18_years WHERE label='real' AND yr=4999)),
  ('previous_last',(SELECT k FROM p18_years WHERE label='real' AND yr=4999)),
  ('boundary_5000_open',(SELECT o FROM p18_years WHERE label='real' AND yr=5000)),
  ('year5000_first',(SELECT o+1 FROM p18_years WHERE label='real' AND yr=5000)),
  ('year5000_last',(SELECT k FROM p18_years WHERE label='real' AND yr=5000)),
  ('boundary_5001_open',(SELECT o FROM p18_years WHERE label='real' AND yr=5001)),
  ('year5001_first',(SELECT o+1 FROM p18_years WHERE label='real' AND yr=5001)),
  ('year5001_last',(SELECT k FROM p18_years WHERE label='real' AND yr=5001));

SELECT 1/((count(*)=8 AND count(DISTINCT label)=8
  AND count(*) FILTER (WHERE target IS NOT NULL)=8)::integer)
  AS patch18_target_set_exact
FROM p18_targets;

CREATE TEMP TABLE p18_expected AS
SELECT t.label,t.target,y.yr AS expected_year,
       y.o AS expected_open,y.k AS expected_close
FROM p18_targets AS t
JOIN p18_years AS y
  ON y.label='real' AND y.o<t.target AND t.target<=y.k;
CREATE UNIQUE INDEX ON p18_expected(label);

CREATE TEMP TABLE p18_results(
  label text PRIMARY KEY,
  target numeric NOT NULL,
  expected_year numeric NOT NULL,
  expected_open numeric NOT NULL,
  expected_close numeric NOT NULL,
  actual_year numeric,
  actual_open numeric,
  actual_close numeric,
  legacy_guess numeric
);

-- ஒவ்வொரு INSERT-மும் தனி statement; ஒவ்வொரு ஆண்டு-நடை அழைப்புக்கும்
-- 120 வினாடி வரம்பு தனித்தனியாகப் பொருந்தும்.
INSERT INTO p18_results
SELECT e.label,e.target,e.expected_year,e.expected_open,e.expected_close,
       (f.yr).year_number,(f.yr).open_gate_day,(f.yr).close_gate_day,
       5000::numeric+floor((e.target-a.first_day)/365::numeric)
FROM p18_expected AS e CROSS JOIN p18_anchor AS a
CROSS JOIN LATERAL (
  SELECT pastafari_sql_tamil.find_target_year(a.c,e.target) AS yr
) AS f
WHERE e.label='previous_first';

INSERT INTO p18_results
SELECT e.label,e.target,e.expected_year,e.expected_open,e.expected_close,
       (f.yr).year_number,(f.yr).open_gate_day,(f.yr).close_gate_day,
       5000::numeric+floor((e.target-a.first_day)/365::numeric)
FROM p18_expected AS e CROSS JOIN p18_anchor AS a
CROSS JOIN LATERAL (
  SELECT pastafari_sql_tamil.find_target_year(a.c,e.target) AS yr
) AS f
WHERE e.label='previous_last';

INSERT INTO p18_results
SELECT e.label,e.target,e.expected_year,e.expected_open,e.expected_close,
       (f.yr).year_number,(f.yr).open_gate_day,(f.yr).close_gate_day,
       5000::numeric+floor((e.target-a.first_day)/365::numeric)
FROM p18_expected AS e CROSS JOIN p18_anchor AS a
CROSS JOIN LATERAL (
  SELECT pastafari_sql_tamil.find_target_year(a.c,e.target) AS yr
) AS f
WHERE e.label='boundary_5000_open';

INSERT INTO p18_results
SELECT e.label,e.target,e.expected_year,e.expected_open,e.expected_close,
       (f.yr).year_number,(f.yr).open_gate_day,(f.yr).close_gate_day,
       5000::numeric+floor((e.target-a.first_day)/365::numeric)
FROM p18_expected AS e CROSS JOIN p18_anchor AS a
CROSS JOIN LATERAL (
  SELECT pastafari_sql_tamil.find_target_year(a.c,e.target) AS yr
) AS f
WHERE e.label='year5000_first';

INSERT INTO p18_results
SELECT e.label,e.target,e.expected_year,e.expected_open,e.expected_close,
       (f.yr).year_number,(f.yr).open_gate_day,(f.yr).close_gate_day,
       5000::numeric+floor((e.target-a.first_day)/365::numeric)
FROM p18_expected AS e CROSS JOIN p18_anchor AS a
CROSS JOIN LATERAL (
  SELECT pastafari_sql_tamil.find_target_year(a.c,e.target) AS yr
) AS f
WHERE e.label='year5000_last';

INSERT INTO p18_results
SELECT e.label,e.target,e.expected_year,e.expected_open,e.expected_close,
       (f.yr).year_number,(f.yr).open_gate_day,(f.yr).close_gate_day,
       5000::numeric+floor((e.target-a.first_day)/365::numeric)
FROM p18_expected AS e CROSS JOIN p18_anchor AS a
CROSS JOIN LATERAL (
  SELECT pastafari_sql_tamil.find_target_year(a.c,e.target) AS yr
) AS f
WHERE e.label='boundary_5001_open';

INSERT INTO p18_results
SELECT e.label,e.target,e.expected_year,e.expected_open,e.expected_close,
       (f.yr).year_number,(f.yr).open_gate_day,(f.yr).close_gate_day,
       5000::numeric+floor((e.target-a.first_day)/365::numeric)
FROM p18_expected AS e CROSS JOIN p18_anchor AS a
CROSS JOIN LATERAL (
  SELECT pastafari_sql_tamil.find_target_year(a.c,e.target) AS yr
) AS f
WHERE e.label='year5001_first';

INSERT INTO p18_results
SELECT e.label,e.target,e.expected_year,e.expected_open,e.expected_close,
       (f.yr).year_number,(f.yr).open_gate_day,(f.yr).close_gate_day,
       5000::numeric+floor((e.target-a.first_day)/365::numeric)
FROM p18_expected AS e CROSS JOIN p18_anchor AS a
CROSS JOIN LATERAL (
  SELECT pastafari_sql_tamil.find_target_year(a.c,e.target) AS yr
) AS f
WHERE e.label='year5001_last';

SELECT 1/((count(*)=8
  AND bool_and(actual_year IS NOT NULL AND actual_open IS NOT NULL
    AND actual_close IS NOT NULL
    AND actual_year=expected_year
    AND actual_open=expected_open
    AND actual_close=expected_close))::integer)
  AS patch18_walk_matches_interval_oracle
FROM p18_results;

SELECT 1/((count(*)=5)::integer)
  AS patch18_legacy_guess_red_5_of_8
FROM p18_results
WHERE legacy_guess<>actual_year;

SELECT 1/((count(*)=2
  AND bool_and(actual_year IS NOT NULL AND actual_year=CASE
    WHEN label='boundary_5000_open' THEN 4999
    ELSE 5000 END))::integer)
  AS patch18_open_gate_belongs_to_previous_year
FROM p18_results
WHERE label IN ('boundary_5000_open','boundary_5001_open');

SELECT 1/((count(*)=1
  AND bool_and(actual_year IS NOT NULL AND actual_year=5000
    AND legacy_guess=5011))::integer)
  AS patch18_real_path_5011_vs_5000
FROM p18_results
WHERE label='year5000_last';

SELECT 1/((p.provolatile='s' AND p.proisstrict AND l.lanname='sql')::integer)
  AS patch18_function_attributes
FROM pg_proc AS p JOIN pg_language AS l ON l.oid=p.prolang
WHERE p.oid='pastafari_sql_tamil.find_target_year(numeric,numeric)'::regprocedure;

SELECT 1/((position('next_year' IN body)>0
  AND position('previous_year' IN body)>0
  AND position('365' IN body)=0
  AND position('old_jump_guess_discovery18' IN body)=0)::integer)
  AS patch18_sequential_walk_is_authoritative
FROM (
  SELECT lower(pg_get_functiondef(
    'pastafari_sql_tamil.find_target_year(numeric,numeric)'::regprocedure
  )) AS body
) AS definition;

SELECT 1/((NOT EXISTS(
  SELECT 1
  FROM (VALUES
    (NULL::numeric,0::numeric),
    (0::numeric,NULL::numeric),
    (0.5::numeric,0::numeric),
    (0::numeric,0.5::numeric),
    (0::numeric,60001::numeric),
    (0::numeric,-60001::numeric),
    ('NaN'::numeric,0::numeric),
    ('Infinity'::numeric,0::numeric),
    ('-Infinity'::numeric,0::numeric),
    (0::numeric,'NaN'::numeric),
    (0::numeric,'Infinity'::numeric),
    (0::numeric,'-Infinity'::numeric)
  ) AS invalid(c,t)
  WHERE pastafari_sql_tamil.find_target_year(invalid.c,invalid.t) IS NOT NULL
))::integer) AS patch18_invalid_inputs_return_null;

SELECT 1/((NOT EXISTS(
  SELECT 1
  FROM p18_prior AS before
  LEFT JOIN pg_proc AS after ON after.oid=before.oid
  WHERE after.oid IS NULL
     OR pg_get_functiondef(after.oid) IS DISTINCT FROM before.definition
))::integer) AS patch18_previous_production_functions_unchanged;

SELECT 1/((NOT EXISTS(
  SELECT 1
  FROM pg_proc AS after
  LEFT JOIN p18_prior AS before ON before.oid=after.oid
  WHERE after.pronamespace='pastafari_sql_tamil'::regnamespace
    AND after.prokind='f'
    AND before.oid IS NULL
))::integer) AS patch18_no_new_production_functions;

SELECT count(*) AS patch18_cases FROM p18_results;
SELECT count(*) FILTER (WHERE legacy_guess<>actual_year) AS patch18_legacy_divergences
FROM p18_results;

\copy (SELECT label,yr,o,k FROM p18_years WHERE label='real' ORDER BY yr) TO '/evidence/patch18_years.csv' CSV HEADER
\copy (SELECT * FROM p18_targets ORDER BY label) TO '/evidence/patch18_targets.csv' CSV HEADER
\copy (SELECT * FROM p18_results ORDER BY label) TO '/evidence/patch18_results.csv' CSV HEADER
COMMIT;
