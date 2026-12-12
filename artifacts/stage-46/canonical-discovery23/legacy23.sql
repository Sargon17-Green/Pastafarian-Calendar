-- கட்டம் 46. முழுப் பட்டியலையும் உண்மையில் உருவாக்கும் பழைய அணுகுமுறை.
CREATE SCHEMA stage46_legacy;

CREATE FUNCTION stage46_legacy.size_of(d integer,k integer)
RETURNS numeric LANGUAGE plpgsql IMMUTABLE STRICT AS $fn$
DECLARE
 u integer;
 rest integer;
 weight numeric := 1;
 ways numeric;
 total numeric := 0;
BEGIN
 IF d NOT BETWEEN 252 AND 5778 OR k NOT BETWEEN 3 AND 47 THEN RETURN NULL; END IF;
 IF d<4*k OR d>123*k THEN RETURN NULL; END IF;

 -- ஒவ்வொரு மாதத்திற்கும் 4 இலிருந்து மிகுதி அல்லது 123 இலிருந்து குறைவு.
 -- இரண்டிலும் மதிப்புகள் 0..119. சிறிய மொத்தத்தைப் பயன்படுத்தலாம்.
 -- 120 அல்லது அதிகமான j இடங்களைத் தேர்ந்து அவற்றில் 120 கழிக்கிறோம்.
 -- சேர்த்தல்–விலக்கல் உறுப்பு (-1)^j C(k,j) C(u-120j+k-1,k-1).
 u := least(d-4*k,123*k-d);
 FOR j IN 0..(u/120) LOOP
   rest := u-120*j;
   ways := 1;
   FOR t IN 1..(k-1) LOOP
     ways := div(ways*(rest+t),t);
   END LOOP;
   total := total+weight*ways;
   weight := -div(weight*(k-j),j+1);
 END LOOP;
 RETURN total;
END;
$fn$;

CREATE FUNCTION stage46_legacy.materialize(d integer,k integer)
RETURNS integer[][] LANGUAGE plpgsql IMMUTABLE STRICT AS $fn$
DECLARE
 n numeric;
 items integer[][];
BEGIN
 -- பட்டியலை உருவாக்கத் தொடங்குவதற்கு முன்பே அளவைச் சரிபார்க்கிறோம்.
 n := stage46_legacy.size_of(d,k);
 IF n IS NULL OR n<1 OR n>20000 THEN RETURN NULL; END IF;

 -- மீதமுள்ள மாதங்களை 4..123 வரம்பில் நிரப்ப இயலும் முன்னொட்டுகள் மட்டும்.
 WITH RECURSIVE walk(parts,days_left,slots) AS (
   SELECT ARRAY[]::integer[],d,k
   UNION ALL
   SELECT array_append(w.parts,v.x),w.days_left-v.x,w.slots-1
   FROM walk AS w
   CROSS JOIN LATERAL generate_series(
     greatest(4,w.days_left-123*(w.slots-1)),
     least(123,w.days_left-4*(w.slots-1))
   ) AS v(x)
   WHERE w.slots>0
 )
 SELECT array_agg(w.parts ORDER BY w.parts) INTO items
 FROM walk AS w WHERE w.slots=0 AND w.days_left=0;

 IF array_length(items,1) IS DISTINCT FROM n::integer OR
    array_length(items,2) IS DISTINCT FROM k THEN
   RAISE EXCEPTION 'பட்டியல் அளவு பொருந்தவில்லை (%, %, %)',d,k,n;
 END IF;
 RETURN items;
END;
$fn$;
