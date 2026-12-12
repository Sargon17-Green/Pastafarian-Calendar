-- கட்டம் 40. ஆண்டுக்கான கலவையில் கேட்ட இலக்கு நாளையே பயன்படுத்திய
-- பழைய வழியின் தனித்த புனரமைப்பு. இலக்கு நாள் இங்கு மாற்றப்படுவதில்லை.
CREATE SCHEMA stage40_legacy;

CREATE FUNCTION stage40_legacy.oldstructuresauce(c numeric,t numeric)
RETURNS pastafari_sql_tamil.sauce_result
LANGUAGE plpgsql STABLE STRICT AS $fn$
BEGIN
 IF c IN ('NaN'::numeric,'Infinity'::numeric,'-Infinity'::numeric)
    OR t IN ('NaN'::numeric,'Infinity'::numeric,'-Infinity'::numeric)
    OR c<>trunc(c) OR t<>trunc(t) THEN RETURN NULL; END IF;
 IF abs(t-c)>60000 THEN RETURN NULL; END IF;
 RETURN pastafari_sql_tamil.sauce(c,t);
END;
$fn$;
