DO $test$
DECLARE
 a numeric[] := ARRAY[-252,0,5778,6030];
BEGIN
 IF (SELECT count(*) FROM stage53_patch.find_year(-1,a,1,-252)
       WHERE legacy=-1 AND patched IS NULL)<>1
 OR EXISTS(SELECT FROM (VALUES (-251,-1),(0,-1),(1,0),(5778,0),(5779,1),(6030,1)) x(t,v)
    CROSS JOIN generate_series(-1,1) z(anchor)
    WHERE (SELECT patched FROM stage53_patch.find_year(-1,a,anchor,t)) IS DISTINCT FROM v::numeric)
 OR EXISTS(SELECT FROM (VALUES (a,-2,0::numeric),(a,1,6031),(a,0,1.5),(a,0,'NaN'),
      (a,0,NULL),(a,3,500),('{}'::numeric[],0,0),(ARRAY[0,251]::numeric[],0,1),
      (ARRAY[0,5779]::numeric[],0,1),(ARRAY[0,5780]::numeric[],0,1),
      (ARRAY[0,5781]::numeric[],0,1),(ARRAY[0,NULL]::numeric[],0,1)) v(g,b,d)
    CROSS JOIN LATERAL stage53_patch.find_year(0,g,b,d))
 THEN RAISE EXCEPTION 'ஆண்டு எல்லைச் சோதனை தோல்வி'; END IF;
END
$test$;
COPY (
WITH years AS MATERIALIZED (
 SELECT * FROM jsonb_to_recordset(:'rows'::jsonb) AS f(label text,yr integer,o integer,k integer)
), bounds AS MATERIALIZED (
 SELECT label,min(yr) AS first_year,min(o) AS lo,max(k) AS hi,
        array_prepend(min(o)::numeric,array_agg(k::numeric ORDER BY yr)) AS gates
 FROM years GROUP BY label
), cases AS MATERIALIZED (
 SELECT b.label,yr AS anchor,t,first_year,gates FROM bounds b
 JOIN years a ON a.label=b.label CROSS JOIN LATERAL generate_series(lo+1,hi) AS v(t)
), result AS (
 SELECT c.label,c.anchor,c.t,z.legacy,y.yr AS correct,z.patched
 FROM cases c JOIN years y ON y.label=c.label AND c.t>y.o AND c.t<=y.k
 CROSS JOIN LATERAL stage53_patch.find_year(first_year,gates,anchor,t) z
)
SELECT label,anchor,t,legacy,correct,patched FROM result ORDER BY label,anchor,t
) TO STDOUT WITH (FORMAT CSV,HEADER true);
