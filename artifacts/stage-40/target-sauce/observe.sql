-- பழைய தேர்வின் ஒவ்வொரு விளைவையும் ஒருமுறை பெற்றுச் சோதனைகளுக்குப் பகிர்கிறோம்.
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
 SELECT *,t FROM evidence CROSS JOIN LATERAL
 unnest(ARRAY[first_day,first_day+1,second_gate,(y).close_gate_day]) v(t)
), comparison AS MATERIALIZED (
 SELECT seed,yr,pastafari_sql_tamil.sauce(c,first_day) AS correct FROM evidence
), old AS MATERIALIZED (
 SELECT seed,yr,t,y,stage40_legacy.oldstructuresauce(c,t) AS legacy FROM targets
)
SELECT * FROM old JOIN comparison USING(seed,yr);
