-- கட்டம் 2, பகுதி 14. ஆண்டு 5000க்கான வாயில் சாளரமும் சாற்றின் தரவரிசைத் தேர்வும்.
-- தமிழ்: ஆண்டு 5000 வாயில் சாளரமும் சாஸ் தரவரிசைத் தேர்வும்.
-- முதன்மை வழியில் ஒப்புநிலைப் பெயர்வெளி, மாற்றத்தக்க நினைவகம், தற்காலிக அட்டவணை இல்லை.
-- நாள் சாளரம் [p_calculation_day-5778, p_calculation_day+5778].
-- இரு பக்கங்களிலும் தலா ஒரு காவல் வாயில் சேர்க்கப்படுகிறது.
CREATE TYPE pastafari_sql_tamil.year_rec AS (
  year_number numeric,
  open_gate_index numeric,
  close_gate_index numeric,
  open_gate_day numeric,
  close_gate_day numeric
);

-- கீழ்க் காவல் வாயிலிலிருந்து மேல் காவல் வாயில் வரை அடுத்தடுத்த வாயில் நாள்களைத் தருகிறோம்.
-- இடைவெளி வரம்புகளால் அணி நீளம் 15..280 என்று நிரூபிக்க முடியும்.
-- அடித்தளத்திலிருந்து இரு திசைகளில் வரம்புடன் நடப்பதால் தனித்தனிக் குறியீட்டுத் தேடலும்
-- கீழ்க் காவல் வாயிலுக்கான மீண்டும் மீண்டும் நிகழும் gate_day(index) கணக்கும் தவிர்க்கப்படுகின்றன.
CREATE OR REPLACE FUNCTION pastafari_sql_tamil.year5000_gate_window(p_calculation_day numeric)
RETURNS TABLE(first_gate_index numeric, gate_days numeric[])
LANGUAGE SQL STABLE STRICT AS $fast$
WITH RECURSIVE
base AS MATERIALIZED (
  SELECT pastafari_sql_tamil.foundation_day() AS foundation,
         p_calculation_day-5778::numeric AS lower_day,
         p_calculation_day+5778::numeric AS upper_day
  -- PostgreSQL NUMERIC வகையின் சிறப்பு மதிப்புகள் தமது trunc முடிவுக்குச் சமமானவை.
  -- இரு வாயில் நடைகளுக்கும் முன்பே அவற்றை மறுக்கிறோம். முடிவுறு முழு எண் வரம்பு மாறாது.
  WHERE p_calculation_day NOT IN ('NaN'::numeric,'Infinity'::numeric,'-Infinity'::numeric)
    AND p_calculation_day=trunc(p_calculation_day)
),
starts AS (
  SELECT 1::integer AS dir,0::numeric AS gate_index,
         foundation AS gate_day,upper_day AS limit_day FROM base
  UNION ALL
  SELECT -1::integer,0::numeric,foundation,lower_day FROM base
),
walk(dir,gate_index,gate_day,limit_day,sentinel_done) AS (
  SELECT dir,gate_index,gate_day,limit_day,false FROM starts
  UNION ALL
  SELECT w.dir,w.gate_index+w.dir,
         w.gate_day+CASE
           WHEN w.dir=1 THEN pastafari_sql_tamil.positive_gate_gap(w.gate_index+1)
           ELSE -pastafari_sql_tamil.negative_gate_gap(1-w.gate_index)
         END,
         w.limit_day,
         CASE WHEN w.dir=1 THEN w.gate_day>=w.limit_day
              ELSE w.gate_day<=w.limit_day END
  FROM walk w WHERE NOT w.sentinel_done
),
gates AS MATERIALIZED (
  SELECT DISTINCT ON (gate_index) gate_index,gate_day
  FROM walk ORDER BY gate_index,dir DESC
),
edges AS MATERIALIZED (
  SELECT max(g.gate_index) FILTER (WHERE g.gate_day<=b.lower_day)-1 AS lo,
         min(g.gate_index) FILTER (WHERE g.gate_day>=b.upper_day)+1 AS hi
  FROM gates g CROSS JOIN base b
)
SELECT min(g.gate_index),array_agg(g.gate_day ORDER BY g.gate_index)
FROM gates g CROSS JOIN edges e
WHERE g.gate_index BETWEEN e.lo AND e.hi
HAVING count(*) BETWEEN 15 AND 280
$fast$;

-- வேட்பாளர்களின் துல்லிய எண்ணிக்கைக்குள் ஒரே நாளுக்கான சாற்றிலிருந்து கிண்ணம் 1, முத்திரை 10 மூலம்
-- ஒன்றில் தொடங்கும் தரவரிசையைப் பெறுகிறோம். அதற்குரிய இணையே தேர்வு.
CREATE OR REPLACE FUNCTION pastafari_sql_tamil.year5000(
  p_calculation_day numeric
) RETURNS pastafari_sql_tamil.year_rec
LANGUAGE SQL STABLE STRICT AS $sql$
WITH window_data AS MATERIALIZED (
  SELECT first_gate_index,gate_days
  FROM pastafari_sql_tamil.year5000_gate_window(p_calculation_day)
), candidates AS MATERIALIZED (
  SELECT c.*
  FROM window_data AS w
  CROSS JOIN LATERAL pastafari_sql_tamil.year5000_gate_pairs(
    p_calculation_day,w.first_gate_index,w.gate_days
  ) AS c
), selected_rank AS MATERIALIZED (
  SELECT CASE WHEN count(*)>0 THEN
    pastafari_sql_tamil.choose_rank(
      pastafari_sql_tamil.ask_bowl(
        pastafari_sql_tamil.sauce(p_calculation_day,p_calculation_day),1,10
      ),
      max(candidate_count)::numeric
    )
  END AS rank1
  FROM candidates
)
SELECT ROW(
  5000::numeric,
  c.open_gate_index,
  c.close_gate_index,
  c.open_gate_day,
  c.close_gate_day
)::pastafari_sql_tamil.year_rec
FROM candidates AS c
CROSS JOIN selected_rank AS r
WHERE c.candidate_rank=r.rank1
$sql$;
