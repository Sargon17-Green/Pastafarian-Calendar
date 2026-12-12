WITH years AS MATERIALIZED (
 SELECT * FROM jsonb_to_recordset(:'rows'::jsonb) AS f(label text,yr integer,o integer,k integer)
), bounds AS MATERIALIZED (
 SELECT label,min(yr) AS first_year,min(o) AS lo,max(k) AS hi,
        array_prepend(min(o)::numeric,array_agg(k::numeric ORDER BY yr)) AS gates
 FROM years GROUP BY label
), cases AS MATERIALIZED (
 SELECT label,5000 AS anchor,t,first_year,gates FROM bounds b CROSS JOIN LATERAL (
  SELECT lo+1 AS t UNION ALL SELECT hi UNION ALL
  SELECT y.o+shift FROM years y CROSS JOIN generate_series(-1,1) z(shift)
  WHERE y.label=b.label AND y.o>lo
 ) targets
), result AS (
 SELECT c.label,c.anchor,c.t,stage52_legacy.find_year(first_year,gates,anchor,t) AS legacy,y.yr AS correct
 FROM cases c JOIN years y ON y.label=c.label AND c.t>y.o AND c.t<=y.k
)
SELECT to_jsonb(result) FROM result ORDER BY label,anchor,t;
