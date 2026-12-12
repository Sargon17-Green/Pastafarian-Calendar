\set ON_ERROR_STOP on
-- கட்டம் 42. ஒவ்வொரு அழைப்பிலும் ஒரு வழக்கு, ஒரு பாதை, ஒரு JSON பதிவு.
-- i = 12 × சாறு குறியீடு + 6 × ஆண்டு குறியீடு + வழக்கு குறியீடு (பூஜ்யத் தொடக்கம்).
-- வாயிலை ஒருமுறை அளந்து இரு சாறுகளுக்கும் பயன்படுத்தலாம். இரு தேர்வுகளும்
-- அவற்றின் சொந்தத் துல்லிய வாயில் தேடலை வழக்கம்போல் மேற்கொள்கின்றன.
\if :{?gate}
\else
\set gate 'MISSING'
\endif
WITH input AS MATERIALIZED (
  SELECT :'fixture'::jsonb AS fx, :'i'::integer AS i, :'phase'::text AS phase,
         nullif(nullif(:'gate','MISSING'),'NULL')::numeric AS measured_gate
), params AS MATERIALIZED (
  SELECT s.id, y.g, j.phase, j.measured_gate, c.label, c.d,
         ROW(s.bowls,s."order")::pastafari_sql_tamil.sauce_result AS sauce,
         ROW(y.year_number,y.open_gate_index,y.open_gate_index+y.g,
             y.gate_days[1],y.gate_days[y.g+1])::pastafari_sql_tamil.year_rec AS yr,
         y.open_gate_index + (array_position(y.gate_days,c.d)-1) AS fixture_gate
  FROM input AS j
  CROSS JOIN LATERAL jsonb_to_record(j.fx->'sauces'->(j.i/12))
    AS s(id text, bowls numeric[], "order" integer[])
  CROSS JOIN LATERAL jsonb_to_record(j.fx->'years'->((j.i/6)%2))
    AS y(g integer, year_number numeric, open_gate_index numeric, gate_days numeric[])
  CROSS JOIN LATERAL (VALUES
    (0,'r1',y.gate_days[2]),
    (1,'rmid',y.gate_days[1+y.g/2]),
    (2,'rlast',y.gate_days[y.g]),
    (3,'open',y.gate_days[1]),
    (4,'close',y.gate_days[y.g+1]),
    (5,'nongate',(SELECT y.gate_days[n]+1 FROM generate_series(1,y.g) AS q(n)
                  WHERE y.gate_days[n+1]>y.gate_days[n]+1 ORDER BY n LIMIT 1))
  ) AS c(idx,label,d)
  WHERE j.i BETWEEN 0 AND 23 AND y.g IN (7,8)
    AND cardinality(y.gate_days)=y.g+1 AND c.idx=j.i%6 AND c.d IS NOT NULL
), selected AS MATERIALIZED (
  SELECT p.*, jsonb_build_object('seed',id,'g',g,'case',label,'day',d) AS key_fields
  FROM params AS p
  WHERE p.phase='gate' OR
        (:'gate'<>'MISSING' AND p.measured_gate IS NOT DISTINCT FROM p.fixture_gate)
), counted AS MATERIALIZED (
  SELECT a.*, pastafari_sql_tamil.choose_cutlet_count(a.sauce,a.yr) AS k,
         CASE WHEN a.measured_gate>(a.yr).open_gate_index
               AND a.measured_gate<(a.yr).close_gate_index THEN 2 ELSE 1 END AS b
  FROM selected AS a WHERE a.phase='production'
), sized AS MATERIALIZED (
  -- தனியாகக் கணிக்கும் குடும்ப அளவு. உள் வாயிலில் C(G-2,K-2), மற்ற நாட்களில் C(G-1,K-1).
  SELECT a.*, div(factorial(g-b),factorial(k-b)*factorial(g-k)) AS cnt
  FROM counted AS a WHERE k BETWEEN 6 AND g
)
SELECT a.key_fields || jsonb_build_object(
  'gate',trim_scale(pastafari_sql_tamil.exact_gate_index(a.d)))
FROM selected AS a WHERE a.phase='gate'
UNION ALL
SELECT a.key_fields || jsonb_build_object(
  'legacy_k',l.chosen_k,'legacy_count',l.family_size,
  'legacy_rank',trim_scale(l.chosen_rank),'legacy_parts',l.parts)
FROM (SELECT * FROM selected WHERE phase='legacy') AS a
CROSS JOIN LATERAL stage42_legacy.select_partition(a.d,a.sauce,a.yr) AS l
UNION ALL
SELECT a.key_fields || jsonb_build_object(
  'k',a.k,'corrected_count',a.cnt,
  'corrected_rank',trim_scale(pastafari_sql_tamil.choose_rank(
    pastafari_sql_tamil.ask_bowl(a.sauce,2,21),a.cnt)),
  'production_parts',pastafari_sql_tamil.choose_cutlet_partition(a.d,a.sauce,a.yr,a.k))
FROM sized AS a;
