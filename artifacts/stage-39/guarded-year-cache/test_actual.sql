WITH seeds AS MATERIALIZED (
 SELECT id,calculation_day AS c,ROW(bowls,"order")::pastafari_sql_tamil.sauce_result AS s
 FROM jsonb_to_recordset(:'fixture'::jsonb->'sauces')
    AS f(calculation_day integer,id text,bowls numeric[],"order" integer[])
), years AS MATERIALIZED (
 SELECT gate_days[g+1]-gate_days[1] AS d,
        ROW(year_number,open_gate_index,open_gate_index+g,gate_days[1],gate_days[g+1])::pastafari_sql_tamil.year_rec AS y
 FROM jsonb_to_recordset(:'fixture'::jsonb->'years')
    AS f(year_number integer,open_gate_index integer,g integer,gate_days integer[])
), samples AS MATERIALIZED (
 SELECT id,c,y,(y).year_number AS yr,jsonb_build_object('seed',id,'months',pastafari_sql_tamil.choose_month_count(s,y)) AS payload
 FROM seeds CROSS JOIN years
), stores AS MATERIALIZED (
 SELECT *,stage38_legacy.put_entry('{}'::jsonb,y,c,payload) AS initial FROM samples
), writes AS MATERIALIZED (
 SELECT a.*,b.c AS other_day,stage38_legacy.put_entry(a.initial,a.y,b.c,b.payload) AS replacement
 FROM stores a JOIN samples b ON a.yr=b.yr AND a.id<>b.id
)
SELECT jsonb_build_object('seed',id,'yr',yr,'first',initial,'second',replacement,
 'old',stage38_legacy.get_entry(replacement,y,c),
 'guarded',stage39_patch.get_entry(replacement,y,c),
 'current',stage39_patch.get_entry(replacement,y,other_day),
 'other',stage39_patch.get_entry(replacement,ROW(yr+1,(y).open_gate_index,(y).close_gate_index,
          (y).open_gate_day,(y).close_gate_day)::pastafari_sql_tamil.year_rec,c))
FROM writes ORDER BY id,yr;
