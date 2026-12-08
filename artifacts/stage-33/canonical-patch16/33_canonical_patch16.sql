-- Stage33 PATCH16 isolated successor. Keep historical 5781 enumeration unchanged.
-- Filter only after the actual historical route has returned its candidates.
CREATE FUNCTION pastafari_sql_tamil.year_candidates_patch16(p_days numeric[])
RETURNS TABLE(open_pos integer, close_pos integer, gap_count integer, day_length numeric)
LANGUAGE SQL IMMUTABLE STRICT AS $sql$
 WITH legacy AS MATERIALIZED (
   SELECT c.open_pos,c.close_pos,c.gap_count,c.day_length
   FROM pastafari_sql_tamil.legacy_year_candidates_discovery16(p_days) AS c
 )
 SELECT l.open_pos,l.close_pos,l.gap_count,l.day_length
 FROM legacy l
 WHERE l.day_length <= 5778
 ORDER BY l.open_pos,l.close_pos
$sql$;
