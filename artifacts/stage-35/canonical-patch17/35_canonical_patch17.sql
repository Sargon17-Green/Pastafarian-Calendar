-- பழைய தரவரிசையைப் பிடித்து, அடுத்தடுத்த சமநீளத் தொடர்களுக்குள் மட்டும் திருத்துதல்.
CREATE FUNCTION pastafari_sql_tamil.year5000_rank_patch17(p_days numeric[],p_day numeric)
RETURNS TABLE(candidate_rank bigint,open_pos integer,close_pos integer,day_length numeric,source_ord bigint)
LANGUAGE SQL IMMUTABLE STRICT AS $sql$
 WITH legacy AS MATERIALIZED (
   SELECT * FROM pastafari_sql_tamil.year5000_legacy_discovery17(p_days,p_day)
 ), boundaries AS (
   SELECT *,CASE WHEN lag(day_length) OVER (ORDER BY candidate_rank) IS DISTINCT FROM day_length THEN 1 ELSE 0 END AS new_run
   FROM legacy
 ), runs AS (
   SELECT *,sum(new_run) OVER (ORDER BY candidate_rank ROWS UNBOUNDED PRECEDING) AS run_id
   FROM boundaries
 ), repaired AS (
   SELECT min(candidate_rank) OVER (PARTITION BY run_id)
          +row_number() OVER (PARTITION BY run_id ORDER BY p_days[open_pos])-1 AS repaired_rank,
          open_pos,close_pos,day_length,source_ord
   FROM runs
 )
 SELECT repaired_rank,open_pos,close_pos,day_length,source_ord FROM repaired ORDER BY repaired_rank
$sql$;
