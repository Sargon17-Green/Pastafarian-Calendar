-- கட்டம் 48. நாள்தோறும் தனியே மாதத்தைத் தேர்ந்தெடுத்த பழைய வழியின்
-- புனரமைப்பு. முதல் மற்றும் இறுதித் தோற்ற வரிசைகளை இங்கு திருத்துவதில்லை.
CREATE SCHEMA stage48_legacy;

CREATE FUNCTION stage48_legacy.legacychooseeachdayseparately(
 lengths integer[],s pastafari_sql_tamil.answer_stream
) RETURNS integer[] LANGUAGE plpgsql IMMUTABLE STRICT AS $fn$
DECLARE
 m integer := cardinality(lengths);
 days integer := 0;
 left_days integer[];
 shadow integer[];
 ticket numeric;
 idx integer;
BEGIN
 IF m NOT BETWEEN 1 AND 47 OR array_ndims(lengths)<>1 OR array_lower(lengths,1)<>1
    OR (s).first_value IS NULL OR (s).first_value<>trunc((s).first_value)
    OR (s).first_value NOT BETWEEN 1 AND pastafari_sql_tamil.save_modulus()
    OR (s).direction_step IS NULL OR (s).direction_step NOT IN (-1,1)
 THEN RETURN NULL; END IF;

 -- 2,3 என்பவை சிறு வழிமுறைச் சோதனைக்கு மட்டும்.
 FOR j IN 1..m LOOP
   IF lengths[j] IS NULL OR lengths[j] NOT BETWEEN 2 AND 123 THEN RETURN NULL; END IF;
   days := days+lengths[j];
 END LOOP;
 IF days>5778 THEN RETURN NULL; END IF;
 left_days := lengths;
 shadow := array_fill(0,ARRAY[days]);
 FOR p IN 1..days LOOP
   ticket := pastafari_sql_tamil.answer_at(s,p-1);
   IF ticket IS NULL THEN RETURN NULL; END IF;
   idx := 1+pastafari_sql_tamil.regular_mod(ticket-1,m)::integer;
   -- பதிலின் திசை எதுவானாலும் காலியான மாதங்களை வலப்புறமாக மட்டுமே
   -- கடக்கிறோம். ஒரு நாளுக்கு அதிகபட்சம் ஒரு சுற்று.
   FOR step_no IN 1..m LOOP
     EXIT WHEN left_days[idx]>0;
     idx := 1+mod(idx,m);
   END LOOP;
   IF left_days[idx]<=0 THEN RETURN NULL; END IF;
   shadow[p] := idx;
   left_days[idx] := left_days[idx]-1;
 END LOOP;
 RETURN shadow;
END;
$fn$;

CREATE FUNCTION stage48_legacy.from_sauce(
 lengths integer[],s pastafari_sql_tamil.sauce_result
) RETURNS integer[] LANGUAGE sql IMMUTABLE STRICT AS $fn$
 SELECT stage48_legacy.legacychooseeachdayseparately(
   lengths,pastafari_sql_tamil.ask_bowl(s,4,32))
$fn$;
