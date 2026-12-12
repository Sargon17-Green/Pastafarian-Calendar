-- கட்டம் 51. மாதத்தின் இடங்கள் அடுத்தடுத்து இருக்க வேண்டியதில்லை.
-- பழைய ஊகம் வரலாற்றுத் தணிக்கைக்கு மட்டுமே. இலக்கு உட்பட்ட
-- முன்னொட்டில் அந்த மாதம் வந்த ஒவ்வொரு இடமும் ஒரு நாளைக் குறிக்கும்.
CREATE SCHEMA stage51_patch;
CREATE FUNCTION stage51_patch.resolve_day(first_day numeric,target numeric,word integer[])
RETURNS TABLE(guess numeric,patched integer)
LANGUAGE plpgsql IMMUTABLE STRICT AS $fn$
DECLARE
 p integer;
BEGIN
 IF first_day IN ('NaN','Infinity','-Infinity') OR target IN ('NaN','Infinity','-Infinity')
    OR first_day<>trunc(first_day) OR target<>trunc(target)
    OR array_ndims(word) IS DISTINCT FROM 1 OR array_lower(word,1)<>1
    OR cardinality(word) NOT BETWEEN 1 AND 5778
    OR EXISTS(SELECT FROM unnest(word) AS x(m) WHERE m IS NULL OR m NOT BETWEEN 1 AND 47)
    OR target<first_day OR target>=first_day+cardinality(word)
 THEN RETURN; END IF;
 guess := stage50_legacy.oldcontiguousmonthdayguess(first_day,target);
 p := (target-first_day+1)::integer;
 patched := cardinality(array_positions(word[1:p],word[p]));
 RETURN NEXT;
END;
$fn$;
