-- கட்டம் 34 / DISCOVERY17: தனிமைப்படுத்தப்பட்ட முன்தணிக்கை; ஏற்பு அல்ல.
-- நியமன மூலம்: 06-implementation-prompt.md, வரிகள் 822–828, 2471–2500, 4151–4169.
-- முன்நிபந்தனை: கட்டம் 33 மற்றும் அதன் சார்புகள் ஏற்றப்பட்ட தனி PostgreSQL அமர்வு.
-- உள்ளீடு: 1-அடிப்படை ஏறுவரிசை வாயில் நாட்கள் 0,42,...,420; கணக்கீட்டு நாள் 210.
-- கட்டம் 33 வெளியீட்டின் வரிசை மாற்றப்படாமல் முதலில் சோதிக்கப்படுகிறது.
-- தலைகீழ் உள்ளீடு கட்டுப்படுத்தப்பட்ட செயற்கை அழுத்தச் சோதனை மட்டுமே.
-- உண்மையான வழியில் RED கிடைக்கவில்லை என்றால் DISCOVERY17 ஏற்பு இல்லை.
-- உற்பத்தி SQL, PATCH17, தேர்வி, அல்லது முந்தைய வரையறைகள் மாற்றப்படவில்லை.
\set ON_ERROR_STOP on
BEGIN;
SET LOCAL statement_timeout = '30s';
CREATE TEMP TABLE discovery17_input ON COMMIT DROP AS
SELECT c.open_pos, c.close_pos, c.gap_count, c.day_length, c.ordinality AS source_ord
FROM pastafari_sql_tamil.year_candidates_patch16(ARRAY[0,42,84,126,168,210,252,294,336,378,420]::numeric[])
WITH ORDINALITY AS c(open_pos,close_pos,gap_count,day_length,ordinality)
WHERE (c.open_pos-1)*42 < 210 AND 210 <= (c.close_pos-1)*42;

-- மூல வரிசையிலுள்ள சமநீளத் தொடர்புகளைத் தக்கவைக்கும் பழைய முறை.
CREATE TEMP VIEW discovery17_legacy AS
SELECT mode, open_pos, close_pos,
       row_number() OVER (PARTITION BY mode ORDER BY day_length,
         CASE WHEN mode=0 THEN source_ord ELSE -source_ord END) AS candidate_rank
FROM discovery17_input CROSS JOIN (VALUES (0),(1)) AS modes(mode);

-- தனி நியமனக் கணக்கீடு: கட்டம் 33 வெளியீட்டையோ பழைய வரிசையையோ சாராது.
CREATE TEMP VIEW discovery17_reference AS
SELECT i+1 AS open_pos, j+1 AS close_pos,
       row_number() OVER (ORDER BY (j-i)*42,i*42) AS candidate_rank
FROM generate_series(0,10) AS a(i) CROSS JOIN generate_series(0,10) AS b(j)
WHERE j-i>=6 AND (j-i)*42 BETWEEN 252 AND 5778
  AND i*42 < 210 AND 210 <= j*42;

CREATE TEMP VIEW discovery17_comparison AS
SELECT l.mode,l.candidate_rank,l.open_pos,l.close_pos,
       r.open_pos AS reference_open,r.close_pos AS reference_close,
       (l.open_pos,l.close_pos) IS DISTINCT FROM (r.open_pos,r.close_pos) AS differs
FROM discovery17_legacy l JOIN discovery17_reference r USING(candidate_rank);

DO $qa$
BEGIN
 IF (SELECT count(*) FROM discovery17_input) <> 15
 OR (SELECT count(*) FROM discovery17_reference) <> 15
 OR (SELECT count(*) FROM discovery17_comparison) <> 30
 OR EXISTS (SELECT open_pos,close_pos FROM discovery17_input EXCEPT SELECT open_pos,close_pos FROM discovery17_reference)
 OR EXISTS (SELECT open_pos,close_pos FROM discovery17_reference EXCEPT SELECT open_pos,close_pos FROM discovery17_input)
 THEN RAISE EXCEPTION 'வேட்பாளர் தொகுப்பு பொருந்தவில்லை'; END IF;
 IF (SELECT count(*) FROM discovery17_comparison WHERE mode=0 AND differs) <> 0
 THEN RAISE EXCEPTION 'இயல்பான வரிசை பற்றிய முன்கணிப்பு மாறியுள்ளது'; END IF;
 IF (SELECT count(*) FROM discovery17_comparison WHERE mode=1 AND differs) <> 12
 THEN RAISE EXCEPTION 'செயற்கை அழுத்தச் சோதனை பொருந்தவில்லை'; END IF;
END
$qa$;
SELECT * FROM discovery17_comparison ORDER BY mode,candidate_rank;
SELECT mode,count(*) AS total,count(*) FILTER (WHERE differs) AS mismatches
FROM discovery17_comparison GROUP BY mode ORDER BY mode;
ROLLBACK;
-- தனி முழு எண் முன்கணிப்பு: 15 வேட்பாளர்கள்; இயல்பான வரிசை 0/15 வேறுபாடு;
-- தலைகீழ் வரிசை 12/15 வேறுபாடு; முதல் இடம் (5,11) எதிராக (1,7).
-- இந்தக் கோப்பு இயல்பான வழியில் RED இருப்பதாகக் கூறவில்லை.
-- அடுத்த வாயில்: உண்மை உள்ளீட்டு வரிசையின் தோற்றத்தையும் உண்மை வாயில் மாதிரிகளையும் ஆய்வு செய்யவும்;
-- கட்டம் 01–33 பின்னடைவு, மூலப் பூட்டுகள், முடிந்த இயக்கம் மற்றும் ZIP சான்றுகள் தேவை.
