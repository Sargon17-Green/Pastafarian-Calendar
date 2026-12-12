-- தணிக்கை முறை. அதே தேர்வின் திரும்பும் இடத்தில் மட்டும் எண்ணிகளையும் சேர்.
DO $test$
DECLARE
 body text;
BEGIN
 SELECT prosrc INTO STRICT body FROM pg_proc WHERE oid=
   'stage54.pick(pastafari_sql_tamil.sauce_result,integer,integer,numeric)'::regprocedure;
 IF regexp_count(body,'RETURN trunc\(selected\);')<>1 THEN RAISE EXCEPTION 'தேர்வு மூலம்'; END IF;
 body := replace(body,'RETURN trunc(selected);','RETURN ARRAY[trunc(selected),advances,step,ticket,space];');
 EXECUTE 'CREATE FUNCTION stage54.probe(s pastafari_sql_tamil.sauce_result,b integer,seal integer,n numeric)
           RETURNS numeric[] LANGUAGE plpgsql VOLATILE STRICT AS '||quote_literal(body);
END
$test$;
-- ஒவ்வொரு நிராகரிப்பு வளையத்திலும் இரண்டு திசைகள்.
CREATE UNLOGGED TABLE stage54.jump_trace(v integer,n numeric,sample numeric[]);
DO $guard$
DECLARE
 m constant numeric := pastafari_sql_tamil.save_modulus();
 s pastafari_sql_tamil.sauce_result;
 n numeric;
 expected numeric;
 sample numeric[];
BEGIN
 FOR j IN 1..2 LOOP
   s := ROW(ARRAY[m-183,m-1,1,1,1,j]::numeric[],ARRAY[1,2,3,4,5,6])::pastafari_sql_tamil.sauce_result;
   FOREACH n IN ARRAY ARRAY[div(m+1,2),div(m*m+1,2)] LOOP
     expected := CASE WHEN j=1 THEN 1 ELSE n END;
     sample := stage54.probe(s,1,1,n);
     IF sample[1] IS DISTINCT FROM expected OR sample[2]<=0 THEN RAISE EXCEPTION 'தாவல் சோதனை'; END IF;
     INSERT INTO stage54.jump_trace VALUES(j,n,sample);
     IF stage54.pick(s,1,1,n) IS DISTINCT FROM expected THEN
       RAISE EXCEPTION 'நிராகரிப்பு வளையம் வேறுபட்டது %, %',j,n;
     END IF;
   END LOOP;
 END LOOP;
 IF stage54.scarSave(0)<>m OR stage54.scarSave(-1)<>m-1
    OR stage54.scarSave(m)<>m OR stage54.scarSave(2*m)<>m
    OR stage54.scarSave(1)<>1 OR stage54.scarSave(m+1)<>1
 THEN RAISE EXCEPTION 'சேமிப்பு எல்லை'; END IF;
END
$guard$;

-- முன் உறுதியான நிலையுடன் மூன்று தோல்விகள். பகுதி விடை ஏற்கப்படாது.
DO $guard$
DECLARE
 f constant numeric := pastafari_sql_tamil.foundation_day();
 a stage54.outcome;
 b stage54.outcome;
 again stage54.outcome;
 saved jsonb;
BEGIN
 a := stage54.dispatch(f-1,f-1,0,false);
 SELECT entries INTO STRICT saved FROM pg_temp.sql_tamil_stage54_years;
 BEGIN
   PERFORM stage54.dispatch(f-1,f-1,3,true);
   RAISE EXCEPTION 'மூன்று தோல்விகளுக்குப் பிறகும் விடை வந்தது';
 EXCEPTION WHEN SQLSTATE 'P5401' THEN NULL;
 END;
 IF (SELECT entries FROM pg_temp.sql_tamil_stage54_years) IS DISTINCT FROM saved
 THEN RAISE EXCEPTION 'தோல்விக்குப் பின் நினைவகம் மாறியது'; END IF;
 b := stage54.dispatch(f+3,f+3,0,true);
 again := stage54.dispatch(f-1,f-1,0,true);
 IF a.reused OR b.reused OR again.reused OR a.answer IS DISTINCT FROM again.answer
    OR (a.answer).year_number<>5000 OR (b.answer).year_number<>5000
    OR (SELECT entries FROM pg_temp.sql_tamil_stage54_years) IS DISTINCT FROM saved
 THEN RAISE EXCEPTION 'மாறிய கணக்கு நாளின் தனிமை'; END IF;
END
$guard$;
SELECT '4|6|P5401|5000|5000|5000';
