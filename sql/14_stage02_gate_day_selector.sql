-- கட்டம் 2, பகுதி 12. வாயில் நாள் கணக்கும் குறியீட்டுத் தேர்வும்.
-- தமிழ்: எல்லை நாள் மற்றும் குறியீட்டு தேர்வு.
-- PostgreSQL numeric மட்டுமே. மாற்றத்தக்க நினைவகமோ ஒப்புநிலைப் பெயர்வெளியோ இயங்குநிலை SQL உரையோ இல்லை.
-- வாயில் குறியீடும் நாளும் முழு எண்கள். முழுமையாகத் தேடும் தேர்விக்கு
-- நிர்ணயிக்கப்பட்ட உச்சவரம்பில்லை. கடக்கும் வாயில்களின் எண்ணிக்கையுடன் கணக்குச் செலவு வளரும்.
CREATE OR REPLACE FUNCTION pastafari_sql_tamil.gate_day(p_index numeric)
RETURNS numeric LANGUAGE SQL STABLE STRICT AS $sql$
  SELECT pastafari_sql_tamil.foundation_day() +
    CASE
      WHEN p_index>0 THEN
        (SELECT sum(pastafari_sql_tamil.positive_gate_gap(k))
         FROM generate_series(1::numeric,p_index,1::numeric) AS g(k))
      WHEN p_index<0 THEN
        -(SELECT sum(pastafari_sql_tamil.negative_gate_gap(k))
          FROM generate_series(1::numeric,-p_index,1::numeric) AS g(k))
      ELSE 0::numeric
    END
  WHERE p_index=trunc(p_index)
$sql$;

-- அடித்தளத்திலிருந்து ஒருமுறை முன்னோக்கியோ பின்னோக்கியோ நடந்து கீழ்க் குறியீட்டைக் காண்கிறோம்.
-- முதலில் எல்லையைக் கடக்கும்போது நடை நிற்கும். நிலையான சேமிப்பு இல்லை.
CREATE OR REPLACE FUNCTION pastafari_sql_tamil.gate_index_at_or_before(p_day numeric)
RETURNS numeric LANGUAGE SQL STABLE STRICT AS $sql$
 WITH RECURSIVE base AS MATERIALIZED (
   SELECT pastafari_sql_tamil.foundation_day() AS foundation
   -- PostgreSQL NUMERIC வகையில் NaN மற்றும் ±Infinity மதிப்புகள் தமது trunc முடிவுக்குச் சமமாகலாம்.
   -- மீள்நடைக்கு முன்பே அவற்றை மறுக்கிறோம். முடிவுறு முழு எண் உள்ளீடுகள் மாறாது.
   WHERE p_day NOT IN ('NaN'::numeric,'Infinity'::numeric,'-Infinity'::numeric)
     AND p_day=trunc(p_day)
 ), walk(gate_index,gate_day) AS (
   SELECT 0::numeric,foundation FROM base
   UNION ALL
   SELECT walk.gate_index + CASE WHEN p_day>=base.foundation THEN 1 ELSE -1 END,
          walk.gate_day + CASE
            WHEN p_day>=base.foundation
              THEN pastafari_sql_tamil.positive_gate_gap(walk.gate_index+1)
            ELSE -pastafari_sql_tamil.negative_gate_gap(abs(walk.gate_index-1))
          END
   FROM walk CROSS JOIN base
   WHERE (p_day>=base.foundation AND walk.gate_day<=p_day)
      OR (p_day<base.foundation AND walk.gate_day>p_day)
 )
 SELECT CASE
   WHEN p_day>=base.foundation THEN max(walk.gate_index) FILTER (WHERE walk.gate_day<=p_day)
   ELSE min(walk.gate_index) FILTER (WHERE walk.gate_day<=p_day)
 END
 FROM walk CROSS JOIN base
 GROUP BY base.foundation
$sql$;

CREATE OR REPLACE FUNCTION pastafari_sql_tamil.gate_index_at_or_after(p_day numeric)
RETURNS numeric LANGUAGE SQL STABLE STRICT AS $sql$
 WITH lower AS MATERIALIZED (
  SELECT pastafari_sql_tamil.gate_index_at_or_before(p_day) AS i
  WHERE p_day=trunc(p_day)
 )
 SELECT i+CASE WHEN pastafari_sql_tamil.gate_day(i)=p_day THEN 0 ELSE 1 END
 FROM lower
$sql$;

CREATE OR REPLACE FUNCTION pastafari_sql_tamil.exact_gate_index(p_day numeric)
RETURNS numeric LANGUAGE SQL STABLE STRICT AS $sql$
 WITH lower AS MATERIALIZED (
  SELECT pastafari_sql_tamil.gate_index_at_or_before(p_day) AS i
  WHERE p_day=trunc(p_day)
 )
 SELECT i FROM lower WHERE pastafari_sql_tamil.gate_day(i)=p_day
$sql$;
