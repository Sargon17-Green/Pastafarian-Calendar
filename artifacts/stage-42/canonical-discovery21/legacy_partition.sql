-- கட்டம்42: தனிமைப்படுத்தப்பட்ட பழைய நடத்தை; உற்பத்தி செயலாக்கம் அல்ல.
-- சோதனை வரம்பு G=6..12; கட்டாய உள் எல்லை வடிகட்டப்படவில்லை.
CREATE SCHEMA stage42_legacy;

CREATE FUNCTION stage42_legacy.family(p_g integer,p_k integer,p_r integer)
RETURNS TABLE(family_rank bigint,parts integer[])
LANGUAGE sql IMMUTABLE AS $fn$
 WITH RECURSIVE walk(parts,rem,slots) AS (
   SELECT ARRAY[]::integer[],p_g,p_k
   WHERE p_g BETWEEN 6 AND 12 AND p_k BETWEEN 6 AND p_g
     AND (p_r IS NULL OR p_r BETWEEN 0 AND p_g)
   UNION ALL
   SELECT w.parts || v.x,w.rem-v.x,w.slots-1
   FROM walk w
   CROSS JOIN LATERAL generate_series(
     CASE WHEN w.slots=1 THEN w.rem ELSE 1 END,
     w.rem-w.slots+1) AS v(x)
   WHERE w.slots>0
 )
 SELECT row_number() OVER (ORDER BY w.parts),w.parts
 FROM walk w WHERE w.slots=0 AND w.rem=0
 ORDER BY w.parts
$fn$;

CREATE FUNCTION stage42_legacy.partition_at(
 p_g integer,p_k integer,p_r integer,p_rank numeric
) RETURNS integer[]
LANGUAGE sql IMMUTABLE AS $fn$
 SELECT f.parts FROM stage42_legacy.family(p_g,p_k,p_r) f
 WHERE f.family_rank=p_rank
$fn$;

-- உண்மைத் தேர்வில் பழைய குடும்ப அளவையே பயன்படுத்துகிறது.
-- சோதனை வரம்புக்கு வெளியே NULL; உற்பத்தி வரம்பைப் பற்றிய கூற்று அல்ல.
CREATE FUNCTION stage42_legacy.select_partition(
 p_calculation_day numeric,
 p_sauce pastafari_sql_tamil.sauce_result,
 p_year pastafari_sql_tamil.year_rec
) RETURNS TABLE(chosen_k integer,family_size bigint,chosen_rank numeric,parts integer[])
LANGUAGE plpgsql STABLE STRICT AS $fn$
DECLARE
 g_numeric numeric;
 g integer;
 gate_at_day numeric;
 r integer;
BEGIN
 IF (p_year).year_number IS NULL OR
    (p_year).open_gate_index IS NULL OR (p_year).close_gate_index IS NULL OR
    (p_year).open_gate_day IS NULL OR (p_year).close_gate_day IS NULL OR
    (p_year).year_number<>trunc((p_year).year_number) OR
    (p_year).open_gate_index<>trunc((p_year).open_gate_index) OR
    (p_year).close_gate_index<>trunc((p_year).close_gate_index) OR
    (p_year).open_gate_day<>trunc((p_year).open_gate_day) OR
    (p_year).close_gate_day<>trunc((p_year).close_gate_day) OR
    (p_year).close_gate_day<=(p_year).open_gate_day OR
    p_calculation_day<>trunc(p_calculation_day) THEN
   RETURN;
 END IF;
 g_numeric := (p_year).close_gate_index-(p_year).open_gate_index;
 IF g_numeric NOT BETWEEN 6 AND 12 OR g_numeric<>trunc(g_numeric) THEN RETURN; END IF;
 g := g_numeric::integer;
 chosen_k := pastafari_sql_tamil.choose_cutlet_count(p_sauce,p_year);
 IF chosen_k IS NULL OR chosen_k NOT BETWEEN 6 AND g THEN RETURN; END IF;
 gate_at_day := pastafari_sql_tamil.exact_gate_index(p_calculation_day);
 IF gate_at_day>(p_year).open_gate_index AND gate_at_day<(p_year).close_gate_index THEN
   r := (gate_at_day-(p_year).open_gate_index)::integer;
 END IF;
 SELECT count(*) INTO family_size FROM stage42_legacy.family(g,chosen_k,r);
 chosen_rank := pastafari_sql_tamil.choose_rank(
   pastafari_sql_tamil.ask_bowl(p_sauce,2,21),family_size::numeric);
 parts := stage42_legacy.partition_at(g,chosen_k,r,chosen_rank);
 IF parts IS NULL THEN RETURN; END IF;
 RETURN NEXT;
END;
$fn$;
