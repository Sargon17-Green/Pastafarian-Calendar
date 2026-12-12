-- கட்டம் 44. நியமன ஆவணத்தின் 4311–4334 வரிகளிலுள்ள பழைய நடத்தையின்
-- தனித்த புனரமைப்பு. இது வரலாற்று மூலமும் அல்ல, உற்பத்தித் திருத்தமும் அல்ல.
CREATE SCHEMA stage44_legacy;

CREATE FUNCTION stage44_legacy.names_at(n integer,k integer,q numeric)
RETURNS integer[] LANGUAGE plpgsql IMMUTABLE STRICT AS $fn$
DECLARE
 q0 numeric;
 ids integer[] := ARRAY[]::integer[];
BEGIN
 IF n NOT BETWEEN 1 AND 17 OR k NOT BETWEEN 1 AND n THEN RETURN NULL; END IF;
 IF q IN ('NaN'::numeric,'Infinity'::numeric,'-Infinity'::numeric)
    OR q<>trunc(q) OR q<1 OR q>div(factorial(n),factorial(n-k))
 THEN RETURN NULL; END IF;

 -- தரவரிசை வரம்பு P(n,k). ஆனால் ஒவ்வொரு இடத்திலும் அதே n பெயர்களும்
 -- மீண்டும் கிடைக்கின்றன. குறைந்த இடமதிப்புள்ள இலக்கத்திலிருந்து தொடங்கி,
 -- ஈவு பூஜ்யமான பின்னரும் சரியாக k அடையாளங்களைத் தர வேண்டும்.
 q0 := q-1;
 FOR i IN 1..k LOOP
   ids := array_append(ids,mod(q0,n)::integer+1);
   q0 := div(q0,n);
 END LOOP;
 RETURN ids;
END;
$fn$;

CREATE FUNCTION stage44_legacy.select_names(s pastafari_sql_tamil.sauce_result,k integer)
RETURNS TABLE(total_count numeric,chosen_rank numeric,parts integer[])
LANGUAGE plpgsql IMMUTABLE STRICT AS $fn$
BEGIN
 IF k NOT BETWEEN 6 AND 17 THEN RETURN; END IF;
 total_count := div(factorial(17),factorial(17-k));
 chosen_rank := pastafari_sql_tamil.choose_rank(
   pastafari_sql_tamil.ask_bowl(s,5,22),total_count);
 parts := stage44_legacy.names_at(17,k,chosen_rank);
 IF parts IS NULL THEN RETURN; END IF;
 RETURN NEXT;
END;
$fn$;
