DO $test$
DECLARE
 y pastafari_sql_tamil.year_rec := ROW(5000,-4,4,-15057703,-15053459);
 saved jsonb := stage38_legacy.put_entry('{}',y,-15055671,'[1]'::jsonb);
BEGIN
 IF stage39_patch.get_entry(saved,y,-15055671) IS DISTINCT FROM '[1]'::jsonb
 OR EXISTS(SELECT FROM (VALUES ('[]'::jsonb),('{"5000":null}'::jsonb),('{}'::jsonb),
     (saved#-'{5000,openGate}'),(saved#-'{5000,value}'),
     (jsonb_set(saved,'{5000,closeGate}','false')),
     (jsonb_set(saved,'{5000,calculationDayFingerprint}','-15055671.5'))) v(z)
    WHERE stage39_patch.get_entry(z,y,-15055671) IS NOT NULL)
 OR EXISTS(SELECT FROM unnest(ARRAY[NULL,'NaN','Infinity','-Infinity',-15055671.5]::numeric[]) v(c)
    WHERE stage39_patch.get_entry(saved,y,c) IS NOT NULL)
 THEN RAISE EXCEPTION 'முறையற்ற நினைவகப் பதிவு'; END IF;
END
$test$;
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
 SELECT *,stage38_legacy.get_entry(initial,candidate,requested) IS NOT NULL AS hit,
 stage39_patch.get_entry(initial,candidate,requested) IS NOT NULL AS guarded
 FROM variants
 )
 SELECT id AS seed,yr,mask,hit,hit AND mask<>0 AS stale,guarded
 FROM lookups ORDER BY id,yr,mask
) TO STDOUT WITH (FORMAT CSV,HEADER true);
