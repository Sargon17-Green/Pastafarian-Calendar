-- கட்டம் 53. பகிரப்பட்ட வாயில் நாள் அதை மூடலாகக் கொண்ட ஆண்டுக்குரியது.
CREATE SCHEMA stage53_patch;

CREATE FUNCTION stage53_patch.find_year(
 first_year numeric,gates numeric[],anchor numeric,t numeric
) RETURNS TABLE(legacy numeric,patched numeric)
LANGUAGE plpgsql IMMUTABLE STRICT AS $fn$
DECLARE
 idx integer;
BEGIN
 -- மாறாத பழைய நடை உள்ளீட்டையும் சரிபார்க்கிறது. அதன் முடிவைத் தனியே வைக்கிறோம்.
 legacy := stage52_legacy.find_year(first_year,gates,anchor,t);
 IF legacy IS NULL THEN RETURN; END IF;

 idx := 1+(anchor-first_year)::integer;
 FOR step_no IN 1..(cardinality(gates)-1) LOOP
   IF t>gates[idx+1] THEN
     idx := idx+1;
   ELSIF t<=gates[idx] THEN
     IF idx=1 THEN
       -- முதல் திறப்பு நாளின் முந்தைய ஆண்டு கொடுக்கப்படவில்லை.
       patched := NULL;
       RETURN NEXT;
       RETURN;
     END IF;
     idx := idx-1;
   ELSE
     -- திறப்பு < இலக்கு ≤ மூடல்.
     patched := first_year+(idx-1);
     RETURN NEXT;
     RETURN;
   END IF;
 END LOOP;
END;
$fn$;
