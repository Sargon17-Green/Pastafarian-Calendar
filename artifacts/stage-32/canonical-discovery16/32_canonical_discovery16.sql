-- Historical ceiling. Do not add the normative filter to this route.
CREATE FUNCTION pastafari_sql_tamil.old_year_candidate_discovery16(gap_count integer, day_length numeric)
RETURNS boolean LANGUAGE SQL IMMUTABLE STRICT AS $sql$
 SELECT gap_count >= 6 AND day_length >= 252 AND day_length <= 5781
$sql$;
CREATE FUNCTION pastafari_sql_tamil.legacy_year_candidates_discovery16(p_days numeric[])
RETURNS TABLE(open_pos integer, close_pos integer, gap_count integer, day_length numeric)
LANGUAGE SQL IMMUTABLE STRICT AS $sql$
 WITH valid AS MATERIALIZED (
 SELECT p_days AS days
 WHERE array_ndims(p_days)=1 AND array_lower(p_days,1)=1
   AND cardinality(p_days) BETWEEN 2 AND 33
   AND NOT EXISTS (
     SELECT 1 FROM generate_subscripts(p_days,1) s(i)
     WHERE p_days[i] IS NULL OR p_days[i] IN ('NaN'::numeric,'Infinity'::numeric,'-Infinity'::numeric)
       OR trunc(p_days[i])<>p_days[i] OR (i>1 AND p_days[i]<=p_days[i-1])
   )
 )
 SELECT a.i,b.j,b.j-a.i,v.days[b.j]-v.days[a.i]
 FROM valid v CROSS JOIN LATERAL generate_subscripts(v.days,1) a(i)
 CROSS JOIN LATERAL generate_subscripts(v.days,1) b(j)
 WHERE b.j>a.i AND pastafari_sql_tamil.old_year_candidate_discovery16(b.j-a.i,v.days[b.j]-v.days[a.i])
 ORDER BY a.i,b.j
$sql$;
