\set ON_ERROR_STOP on
WITH seeds AS MATERIALIZED (
 SELECT id,ROW(bowls,"order")::pastafari_sql_tamil.sauce_result AS s
 FROM jsonb_to_recordset(:'fixture'::jsonb->'sauces')
    AS f(id text,bowls numeric[],"order" integer[])
)
SELECT jsonb_build_object('seed',f.id,'k',v.k,'total_count',trim_scale(l.total_count),
 'chosen_rank',trim_scale(l.chosen_rank),'legacy',l.legacy,
 'patched',l.patched,'reused',l.reused,'corrected',l.corrected,'prod',pastafari_sql_tamil.choose_cutlet_names(f.s,v.k))
FROM seeds f CROSS JOIN generate_series(6,17) v(k)
CROSS JOIN LATERAL stage45_patch.select_names(f.s,v.k) l
ORDER BY f.id,v.k;
