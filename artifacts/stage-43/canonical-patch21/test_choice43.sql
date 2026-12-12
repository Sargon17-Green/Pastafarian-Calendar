\set ON_ERROR_STOP on
-- ஒரு அழைப்புக்கு ஒரு நாள். இவ்வழிக்கு முன்கணித்த வாயில் கொடுக்கப்படுவதில்லை.
WITH src AS MATERIALIZED (
 SELECT :'fixture'::jsonb AS f, :'i'::integer AS i
), inputs AS MATERIALIZED (
 SELECT s.id,y.g,
        ROW(s.bowls,s."order")::pastafari_sql_tamil.sauce_result AS sauce,
        ROW(y.year_number,y.open_gate_index,y.open_gate_index+y.g,
            y.gate_days[1],y.gate_days[1+y.g])::pastafari_sql_tamil.year_rec AS yr,
        (ARRAY['r1','rmid','rlast','open','close','nongate'])[1+i%6] AS label,
        (ARRAY[y.gate_days[2],y.gate_days[1+y.g/2],y.gate_days[y.g],
               y.gate_days[1],y.gate_days[1+y.g],y.gate_days[1]+1])[1+i%6] AS d
 FROM src
 CROSS JOIN LATERAL jsonb_to_record(f->'sauces'->(i/12))
    AS s(id text,bowls numeric[],"order" integer[])
 CROSS JOIN LATERAL jsonb_to_record(f->'years'->((i/6)%2))
    AS y(g integer,year_number numeric,open_gate_index numeric,gate_days numeric[])
 WHERE i BETWEEN 0 AND 23 AND y.gate_days[2]>y.gate_days[1]+1
)
SELECT jsonb_build_object('seed',a.id,'g',a.g,'day',a.d,'case',a.label,
 'k',p.chosen_k,'family_size',trim_scale(p.family_size),
 'chosen_rank',trim_scale(p.chosen_rank),'parts',p.parts)
FROM inputs a CROSS JOIN LATERAL stage43_patch.select_partition(a.d,a.sauce,a.yr) p;
