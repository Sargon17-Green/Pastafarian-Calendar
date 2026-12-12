-- கட்டம் 43. தனிமைப்படுத்திய திருத்தம் 21. சோதனை வரம்பு G=6..12.
-- பழைய புனரமைப்பு உள் வாயில் r-ஐக் கணக்கிட்டும் அதைத் தவிர்க்கும்
-- பகிர்வுகளையும் எண்ணியது. இதனால் அளவும் தேர்ந்த தரவரிசையும் மாறலாம்.
-- G-1 இடங்களில் K-1 பிரிப்பான்களைத் தேர்ந்தெடுக்கிறோம். உள் வாயில்
-- கட்டாயமெனில் அந்த இடத்தை ஒதுக்கிய பின் C(G-2,K-2) தேர்வுகள் உள்ளன.
CREATE SCHEMA stage43_patch;

CREATE FUNCTION stage43_patch.partition_at(g integer,k integer,r integer,q numeric)
RETURNS TABLE(family_size numeric,parts integer[])
LANGUAGE plpgsql IMMUTABLE AS $fn$
DECLARE
 pending boolean;
 locked_slots integer;
 sites integer;
 picks integer;
 needed integer;
 previous_cut integer := 0;
 wanted numeric := q;
 block_size numeric;
BEGIN
 IF g IS NULL OR g NOT BETWEEN 6 AND 12 OR k IS NULL OR k NOT BETWEEN 6 AND g
    OR (r IS NOT NULL AND r NOT BETWEEN 0 AND g)
    OR q IS NULL OR q<1 OR q<>trunc(q) THEN RETURN; END IF;

 pending := r IS NOT NULL AND r>0 AND r<g;
 locked_slots := CASE WHEN pending THEN 1 ELSE 0 END;
 family_size := div(factorial(g-1-locked_slots),
                    factorial(k-1-locked_slots)*factorial(g-k));
 IF wanted>family_size THEN RETURN; END IF;

 -- ஒரே முன்னொட்டில் அடுத்த பிரிப்பான் சிறியதாக இருந்தால் அடுத்த துண்டும்
 -- சிறியது. எனவே இவ்வரிசை பழைய அகரவரிசையில் r உள்ளவற்றை மட்டும்
 -- வைத்த வரிசைக்குச் சமம். குடும்பத்தை உருவாக்காமல் தொகுதிகளைத் தாண்டலாம்.
 parts := ARRAY[]::integer[];
 needed := k-1;
 FOR pos IN 1..(g-1) LOOP
   EXIT WHEN needed=0;
   -- pos-ஐ ஏற்றால் மீதமுள்ள இடங்களில் r-ஐ இன்னும் ஒதுக்க வேண்டுமா?
   locked_slots := CASE WHEN pending AND pos<r THEN 1 ELSE 0 END;
   sites := g-1-pos-locked_slots;
   picks := needed-1-locked_slots;
   IF picks<0 OR picks>sites THEN
     block_size := 0;
   ELSE
     block_size := div(factorial(sites),factorial(picks)*factorial(sites-picks));
   END IF;
   IF wanted>block_size THEN
     IF pending AND pos=r THEN RETURN; END IF;
     wanted := wanted-block_size;
   ELSE
     parts := array_append(parts,pos-previous_cut);
     previous_cut := pos;
     needed := needed-1;
     IF pending AND pos=r THEN pending := false; END IF;
   END IF;
 END LOOP;
 IF needed<>0 OR pending OR wanted<>1 THEN RETURN; END IF;
 parts := array_append(parts,g-previous_cut);
 RETURN NEXT;
END;
$fn$;

CREATE FUNCTION stage43_patch.select_partition(
 p_day numeric,
 p_sauce pastafari_sql_tamil.sauce_result,
 p_year pastafari_sql_tamil.year_rec
) RETURNS TABLE(chosen_k integer,family_size numeric,chosen_rank numeric,parts integer[])
LANGUAGE plpgsql STABLE STRICT AS $fn$
DECLARE
 v numeric;
 g integer;
 gate_at_day numeric;
 r integer;
 locked_slots integer := 0;
 checked_size numeric;
BEGIN
 FOREACH v IN ARRAY ARRAY[p_day,(p_year).year_number,(p_year).open_gate_index,
                           (p_year).close_gate_index,(p_year).open_gate_day,
                           (p_year).close_gate_day] LOOP
   IF v IS NULL OR v IN ('NaN'::numeric,'Infinity'::numeric,'-Infinity'::numeric)
      OR v<>trunc(v) THEN RETURN; END IF;
 END LOOP;
 v := (p_year).close_gate_index-(p_year).open_gate_index;
 IF v NOT BETWEEN 6 AND 12 OR (p_year).close_gate_day<=(p_year).open_gate_day
    THEN RETURN; END IF;
 g := v::integer;
 chosen_k := pastafari_sql_tamil.choose_cutlet_count(p_sauce,p_year);
 IF chosen_k IS NULL OR chosen_k NOT BETWEEN 6 AND g THEN RETURN; END IF;

 gate_at_day := pastafari_sql_tamil.exact_gate_index(p_day);
 IF gate_at_day>(p_year).open_gate_index AND gate_at_day<(p_year).close_gate_index THEN
   r := (gate_at_day-(p_year).open_gate_index)::integer;
   locked_slots := 1;
 END IF;
 -- அதே சாறு, அதே கிண்ணம், அதே முத்திரை. வடிகட்டிய குடும்ப அளவின்
 -- அடிப்படையிலேயே தரவரிசையை மீண்டும் தேர்ந்தெடுக்க வேண்டும்.
 family_size := div(factorial(g-1-locked_slots),
                    factorial(chosen_k-1-locked_slots)*factorial(g-chosen_k));
 chosen_rank := pastafari_sql_tamil.choose_rank(
   pastafari_sql_tamil.ask_bowl(p_sauce,2,21),family_size);
 SELECT a.family_size,a.parts INTO checked_size,parts
 FROM stage43_patch.partition_at(g,chosen_k,r,chosen_rank) AS a;
 IF NOT FOUND OR checked_size IS DISTINCT FROM family_size THEN RETURN; END IF;
 RETURN NEXT;
END;
$fn$;
