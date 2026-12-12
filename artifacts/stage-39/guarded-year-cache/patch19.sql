-- கட்டம் 39. ஆண்டெண் விசையும் பழைய சேமிப்பு வடிவமும் மாறவில்லை.
CREATE SCHEMA stage39_patch;

CREATE FUNCTION stage39_patch.get_entry(
 entries jsonb,y pastafari_sql_tamil.year_rec,c numeric
) RETURNS jsonb LANGUAGE plpgsql IMMUTABLE STRICT AS $fn$
DECLARE
 v numeric;
 old_value jsonb;
 entry jsonb;
BEGIN
 -- சேமிக்கத் தகுதியற்ற ஆண்டு அல்லது நாள் வாசிப்புக்கும் தகுதியற்றது.
 FOREACH v IN ARRAY ARRAY[(y).year_number,(y).open_gate_index,(y).close_gate_index,
                           (y).open_gate_day,(y).close_gate_day,c] LOOP
   IF v IS NULL OR v IN ('NaN'::numeric,'Infinity'::numeric,'-Infinity'::numeric)
      OR v<>trunc(v) THEN RETURN NULL; END IF;
 END LOOP;
 IF (y).open_gate_index>=(y).close_gate_index OR (y).open_gate_day>=(y).close_gate_day
 THEN RETURN NULL; END IF;

 -- மூல வாசிப்பே பதிவின் வடிவத்தைச் சரிபார்த்து மதிப்பைத் தருகிறது.
 old_value := stage38_legacy.get_entry(entries,y,c);
 IF old_value IS NULL THEN RETURN NULL; END IF;

 -- ஒரே ஆண்டெண்ணுக்கு வெவ்வேறு சூழல்கள் இருக்கலாம். மூன்று நாட்களும்
 -- எண் வகையிலும் மதிப்பிலும் பொருந்தினால் மட்டுமே மீள்பயன்பாடு.
 entry := entries->(trim_scale((y).year_number)::text);
 IF (entry->'calculationDayFingerprint') IS DISTINCT FROM to_jsonb(c)
    OR (entry->'openGate') IS DISTINCT FROM to_jsonb((y).open_gate_day)
    OR (entry->'closeGate') IS DISTINCT FROM to_jsonb((y).close_gate_day)
 THEN RETURN NULL; END IF;
 RETURN old_value;
END;
$fn$;
