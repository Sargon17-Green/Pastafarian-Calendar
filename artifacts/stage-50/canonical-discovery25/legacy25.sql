-- நியமம் 25. தொடக்கத்திலிருந்து எல்லா நாட்களையும் எண்ணிய பழைய வழி.
-- மாத அடையாளம் மாறுவதைக் கவனிப்பதில்லை. தனித்த புனரமைப்பு.
CREATE SCHEMA stage50_legacy;
CREATE FUNCTION stage50_legacy.oldcontiguousmonthdayguess(first_day numeric,target numeric)
RETURNS numeric LANGUAGE sql IMMUTABLE STRICT AS $fn$
 SELECT target-first_day+1
$fn$;
