-- கட்டம் 2, பகுதி 8. எல்லாக் கிண்ணச் சுற்றுகளையும் பன்னிரண்டு இறுதிக் கலக்கங்களையும் இணைக்கிறோம்.
-- தமிழ்: 46 கிண்ணச் சுற்றுகளும் பின்னர் 12 கலக்குச் சுற்றுகளும்.
-- 03..09 வரிசைப்படி தேவை. ஒப்புநிலை அல்லது சோதனைப் பெயர்வெளியை ஏற்றவோ அழைக்கவோ செய்வதில்லை.
CREATE TYPE pastafari_sql_tamil.sauce_result AS (
    bowls numeric[],
    order_at_drop_46 integer[]
);

-- வெளியிலிருந்து அழைக்கக்கூடிய தொடக்க நிலையை இங்கு சரிபார்க்கிறோம்.
-- தவறான குறியீடோ SAVE வீச்சுக்கு வெளியிலுள்ள மதிப்போ கொண்ட அணியை ஏற்கக் கூடாது.
CREATE OR REPLACE FUNCTION pastafari_sql_tamil.post_stir_chain(p_bowls numeric[])
RETURNS numeric[] LANGUAGE SQL IMMUTABLE STRICT AS $$
    WITH RECURSIVE chain(stir, bowls) AS (
        SELECT 0, p_bowls
        WHERE array_ndims(p_bowls) = 1
          AND array_lower(p_bowls,1) = 1
          AND array_length(p_bowls,1) = 6
          AND NOT EXISTS (
              SELECT 1 FROM unnest(p_bowls) AS b(v)
              WHERE v IS NULL OR v <> trunc(v)
                OR v < 1 OR v > pastafari_sql_tamil.save_modulus()
          )
        UNION ALL
        SELECT stir+1, pastafari_sql_tamil.post_stir_round(bowls,stir+1)
        FROM chain
        WHERE stir < 12
    )
    SELECT bowls FROM chain WHERE stir = 12
$$;

-- 46வது சொட்டின் வரிசைமாற்றத்தைப் பின்வரும் பன்னிரண்டு கலக்கங்களிலிருந்து தனியே சேமிக்கிறோம்.
-- கிண்ண அணியில் பன்னிரண்டு கலக்கங்களும் முடிந்தபிறகான நிலை இருக்கும்.
CREATE OR REPLACE FUNCTION pastafari_sql_tamil.sauce(
    p_calculation_day numeric, p_target_day numeric
)
RETURNS pastafari_sql_tamil.sauce_result
LANGUAGE SQL STABLE STRICT AS $$
    WITH RECURSIVE input_counts AS (
        SELECT pastafari_sql_tamil.work_counts(
            p_calculation_day,p_target_day
        ) AS counts
    ), input_state AS (
        SELECT pastafari_sql_tamil.initial_bowls(counts) AS first_bowls,
               pastafari_sql_tamil.visible_drops(counts) AS drops
        FROM input_counts
        WHERE counts IS NOT NULL
    ), bowl_steps(step,bowls,drops) AS (
        SELECT 0,first_bowls,drops FROM input_state
        UNION ALL
        SELECT step+1,
               pastafari_sql_tamil.bowl_round(bowls,drops[step+1],step+1),
               drops
        FROM bowl_steps
        WHERE step < 46
    )
    SELECT ROW(
        pastafari_sql_tamil.post_stir_chain(bowls),
        pastafari_sql_tamil.bowl_order_from_drop(drops[46])
    )::pastafari_sql_tamil.sauce_result
    FROM bowl_steps
    WHERE step = 46
$$;
