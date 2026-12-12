WITH seeds AS MATERIALIZED (
 SELECT id,ROW(bowls,"order")::pastafari_sql_tamil.sauce_result AS s
 FROM jsonb_to_recordset(:'fixture'::jsonb->'sauces')
    AS f(id text,bowls numeric[],"order" integer[])
), cases AS MATERIALIZED (
 SELECT id,s,lengths,pastafari_sql_tamil.ask_bowl(s,4,32) AS stream
 FROM seeds CROSS JOIN (VALUES (ARRAY[6,123,123]),(ARRAY[123,123,6]),(ARRAY[4,4,121,123])) f(lengths)
)
SELECT jsonb_build_object('seed',id,'lengths',lengths,
 'first_value',trim_scale((stream).first_value),'step',(stream).direction_step,
 'ghost',stage48_legacy.from_sauce(lengths,s),'prod',pastafari_sql_tamil.choose_month_weaving(s,lengths))
FROM cases ORDER BY id,lengths;
