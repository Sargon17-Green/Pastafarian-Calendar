DO $check$
BEGIN
 IF EXISTS(SELECT FROM (VALUES (251,3),(5779,47),(252,2),(252,48),(370,3),
      (NULL,3),(252,NULL),(-2147483647,2147483647)) v(d,k)
    WHERE stage47_patch.virtuallegacylist(d,k) IS NOT NULL OR stage47_patch.itemat1(d,k,1) IS NOT NULL)
 OR EXISTS(SELECT FROM unnest(ARRAY[0,-1,7022,1.5,'NaN','Infinity','-Infinity',NULL]::numeric[]) v(q)
    WHERE stage47_patch.itemat1(252,3,q) IS NOT NULL)
 OR stage46_legacy.materialize(2984,47) IS NOT NULL
 OR stage47_patch.virtuallegacylist(2984,47) IS DISTINCT FROM stage46_legacy.size_of(2984,47)
 THEN RAISE EXCEPTION 'வரம்பு அல்லது முந்தைய எதிர்சான்று மாறியது'; END IF;
END
$check$;
COPY (
 WITH small(d,k) AS (VALUES (252,3),(368,3),(369,3),(488,4),(5778,47)),
 families AS MATERIALIZED (SELECT d,k,stage47_patch.virtuallegacylist(d,k) AS cnt FROM small)
 SELECT d,k,q,array_to_string(stage47_patch.itemat1(d,k,q),':') AS parts
 FROM families CROSS JOIN LATERAL generate_series(1,cnt::integer) AS seq(q)
 ORDER BY d,k,q
) TO STDOUT WITH (FORMAT CSV,HEADER true);
