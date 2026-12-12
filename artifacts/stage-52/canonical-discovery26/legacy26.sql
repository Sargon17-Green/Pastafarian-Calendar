-- கட்டம் 52. இரு முனைகளையும் சேர்த்த பழைய ஆண்டு தேடலின் புனரமைப்பு.
CREATE SCHEMA stage52_legacy;

CREATE FUNCTION stage52_legacy.find_year(
 first_year numeric,gates numeric[],anchor numeric,t numeric
) RETURNS numeric LANGUAGE plpgsql IMMUTABLE STRICT AS $fn$
DECLARE
 years_count integer := cardinality(gates)-1;
 idx integer;
 v numeric;
BEGIN
 IF years_count NOT BETWEEN 1 AND 256 OR array_ndims(gates)<>1
    OR array_lower(gates,1)<>1 THEN RETURN NULL; END IF;
 FOREACH v IN ARRAY ARRAY[first_year,anchor,t] || gates LOOP
   IF v IS NULL OR v IN ('NaN'::numeric,'Infinity'::numeric,'-Infinity'::numeric)
      OR v<>trunc(v) THEN RETURN NULL; END IF;
 END LOOP;
 FOR j IN 1..years_count LOOP
   IF gates[j+1]-gates[j] NOT BETWEEN 252 AND 5778 THEN RETURN NULL; END IF;
 END LOOP;
 IF anchor-first_year NOT BETWEEN 0 AND years_count-1
    OR t<gates[1] OR t>gates[years_count+1] THEN RETURN NULL; END IF;

 -- திறப்புக்குச் சமமான நாளில் பின்னோக்கி நகராமல் தற்போதைய ஆண்டையே
 -- தருகிறோம். இதனால் பகிரப்பட்ட வாயிலின் முடிவு தொடக்க ஆண்டைச் சாரும்.
 idx := 1+(anchor-first_year)::integer;
 FOR step_no IN 1..years_count LOOP
   IF t>gates[idx+1] THEN
     idx := idx+1;
   ELSIF t<gates[idx] THEN
     idx := idx-1;
   ELSE
     RETURN first_year+(idx-1);
   END IF;
 END LOOP;
 RETURN NULL;
END;
$fn$;
