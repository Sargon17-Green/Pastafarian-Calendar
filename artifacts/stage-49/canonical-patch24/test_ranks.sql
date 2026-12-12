DO $test$
BEGIN
 IF EXISTS(SELECT FROM (VALUES (ARRAY[1,2],1,1),(ARRAY[2,124],1,1),
   (ARRAY[2,NULL],1,1),(ARRAY[2,2],1,0),(ARRAY[2,2],0,1),
   (array_fill(2,ARRAY[48]),1,1),(array_fill(123,ARRAY[47]),1,1)) v(a,b,c)
   CROSS JOIN LATERAL stage49_patch.weave(a,ROW(b,c)::pastafari_sql_tamil.answer_stream))
 THEN RAISE EXCEPTION 'செல்லாத நெசவு'; END IF;
END
$test$;
COPY (
 WITH families(id,lengths) AS (VALUES (1,ARRAY[2,2]),(2,ARRAY[2,3]),(3,ARRAY[3,2]),(4,ARRAY[2,2,2]),
 (5,ARRAY[4,4]),(6,ARRAY[4,4,4])),
 starts(first_value) AS (SELECT generate_series(1,64)::numeric
 UNION ALL SELECT pastafari_sql_tamil.save_modulus()-z FROM generate_series(0,2) v(z)),
 cases AS MATERIALIZED (SELECT id,lengths,first_value,step,
 ROW(first_value,step)::pastafari_sql_tamil.answer_stream AS stream
 FROM families CROSS JOIN starts CROSS JOIN unnest(ARRAY[-1,1]) AS v(step))
 SELECT id,trim_scale(first_value) AS first_value,step,
 array_to_string(p.ghost,':') AS ghost,
 array_to_string(pastafari_sql_tamil.month_weaving_ranked(lengths,stream,NULL),':') AS prod,
 trim_scale(p.cnt) AS cnt,trim_scale(p.q) AS q,array_to_string(p.patched,':') AS patched,p.reused
 FROM cases CROSS JOIN LATERAL stage49_patch.weave(lengths,stream) p
 ORDER BY id,first_value,step
) TO STDOUT WITH (FORMAT CSV,HEADER true);
