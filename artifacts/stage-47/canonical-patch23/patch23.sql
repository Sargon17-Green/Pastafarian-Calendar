-- கட்டம் 47. பழைய முழுப் பட்டியல் சிறிய குடும்பங்களுக்கான ஒப்பீட்டுச்
-- சான்றாகத் தனியே உள்ளது. அதன் அளவும் ஒன்றிலிருந்து தொடங்கும் இடங்களும்
-- மாறாதபடி இங்கு எண்ணிக்கைகளையும் கேட்ட உறுப்பையும் மட்டும் உருவாக்குகிறோம்.
CREATE SCHEMA stage47_patch;

CREATE FUNCTION stage47_patch.counts_dp(d integer,k integer)
RETURNS numeric[] LANGUAGE plpgsql IMMUTABLE STRICT AS $fn$
DECLARE
 u integer;
 width integer;
 counts numeric[];
 base integer;
 running numeric;
BEGIN
 IF d NOT BETWEEN 252 AND 5778 OR k NOT BETWEEN 3 AND 47 THEN RETURN NULL; END IF;
 IF d<4*k OR d>123*k THEN RETURN NULL; END IF;
 -- மாத நீளம் 4+x அல்லது 123-x. இரண்டிலும் x=0..119.
 u := least(d-4*k,123*k-d);
 width := u+1;
 counts := array_fill(0::numeric,ARRAY[(k+1)*width],ARRAY[0]);
 counts[0] := 1;
 -- i இலக்கங்களின் கூட்டுத்தொகை t ஆகும் வழிகள் முந்தைய வரிசையில்
 -- t-119 முதல் t வரையிலான எண்ணிக்கைகளின் கூட்டுத்தொகை.
 FOR i IN 1..k LOOP
   base := (i-1)*width;
   running := 0;
   FOR t IN 0..least(u,119*i) LOOP
     running := running+counts[base+t];
     IF t>=120 THEN running := running-counts[base+t-120]; END IF;
     counts[base+width+t] := running;
   END LOOP;
 END LOOP;
 RETURN counts;
END;
$fn$;

CREATE FUNCTION stage47_patch.virtuallegacylist(d integer,k integer)
RETURNS numeric LANGUAGE plpgsql IMMUTABLE STRICT AS $fn$
DECLARE
 counts numeric[];
BEGIN
 counts := stage47_patch.counts_dp(d,k);
 IF counts IS NULL THEN RETURN NULL; END IF;
 RETURN counts[array_upper(counts,1)];
END;
$fn$;

CREATE FUNCTION stage47_patch.itemat1(d integer,k integer,q numeric)
RETURNS integer[] LANGUAGE plpgsql IMMUTABLE STRICT AS $fn$
DECLARE
 counts numeric[];
 width integer;
 remaining integer;
 slots integer := k;
 descending boolean;
 low_digit integer;
 high_digit integer;
 digit integer;
 ways numeric;
 wanted numeric := q;
 found_digit boolean;
 lengths integer[] := ARRAY[]::integer[];
BEGIN
 IF q IN ('NaN'::numeric,'Infinity'::numeric,'-Infinity'::numeric)
    OR q<1 OR q<>trunc(q) THEN RETURN NULL; END IF;
 counts := stage47_patch.counts_dp(d,k);
 IF counts IS NULL OR q>counts[array_upper(counts,1)] THEN RETURN NULL; END IF;
 descending := 123*k-d<d-4*k;
 remaining := least(d-4*k,123*k-d);
 width := remaining+1;
 -- ஒரே முன்னொட்டின் அனைத்து நிறைவுகளும் பழைய அகரவரிசையில் தொடர்ச்சியாக
 -- அமையும். குறைவைக் கணக்கிடும்போது பெரிய இலக்கமே சிறிய மாத நீளம்.
 -- எனவே இரு திசைகளிலும் மாத நீளம் ஏறுவரிசையில் வரும்.
 WHILE slots>0 LOOP
   slots := slots-1;
   low_digit := greatest(0,remaining-119*slots);
   high_digit := least(119,remaining);
   found_digit := false;
   FOR offset_no IN 0..(high_digit-low_digit) LOOP
     digit := CASE WHEN descending THEN high_digit-offset_no ELSE low_digit+offset_no END;
     ways := counts[slots*width+remaining-digit];
     IF wanted>ways THEN
       wanted := wanted-ways;
     ELSE
       lengths := array_append(lengths,CASE WHEN descending THEN 123-digit ELSE 4+digit END);
       remaining := remaining-digit;
       found_digit := true;
       EXIT;
     END IF;
   END LOOP;
   IF NOT found_digit THEN RETURN NULL; END IF;
 END LOOP;
 IF remaining<>0 OR wanted<>1 THEN RETURN NULL; END IF;
 RETURN lengths;
END;
$fn$;
