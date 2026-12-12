DO $check$
BEGIN
 IF EXISTS(SELECT FROM (VALUES (1,0::numeric,ARRAY[1]),(1,2,ARRAY[1]),(1,1.5,ARRAY[1]),
    (1,'NaN',ARRAY[1]),(1,'Infinity',ARRAY[1]),(1,1,ARRAY[0]),(1,1,ARRAY[48]),
    (1,1,ARRAY[NULL::integer]),(1,1,ARRAY[]::integer[]),(1,1,array_fill(2,ARRAY[5779])),
    (NULL,1,ARRAY[1]),(1,1,'[0:1]={1,2}'::integer[])) a(f,t,w)
    CROSS JOIN LATERAL stage51_patch.resolve_day(f,t,w))
 OR (SELECT patched FROM stage51_patch.resolve_day(-10,-8,ARRAY[1,2,1])) IS DISTINCT FROM 2
 THEN RAISE EXCEPTION 'நாள் அல்லது வரிசை வரம்பு'; END IF;
END
$check$;
COPY (
WITH words AS MATERIALIZED (
 SELECT i,word,(-15055671+1000*i)::numeric AS first_day
 FROM jsonb_to_recordset(:'rows'::jsonb) AS f(i integer,word integer[])
), days AS MATERIALIZED (
 SELECT i,word,first_day,first_day+p-1 AS target,p::integer AS p,m,
 row_number() OVER (PARTITION BY i,m ORDER BY p) AS expected
 FROM words CROSS JOIN LATERAL unnest(word) WITH ORDINALITY AS a(m,p)
), result AS (
 SELECT i,p,m,x.guess,expected,x.patched FROM days
 CROSS JOIN LATERAL stage51_patch.resolve_day(first_day,target,word) x
)
SELECT i,p,m,guess,expected,patched FROM result ORDER BY i,p
) TO STDOUT WITH (FORMAT CSV,HEADER true);
