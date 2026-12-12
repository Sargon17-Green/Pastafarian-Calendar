\set ON_ERROR_STOP on
-- தனித்த சோதனைத் தரவுத்தளத்தில் மட்டும் இயக்கவும்.
DO $check$
DECLARE n integer;
BEGIN
 IF EXISTS(SELECT 1 FROM stage42_legacy.family(NULL,6,1))
 OR EXISTS(SELECT 1 FROM stage42_legacy.family(7,NULL,1))
 OR EXISTS(SELECT 1 FROM stage42_legacy.family(5,6,1))
 OR EXISTS(SELECT 1 FROM stage42_legacy.family(13,6,1))
 OR EXISTS(SELECT 1 FROM stage42_legacy.family(7,5,1))
 OR EXISTS(SELECT 1 FROM stage42_legacy.family(7,8,1))
 OR EXISTS(SELECT 1 FROM stage42_legacy.family(7,6,-1))
 OR EXISTS(SELECT 1 FROM stage42_legacy.family(7,6,8))
 OR stage42_legacy.partition_at(7,6,1,NULL) IS NOT NULL
 OR stage42_legacy.partition_at(7,6,1,0) IS NOT NULL
 OR stage42_legacy.partition_at(7,6,1,7) IS NOT NULL
 OR stage42_legacy.partition_at(7,6,1,1.5) IS NOT NULL
 THEN RAISE EXCEPTION 'தவறான உள்ளீடு நிராகரிக்கப்படவில்லை'; END IF;
 SELECT count(*) INTO n
 FROM generate_series(6,12) g(g)
 CROSS JOIN LATERAL generate_series(6,g.g) k(k)
 CROSS JOIN LATERAL stage42_legacy.family(g.g,k.k,NULL) f
 WHERE stage42_legacy.partition_at(g.g,k.k,NULL,f.family_rank)
       IS DISTINCT FROM f.parts;
 IF n<>0 THEN RAISE EXCEPTION 'வரிசைத் தேர்வு வேறுபாடு: %',n; END IF;
 IF stage42_legacy.partition_at(7,6,1,6)
      IS DISTINCT FROM ARRAY[2,1,1,1,1,1]
 THEN RAISE EXCEPTION 'முதல் எதிர்சான்று பொருந்தவில்லை'; END IF;
END
$check$;

COPY (
 SELECT g.g,k.k,r.r,f.family_rank,array_to_string(f.parts,':') AS parts
 FROM generate_series(6,12) g(g)
 CROSS JOIN LATERAL generate_series(6,g.g) k(k)
 CROSS JOIN LATERAL (
   SELECT x FROM generate_series(0,g.g) AS s(x)
   UNION ALL SELECT NULL::integer
 ) r(r)
 CROSS JOIN LATERAL stage42_legacy.family(g.g,k.k,r.r) f
 ORDER BY g.g,k.k,r.r NULLS LAST,f.family_rank
) TO STDOUT WITH (FORMAT CSV,HEADER true);
