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
SELECT to_jsonb(result) FROM result ORDER BY i,p;
