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
), families AS MATERIALIZED (
 SELECT d,k,trim_scale(stage47_patch.virtuallegacylist(d,k)) AS cnt
 FROM unnest(ARRAY[252,368,369,370,488,2984,3163,4244,5778]) AS t(d)
 CROSS JOIN LATERAL generate_series((d+122)/123,47) AS v(k)
), cases AS MATERIALIZED (
 SELECT d,k,cnt,NULL::text AS seed,NULL::numeric AS q,NULL::integer[] AS prod FROM families
 UNION ALL
 SELECT d,k,cnt,NULL::text,q,pastafari_sql_tamil.month_lengths_ranked(d,k,NULL,q)
 FROM families CROSS JOIN LATERAL unnest(ARRAY[1,2,div(cnt,2),cnt-1,cnt]) AS v(q)
 WHERE d=2984 AND k=47
 UNION ALL
 SELECT d,k,cnt,id,trim_scale(pastafari_sql_tamil.choose_rank(pastafari_sql_tamil.ask_bowl(s,3,31),cnt)),
        pastafari_sql_tamil.choose_month_lengths(s,y,k)
 FROM samples JOIN families USING(d,k)
)
SELECT jsonb_build_object('d',d,'k',k,'count',cnt,
 'seed',seed,'q',q,'parts',stage47_patch.itemat1(d,k,q),'prod',prod)
FROM cases ORDER BY d,k,seed,q;
