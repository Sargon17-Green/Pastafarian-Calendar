\set ON_ERROR_STOP on
-- எல்லைகளுக்கு வெளியே அல்லது முழு எண் அல்லாத வரிசையில் பகிர்வு கிடைக்கக் கூடாது.
DO $check$
BEGIN
 IF EXISTS (
   SELECT FROM (VALUES (NULL,6,1,1::numeric),(7,NULL,1,1),(7,6,-1,1),
    (7,6,8,1),(7,6,1,NULL),(7,6,1,1.5),(7,6,1,0),(7,6,1,-1),
    (7,6,1,6),(7,5,1,1),(5,6,1,1),(13,6,1,1),(7,8,1,1),
    (7,6,1,'NaN'),(7,6,1,'Infinity'),(7,6,1,'-Infinity')) AS x(g,k,r,q)
   CROSS JOIN LATERAL stage43_patch.partition_at(x.g,x.k,x.r,x.q)
 ) OR stage42_legacy.partition_at(7,6,1,6) IS DISTINCT FROM ARRAY[2,1,1,1,1,1]
 THEN RAISE EXCEPTION 'எல்லைச் சோதனை தோல்வி'; END IF;
END
$check$;

-- ஒவ்வொரு குடும்பத்திலும் C(G−1,K−1)+1 வரை கேட்கவும்.
-- உள் எல்லைக்குப் பின் மீதமுள்ள எல்லாத் தவறான தரவரிசைகளும் இதனால் சோதிக்கப்படும்.
COPY (
 SELECT x.g,y.k,z.r,b.q,trim_scale(p.family_size) AS family_size,
        array_to_string(p.parts,':') AS parts
 FROM generate_series(6,12) AS x(g)
 CROSS JOIN LATERAL generate_series(6,x.g) AS y(k)
 CROSS JOIN LATERAL (SELECT n FROM generate_series(0,x.g) v(n)
                     UNION ALL SELECT NULL::integer) AS z(r)
 CROSS JOIN LATERAL generate_series(1,1+div(factorial(x.g-1),
                 factorial(y.k-1)*factorial(x.g-y.k))::integer) AS b(q)
 CROSS JOIN LATERAL stage43_patch.partition_at(x.g,y.k,z.r,b.q) AS p
 ORDER BY x.g,y.k,z.r NULLS LAST,b.q
) TO STDOUT WITH (FORMAT CSV, HEADER true);
