\set ON_ERROR_STOP on
DO $check$
BEGIN
 IF (SELECT count(*)=17 AND count(DISTINCT source_text_tamil)=17
             AND array_agg(canonical_index ORDER BY canonical_index)=ARRAY(SELECT generate_series(1,17))
     FROM pastafari_sql_tamil.source_language_catalog WHERE category='CUTLET') IS NOT TRUE
 OR EXISTS(SELECT 1 FROM (VALUES (0,1,1::numeric),(18,1,1),(7,0,1),(7,8,1),
   (7,6,0),(7,6,5041),(7,6,1.5),(NULL,1,1),(7,NULL,1),(7,6,NULL),
   (7,6,'NaN'),(7,6,'Infinity'),(7,6,'-Infinity')) AS a(n,k,q)
   CROSS JOIN LATERAL stage45_patch.names_at(a.n,a.k,a.q))
 OR stage44_legacy.names_at(17,6,1) IS DISTINCT FROM ARRAY[1,1,1,1,1,1]
 OR pastafari_sql_tamil.cutlet_names_unrank(17,6,1) IS DISTINCT FROM ARRAY[1,2,3,4,5,6]
 THEN RAISE EXCEPTION 'பெயர் அல்லது தரவரிசைச் சோதனை தோல்வி'; END IF;
END
$check$;
COPY (
 WITH sizes AS MATERIALIZED (
   SELECT n,k,div(factorial(n),factorial(n-k)) AS cnt
   FROM unnest(ARRAY[1,2,3,4,5,6,7,17]) a(n)
   CROSS JOIN LATERAL generate_series(CASE WHEN n=17 THEN 6 ELSE 1 END,n) b(k)
 ), cases AS MATERIALIZED (
   SELECT n,k,generate_series(1::numeric,cnt) AS q FROM sizes WHERE n<=7
   UNION ALL
   SELECT n,k,unnest(ARRAY[1,2,17,18,div(cnt,2),cnt-1,cnt]) FROM sizes WHERE n=17
 )
 SELECT c.n,c.k,trim_scale(c.q) AS q,array_to_string(p.legacy,':') AS legacy,
        array_to_string(p.corrected,':') AS prod,array_to_string(p.patched,':') AS patched,p.reused
 FROM cases c CROSS JOIN LATERAL stage45_patch.names_at(c.n,c.k,c.q) AS p
 ORDER BY c.n,c.k,c.q
) TO STDOUT WITH (FORMAT CSV,HEADER true);
