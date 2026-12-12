DO $check$
DECLARE
 y pastafari_sql_tamil.year_rec := ROW(5000,-4,4,-15057703,-15053459);
BEGIN
 IF EXISTS(SELECT FROM (VALUES (-15055671::numeric,-15057703::numeric),(-15055671,-15053458),
  (-15055671.5,-15055671),(-15055671,-15055670.5),(-15055671,'Infinity'),
  ('NaN',-15055671),(NULL,-15055671),(-15115672,-15055671)) v(c,t)
  CROSS JOIN LATERAL stage41_patch.structuresaucepatch(c,t,y))
 THEN RAISE EXCEPTION 'வரம்புக்கு அப்பால் கலவை'; END IF;
END
$check$;
CREATE UNLOGGED TABLE stage40_legacy.observed AS
WITH seeds AS MATERIALIZED (
 SELECT id,calculation_day AS c,ROW(bowls,"order")::pastafari_sql_tamil.sauce_result AS s
 FROM jsonb_to_recordset(:'fixture'::jsonb->'sauces')
    AS f(calculation_day integer,id text,bowls numeric[],"order" integer[])
), years AS MATERIALIZED (
 SELECT gate_days[2] AS second_gate,gate_days[g+1]-gate_days[1] AS d,
        ROW(year_number,open_gate_index,open_gate_index+g,gate_days[1],gate_days[g+1])::pastafari_sql_tamil.year_rec AS y
 FROM jsonb_to_recordset(:'fixture'::jsonb->'years')
    AS f(year_number integer,open_gate_index integer,g integer,gate_days integer[])
), evidence AS MATERIALIZED (
 SELECT id AS seed,c,y,(y).year_number AS yr,(y).open_gate_day+1 AS first_day,second_gate
 FROM seeds CROSS JOIN years
), targets AS MATERIALIZED (
 SELECT * FROM evidence CROSS JOIN LATERAL
 unnest(ARRAY[first_day,first_day+1,second_gate,(y).close_gate_day]) v(t)
), comparison AS MATERIALIZED (
 SELECT seed,yr,pastafari_sql_tamil.sauce(c,first_day) AS correct FROM evidence
), candidate AS MATERIALIZED (
 SELECT seed,yr,t,y,p.ghost AS legacy,p.selected AS patched,p.reused
 FROM targets CROSS JOIN LATERAL stage41_patch.structuresaucepatch(c,t,y) AS p
)
SELECT * FROM candidate JOIN comparison USING(seed,yr);
