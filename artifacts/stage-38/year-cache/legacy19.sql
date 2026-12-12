-- கட்டம் 38. ஆண்டெண்ணை மட்டுமே விசையாகக் கொண்ட பழைய நினைவகத்தின்
-- தனித்த புனரமைப்பு. வரைபடம் அழைப்பவரிடமே உள்ளது.
CREATE SCHEMA stage38_legacy;

CREATE FUNCTION stage38_legacy.put_entry(
 entries jsonb,y pastafari_sql_tamil.year_rec,c numeric,payload jsonb
) RETURNS jsonb LANGUAGE plpgsql IMMUTABLE STRICT AS $fn$
DECLARE
 v numeric;
BEGIN
 IF jsonb_typeof(entries)<>'object' OR payload='null'::jsonb THEN RETURN NULL; END IF;
 FOREACH v IN ARRAY ARRAY[(y).year_number,(y).open_gate_index,(y).close_gate_index,
                           (y).open_gate_day,(y).close_gate_day,c] LOOP
   IF v IS NULL OR v IN ('NaN'::numeric,'Infinity'::numeric,'-Infinity'::numeric)
      OR v<>trunc(v) THEN RETURN NULL; END IF;
 END LOOP;
 IF (y).open_gate_index>=(y).close_gate_index OR (y).open_gate_day>=(y).close_gate_day
 THEN RETURN NULL; END IF;

 RETURN entries || jsonb_build_object(trim_scale((y).year_number)::text,
   jsonb_build_object('calculationDayFingerprint',c,
                      'openGate',(y).open_gate_day,
                      'closeGate',(y).close_gate_day,
                      'value',payload));
END;
$fn$;

CREATE FUNCTION stage38_legacy.get_entry(
 entries jsonb,y pastafari_sql_tamil.year_rec,c numeric
) RETURNS jsonb LANGUAGE plpgsql IMMUTABLE STRICT AS $fn$
DECLARE
 entry jsonb;
 field_name text;
 v numeric;
BEGIN
 IF jsonb_typeof(entries)<>'object' OR (y).year_number IS NULL
    OR (y).year_number IN ('NaN'::numeric,'Infinity'::numeric,'-Infinity'::numeric)
    OR (y).year_number<>trunc((y).year_number) THEN RETURN NULL; END IF;
 entry := entries->(trim_scale((y).year_number)::text);
 IF jsonb_typeof(entry) IS DISTINCT FROM 'object'
    OR entry->'value' IS NULL OR entry->'value'='null'::jsonb THEN RETURN NULL; END IF;

 -- சேமித்த பதிவின் வடிவத்தை மட்டுமே சரிபார்க்கிறோம். வேண்டுகோளின்
 -- கணக்கீட்டு நாளோ வாயில்களோ சேமித்த மதிப்புகளுடன் ஒப்பிடப்படுவதில்லை.
 FOREACH field_name IN ARRAY ARRAY['calculationDayFingerprint','openGate','closeGate'] LOOP
   IF jsonb_typeof(entry->field_name) IS DISTINCT FROM 'number' THEN RETURN NULL; END IF;
   v := (entry->>field_name)::numeric;
   IF v<>trunc(v) THEN RETURN NULL; END IF;
 END LOOP;
 IF (entry->>'openGate')::numeric>=(entry->>'closeGate')::numeric THEN RETURN NULL; END IF;
 RETURN entry->'value';
END;
$fn$;
