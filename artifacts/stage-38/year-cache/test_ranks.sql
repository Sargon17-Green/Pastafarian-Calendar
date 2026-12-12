COPY (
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
), variants AS MATERIALIZED (
 SELECT id,yr,mask,c+(mask&1) AS requested,initial,
 ROW(yr+((mask&8)/8),(y).open_gate_index,(y).close_gate_index,
     (y).open_gate_day-((mask&2)/2),(y).close_gate_day+((mask&4)/4))::pastafari_sql_tamil.year_rec AS candidate
 FROM stores CROSS JOIN generate_series(0,15) v(mask)
), lookups AS MATERIALIZED (
 SELECT *,stage38_legacy.get_entry(initial,candidate,requested) IS NOT NULL AS hit
 FROM variants
 )
 SELECT id AS seed,yr,mask,hit,hit AND mask<>0 AS stale
 FROM lookups ORDER BY id,yr,mask
) TO STDOUT WITH (FORMAT CSV,HEADER true);
