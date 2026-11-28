-- Stage03 PATCH 01: பழைய மீதியின் பூச்சியம் SAVE விதிக்கு முரணானது.
-- பழைய செயற்கூறு மாற்றப்படவில்லை; பூச்சியத்தை M ஆக மாற்றுவது மட்டுமே சமமான வழிமாற்றி.
CREATE FUNCTION pastafari_sql_tamil.save_patch(p_x numeric)
RETURNS numeric
LANGUAGE SQL IMMUTABLE STRICT AS $$
    WITH legacy AS MATERIALIZED (
        SELECT pastafari_sql_tamil.old_remainder(p_x) AS r
    )
    SELECT CASE WHEN r = 0 THEN 170141183460469231731687303715884105727::numeric
                ELSE r END
    FROM legacy
$$;

CREATE OR REPLACE FUNCTION pastafari_sql_tamil.save_value(p_x numeric)
RETURNS numeric
LANGUAGE SQL IMMUTABLE STRICT AS $$
    SELECT pastafari_sql_tamil.save_patch(p_x)
$$;
