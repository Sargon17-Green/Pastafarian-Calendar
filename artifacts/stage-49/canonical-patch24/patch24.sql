-- கட்டம் 49. நாள் வாரியான பழைய தேர்வை முதலில் வைத்துக்கொள்கிறோம்.
-- சரியான தோற்ற வரிசை மட்டுமின்றி முழுத் தரவரிசையும் பொருந்த வேண்டும்.
CREATE SCHEMA stage49_patch;

CREATE FUNCTION stage49_patch.ways(lengths integer[])
RETURNS numeric LANGUAGE plpgsql IMMUTABLE STRICT AS $fn$
DECLARE
 k integer := cardinality(lengths);
 limit_t integer := 0;
 h integer;
 counts numeric[];
 coefficient numeric;
 running numeric;
BEGIN
 IF k NOT BETWEEN 1 AND 47 OR array_ndims(lengths)<>1 OR array_lower(lengths,1)<>1
 THEN RETURN NULL; END IF;
 FOR j IN 1..k LOOP
   IF lengths[j] IS NULL OR lengths[j] NOT BETWEEN 2 AND 123 THEN RETURN NULL; END IF;
   limit_t := limit_t+lengths[j]-1;
 END LOOP;
 IF limit_t+k>5778 THEN RETURN NULL; END IF;

 -- F_k(t)=1. ஒவ்வொரு மாதத்திற்கும் பின்னோக்கி
 -- F_(a-1)(t) = Σ_{x=0..t} F_a(x+h-1) C(x+h-2,h-2).
 -- h≥2 என்பதால் x இல் எழுதும்போது வாசிக்க வேண்டிய பழைய இடங்கள்
 -- அனைத்தும் x க்கு வலப்புறத்தில் உள்ளன. ஒரே வரிசை போதும்.
 counts := array_fill(1::numeric,ARRAY[limit_t+1],ARRAY[0]);
 FOR a IN REVERSE k..1 LOOP
   h := lengths[a];
   limit_t := limit_t-h+1;
   running := 0;
   coefficient := 1;
   FOR x IN 0..limit_t LOOP
     IF x>0 THEN coefficient := div(coefficient*(x+h-2),x); END IF;
     running := running+counts[x+h-1]*coefficient;
     counts[x] := running;
   END LOOP;
 END LOOP;
 RETURN counts[0];
END;
$fn$;

CREATE FUNCTION stage49_patch.weave(
 lengths integer[],s pastafari_sql_tamil.answer_stream
) RETURNS TABLE(ghost integer[],cnt numeric,q numeric,patched integer[],reused boolean)
LANGUAGE plpgsql IMMUTABLE STRICT AS $fn$
DECLARE
 target_word integer[];
BEGIN
 ghost := stage48_legacy.legacychooseeachdayseparately(lengths,s);
 IF ghost IS NULL THEN RETURN; END IF;
 cnt := stage49_patch.ways(lengths);
 IF cnt IS NULL OR cnt<1 THEN RETURN; END IF;
 q := pastafari_sql_tamil.choose_rank(s,cnt);
 IF q IS NULL OR q<>trunc(q) OR q NOT BETWEEN 1 AND cnt THEN RETURN; END IF;
 target_word := pastafari_sql_tamil.month_weaving_ranked(
   lengths,NULL::pastafari_sql_tamil.answer_stream,q);
 IF target_word IS NULL THEN RETURN; END IF;
 reused := ghost=target_word;
 patched := CASE WHEN reused THEN ghost ELSE target_word END;
 RETURN NEXT;
END;
$fn$;
