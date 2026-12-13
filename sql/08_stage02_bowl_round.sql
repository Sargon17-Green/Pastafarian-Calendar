-- கட்டம் 2, பகுதி 6. 46 கற்களில் ஒன்றுக்கான தனித்த கிண்ணக் கலப்பு.
-- தமிழ்: ஒவ்வொரு கிண்ணச் சுற்றும் துல்லியமான numeric முழு எண்களால் கணக்கிடப்படுகிறது.
-- 03 துல்லியக் கணக்கு, 04 கல் நிலைகள், 07 வரிசைமாற்றங்கள் ஆகியவை தேவை.
-- ஒப்புநிலைப் பெயர்வெளி, நினைவகம், மிதவை எண்கள், மாற்றத்தக்க பொது நிலை இல்லை.
CREATE OR REPLACE FUNCTION pastafari_sql_tamil.stir_stone_kind_by_position(p_position integer)
RETURNS integer LANGUAGE SQL IMMUTABLE STRICT AS $$
    SELECT (ARRAY[1,2,3,4,5,1]::integer[])[p_position]
$$;

-- கல் நிலை ஒன்றில் தொடங்கும் சுற்று எண்ணை மட்டுமே சார்ந்தது. பழைய வழியில்
-- சுற்றுக்கு ஒன்பது முறை stone_value அழைத்தபோது ஒவ்வொரு முறையும்
-- ஒரே stone_state(p_i) மீள்கட்டப்பட்டது. இங்கு ஒருமுறை கணக்கிட்டு ஐந்து புலங்களையும் வாசிக்கிறோம்.
-- துல்லிய மதிப்பை இந்த அழைப்புக்குள் மட்டுமே மீண்டும் பயன்படுத்துகிறோம். பகிர்ந்த நிலை இல்லை.
CREATE OR REPLACE FUNCTION pastafari_sql_tamil.bowl_round(
    p_bowls numeric[], p_drop numeric, p_i integer
)
RETURNS numeric[] LANGUAGE SQL STABLE STRICT AS $$
    WITH ordering AS (
        SELECT pastafari_sql_tamil.bowl_order_from_drop(p_drop) AS ord
        WHERE p_i BETWEEN 1 AND 46
          AND p_drop = trunc(p_drop)
          AND p_drop <> 'NaN'::numeric
          AND array_ndims(p_bowls) = 1
          AND array_lower(p_bowls,1) = 1
          AND array_length(p_bowls,1) = 6
          AND array_position(p_bowls,NULL::numeric) IS NULL
    ), stone AS MATERIALIZED (
        SELECT pastafari_sql_tamil.stone_state(p_i) AS stone_data
        FROM ordering
    ), positions AS (
        SELECT id,array_position(o.ord,id) AS pos,o.ord,s.stone_data
        FROM ordering AS o
        CROSS JOIN stone AS s
        CROSS JOIN generate_series(1,6) AS g(id)
    ), neighbors AS (
        SELECT id,pos,
          ord[CASE WHEN pos=1 THEN 6 ELSE pos-1 END] AS prev_id,
          ord[CASE WHEN pos=6 THEN 1 ELSE pos+1 END] AS next_id,
          stone_data
        FROM positions
    ), poured AS (
        SELECT id,pos,prev_id,next_id,stone_data,
          CASE pos
            WHEN 1 THEN pastafari_sql_tamil.save_value(
                p_drop*p_drop + (stone_data).wheat*p_bowls[id]+3*p_i)
            WHEN 2 THEN pastafari_sql_tamil.save_value(
                p_drop*p_drop + (stone_data).barley*p_bowls[id]+5*p_i)
            WHEN 3 THEN pastafari_sql_tamil.save_value(
                p_drop*p_drop + (stone_data).salt*p_bowls[id]+7*p_i)
            ELSE 0::numeric
          END AS pour
        FROM neighbors
    ), mixtures AS (
        SELECT id,pos,prev_id,next_id,
          p_bowls[id] + 2*p_bowls[prev_id] + 3*p_bowls[next_id]
          + pour + p_drop
          + CASE pastafari_sql_tamil.stir_stone_kind_by_position(pos)
              WHEN 1 THEN (stone_data).wheat
              WHEN 2 THEN (stone_data).barley
              WHEN 3 THEN (stone_data).salt
              WHEN 4 THEN (stone_data).bitter
              WHEN 5 THEN (stone_data).red
              ELSE NULL::numeric
            END AS mix
        FROM poured
    )
    SELECT array_agg(
      pastafari_sql_tamil.save_value(
        mix*mix + 5*p_bowls[prev_id]*p_bowls[next_id] + p_i*pos)
      ORDER BY id
    )
    FROM mixtures
$$;
