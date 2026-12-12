DO $check$
BEGIN
 IF EXISTS(SELECT FROM (VALUES (251,3),(5779,47),(252,2),(252,48),(370,3),
      (NULL,3),(252,NULL),(-2147483647,2147483647)) v(d,k)
    WHERE stage46_legacy.size_of(d,k) IS NOT NULL OR stage46_legacy.materialize(d,k) IS NOT NULL)
 OR (stage46_legacy.size_of(2984,47)>2147483648) IS NOT TRUE
 OR stage46_legacy.materialize(2984,47) IS NOT NULL
 THEN RAISE EXCEPTION 'வரம்பு அல்லது நினைவக எதிர்சான்று தவறு'; END IF;
END
$check$;
COPY (
 WITH small(d,k) AS (VALUES (252,3),(368,3),(369,3),(488,4),(5778,47)),
 lists AS MATERIALIZED (SELECT d,k,stage46_legacy.materialize(d,k) AS items FROM small)
 SELECT d,k,1+(idx-1)/k AS q,string_agg(piece::text,':' ORDER BY idx) AS parts
 FROM lists CROSS JOIN LATERAL unnest(items) WITH ORDINALITY AS a(piece,idx)
 GROUP BY d,k,1+(idx-1)/k ORDER BY d,k,q
) TO STDOUT WITH (FORMAT CSV,HEADER true);
