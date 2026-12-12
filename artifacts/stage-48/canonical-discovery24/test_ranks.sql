DO $check$
BEGIN
 IF EXISTS(SELECT FROM (VALUES (ARRAY[1,2],1,1),(ARRAY[2,124],1,1),
   (ARRAY[2,NULL],1,1),(ARRAY[2,2],1,0),(ARRAY[2,2],0,1),
   (array_fill(2,ARRAY[48]),1,1),(array_fill(123,ARRAY[47]),1,1)) v(a,b,c)
   WHERE stage48_legacy.legacychooseeachdayseparately(a,ROW(b,c)::pastafari_sql_tamil.answer_stream) IS NOT NULL)
 OR stage48_legacy.legacychooseeachdayseparately(ARRAY[2,2],ROW(2,1)::pastafari_sql_tamil.answer_stream)
      IS DISTINCT FROM ARRAY[2,1,2,1]
 THEN RAISE EXCEPTION 'உள்ளீடு அல்லது நாள் வழி மாறியது'; END IF;
END
$check$;
COPY (
 WITH families(id,lengths) AS (VALUES (1,ARRAY[2,2]),(2,ARRAY[2,3]),(3,ARRAY[3,2]),(4,ARRAY[2,2,2]),
 (5,ARRAY[4,4]),(6,ARRAY[4,4,4])),
 starts(first_value) AS (SELECT generate_series(1,64)::numeric
 UNION ALL SELECT pastafari_sql_tamil.save_modulus()-z FROM generate_series(0,2) v(z)),
 cases AS MATERIALIZED (SELECT id,lengths,first_value,step,
 ROW(first_value,step)::pastafari_sql_tamil.answer_stream AS stream
 FROM families CROSS JOIN starts CROSS JOIN unnest(ARRAY[-1,1]) AS v(step))
 SELECT id,trim_scale(first_value) AS first_value,step,
 array_to_string(stage48_legacy.legacychooseeachdayseparately(lengths,stream),':') AS ghost,
 array_to_string(pastafari_sql_tamil.month_weaving_ranked(lengths,stream,NULL),':') AS prod
 FROM cases ORDER BY id,first_value,step
) TO STDOUT WITH (FORMAT CSV,HEADER true);
