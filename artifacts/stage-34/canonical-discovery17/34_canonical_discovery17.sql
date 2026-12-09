-- உரிமையாளர் அனுமதித்த செயற்கை வரலாற்றுக் குறைபாடு; உற்பத்திப் பாதை அல்ல.
-- கட்டம் 33 இன் உண்மையான வேட்பாளர்கள் மாறாது; பட்டியல் பின்னோக்கிச் சேர்க்கப்படுகிறது.
CREATE FUNCTION pastafari_sql_tamil.year5000_legacy_discovery17(p_days numeric[], p_day numeric)
RETURNS TABLE(candidate_rank bigint,open_pos integer,close_pos integer,day_length numeric,source_ord bigint)
LANGUAGE SQL IMMUTABLE STRICT AS $sql$
 WITH collected AS MATERIALIZED (
   SELECT c.open_pos,c.close_pos,c.day_length,
          row_number() OVER (ORDER BY c.open_pos DESC,c.close_pos DESC) AS source_ord
   FROM pastafari_sql_tamil.year_candidates_patch16(p_days) c
   WHERE p_day NOT IN ('NaN'::numeric,'Infinity'::numeric,'-Infinity'::numeric)
     AND p_day=trunc(p_day)
     AND p_days[c.open_pos]<p_day AND p_day<=p_days[c.close_pos]
 )
 SELECT row_number() OVER (ORDER BY day_length,source_ord),
        open_pos,close_pos,day_length,source_ord
 FROM collected ORDER BY 1
$sql$;
