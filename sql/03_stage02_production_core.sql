-- கட்டம் 2, பகுதி 1. முதன்மைச் செயலாக்கம் சோதனை அல்லது ஒப்புநிலைப் பெயர்வெளியை ஏற்றவோ அழைக்கவோ செய்யாது.
-- எல்லா மதிப்புகளும் PostgreSQL numeric வகையில் குறிக்கப்படும் துல்லிய முழு எண்கள்.
-- நாள்காட்டி விடையின் இறுதி ஐந்து கூறுகளும் இப்பகுதியில் செயலாக்கப்படவில்லை.
CREATE TYPE pastafari_sql_tamil.work_counts AS (
    action numeric,
    target numeric,
    distance numeric,
    connection numeric,
    direction integer
);

CREATE OR REPLACE FUNCTION pastafari_sql_tamil.save_modulus()
RETURNS numeric LANGUAGE SQL IMMUTABLE AS $$
    SELECT 170141183460469231731687303715884105727::numeric
$$;

CREATE OR REPLACE FUNCTION pastafari_sql_tamil.foundation_day()
RETURNS numeric LANGUAGE SQL IMMUTABLE AS $$
    SELECT (-15055671)::numeric
$$;

-- முழு எண் x, நேர்ம முழு எண் d ஆகியவற்றுக்கு மட்டும் வரையறுக்கப்பட்ட யூக்ளிடிய ஈவு.
CREATE OR REPLACE FUNCTION pastafari_sql_tamil.floor_div(p_x numeric, p_d numeric)
RETURNS numeric LANGUAGE SQL IMMUTABLE STRICT AS $$
    SELECT CASE
        WHEN p_d <= 0 OR p_d <> trunc(p_d) OR p_x <> trunc(p_x)
            THEN NULL::numeric
        WHEN p_x >= 0 THEN div(p_x,p_d)
        ELSE -div(-p_x+p_d-1,p_d)
    END
$$;

-- வகுபடும் எண் எதிர்மமாக இருந்தாலும் 0 <= result < d.
CREATE OR REPLACE FUNCTION pastafari_sql_tamil.regular_mod(p_x numeric, p_d numeric)
RETURNS numeric LANGUAGE SQL IMMUTABLE STRICT AS $$
    SELECT p_x-pastafari_sql_tamil.floor_div(p_x,p_d)*p_d
$$;

-- மூடிய வீச்சு [1,M]. பூச்சிய மீதி M ஆகும்.
CREATE OR REPLACE FUNCTION pastafari_sql_tamil.save_value(p_x numeric)
RETURNS numeric LANGUAGE SQL IMMUTABLE STRICT AS $$
    SELECT 1+pastafari_sql_tamil.regular_mod(
        p_x-1,pastafari_sql_tamil.save_modulus()
    )
$$;

-- அடித்தள நாளின் எண்ணிக்கை 1. அதற்கு முந்தைய நாள்களுக்கு இரட்டை எண்கள்.
CREATE OR REPLACE FUNCTION pastafari_sql_tamil.day_count(p_day numeric)
RETURNS numeric LANGUAGE SQL IMMUTABLE STRICT AS $$
    SELECT CASE
        WHEN p_day <> trunc(p_day) THEN NULL::numeric
        WHEN p_day = pastafari_sql_tamil.foundation_day() THEN 1::numeric
        WHEN p_day > pastafari_sql_tamil.foundation_day()
            THEN 2*(p_day-pastafari_sql_tamil.foundation_day())+1
        ELSE 2*(pastafari_sql_tamil.foundation_day()-p_day)
    END
$$;

-- இரண்டு உள்ளீட்டு நாள் எண்களிலிருந்து முதன்மை வழியின் முதல் கணக்கு.
-- ஒப்புநிலைச் செயலாக்கம், நிலையான நினைவகம், மாற்றத்தக்க பொது நிலை எதுவும் இல்லை.
CREATE OR REPLACE FUNCTION pastafari_sql_tamil.work_counts(
    p_calculation_day numeric,p_target_day numeric
)
RETURNS pastafari_sql_tamil.work_counts
LANGUAGE SQL IMMUTABLE STRICT AS $$
    SELECT ROW(
        pastafari_sql_tamil.day_count(p_calculation_day),
        pastafari_sql_tamil.day_count(p_target_day),
        abs(p_target_day-p_calculation_day)+1,
        pastafari_sql_tamil.day_count(p_calculation_day)
          + pastafari_sql_tamil.day_count(p_target_day),
        CASE
          WHEN p_target_day<p_calculation_day THEN 1
          WHEN p_target_day=p_calculation_day THEN 2
          ELSE 3
        END
    )::pastafari_sql_tamil.work_counts
    WHERE p_calculation_day=trunc(p_calculation_day)
      AND p_target_day=trunc(p_target_day)
$$;
