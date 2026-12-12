WITH seeds AS MATERIALIZED (
 SELECT id,ROW(bowls,"order")::pastafari_sql_tamil.sauce_result AS s
 FROM jsonb_to_recordset(:'fixture'::jsonb->'sauces')
    AS f(id text,bowls numeric[],"order" integer[])
), years AS MATERIALIZED (
 SELECT gate_days[g+1]-gate_days[1] AS d,
        ROW(year_number,open_gate_index,open_gate_index+g,gate_days[1],gate_days[g+1])::pastafari_sql_tamil.year_rec AS y
 FROM jsonb_to_recordset(:'fixture'::jsonb->'years')
    AS f(year_number integer,open_gate_index integer,g integer,gate_days integer[])
), samples AS MATERIALIZED (
 SELECT id,s,d,y,pastafari_sql_tamil.choose_month_count(s,y) AS k
 FROM seeds CROSS JOIN years
), cases AS (
 SELECT d,k,NULL::text AS seed,NULL::numeric AS rank
 FROM unnest(ARRAY[252,368,369,370,488,2984,3163,4244,5778]) AS t(d)
 CROSS JOIN LATERAL generate_series((d+122)/123,47) AS v(k)
 UNION ALL
 SELECT d,k,id,trim_scale(pastafari_sql_tamil.choose_rank(pastafari_sql_tamil.ask_bowl(s,3,30),48-(d+122)/123))
 FROM samples
)
SELECT jsonb_build_object('d',d,'k',k,'count',trim_scale(stage46_legacy.size_of(d,k)),
 'seed',seed,'rank',rank,'blocked',CASE WHEN seed IS NOT NULL OR (d,k)=(2984,47)
 THEN stage46_legacy.materialize(d,k) IS NULL END)
FROM cases ORDER BY d,k,seed;
