-- கட்டம் 54. ஒவ்வொரு அழைப்பிற்கும் தனியான வாயில் நினைவகம்.
-- அடித்தளம் இரு திசைகளிலும் முதல் இடத்தில் உள்ளது. வாயில் i-ன் இடம் |i|+1.
CREATE FUNCTION stage54.locate(c numeric,t numeric)
RETURNS TABLE(yr pastafari_sql_tamil.year_rec,gates numeric[],steps integer,ignored numeric)
LANGUAGE plpgsql VOLATILE STRICT AS $fn$
DECLARE
 f numeric := pastafari_sql_tamil.foundation_day();
 pos_days numeric[] := ARRAY[f];
 neg_days numeric[] := ARRAY[f];
 direction integer := 0;
 prior_direction integer;
 pivot_idx integer := 0;
 pivot_day numeric := f;
 centre numeric := c;
 year_no numeric := 5000;
 lo integer;
 hi integer;
 idx integer;
 walk integer;
 at_day numeric;
 jump numeric;
 mix pastafari_sql_tamil.sauce_result;
 openings integer[];
 closings integer[];
 n integer;
 q numeric;
 oi integer;
 ci integer;
 delta numeric;
BEGIN
 IF c IN ('NaN'::numeric,'Infinity'::numeric,'-Infinity'::numeric)
    OR t IN ('NaN'::numeric,'Infinity'::numeric,'-Infinity'::numeric)
    OR c<>trunc(c) OR t<>trunc(t) THEN RETURN; END IF;
 steps := 0;
 LOOP
   -- ஆண்டு 5000க்கு இருபுறமும், அண்டை ஆண்டுக்கு உரிய ஒருபுறமும்.
   -- ஏற்கெனவே கடந்த வாயில்களை மீண்டும் கணக்கிடுவதில்லை.
   lo := pivot_idx;
   hi := pivot_idx;
   FOR side IN 1..2 LOOP
     walk := CASE WHEN side=1 THEN -1 ELSE 1 END;
     IF direction<>0 AND walk<>direction THEN CONTINUE; END IF;
     idx := pivot_idx;
     at_day := pivot_day;
     WHILE walk*(at_day-centre)<5781 LOOP
       idx := idx+walk;
       IF idx>=0 AND idx<cardinality(pos_days) THEN
         at_day := pos_days[idx+1];
       ELSIF idx<0 AND -idx<cardinality(neg_days) THEN
         at_day := neg_days[1-idx];
       ELSE
         -- புதிய வாயில் எப்போதும் அடித்தளத்திலிருந்து விலகும் திசையில்.
         -- எதிர்மறைப் பக்கத்தில் F+|i| என்பது பழைய தவறு. குறியைத் தக்கவை.
         IF (walk=1 AND idx<>cardinality(pos_days))
            OR (walk=-1 AND -idx<>cardinality(neg_days)) THEN
           RAISE EXCEPTION 'வாயில் நினைவகத்தில் இடைவெளி %',idx;
         END IF;
         mix := stage54.sauceWithScars(f,f+idx);
         jump := 41+stage54.pick(mix,1,1,922::numeric);
         IF jump IS NULL OR jump<>trunc(jump) OR jump NOT BETWEEN 42 AND 963 THEN
           RAISE EXCEPTION 'செல்லாத வாயில் இடைவெளி %',idx;
         END IF;
         at_day := at_day+walk*jump;
         IF walk=1 THEN pos_days := array_append(pos_days,at_day);
         ELSE neg_days := array_append(neg_days,at_day); END IF;
       END IF;
     END LOOP;
     IF walk=1 THEN hi := idx; ELSE lo := idx; END IF;
   END LOOP;

   -- குறைந்தபட்ச இடைவெளி 42. இருபுறமும் 5781 நாள் சாளரத்திற்கும்
   -- அதன் இரு புற எல்லைகளுக்கும் 280 இடைவெளிகள் போதும்.
   IF direction=0 THEN
     IF c>=f THEN lo := greatest(lo,hi-280);
     ELSE hi := least(hi,lo+280); END IF;
   END IF;
   WITH points AS MATERIALIZED (
     SELECT i,CASE WHEN i<0 THEN neg_days[1-i] ELSE pos_days[i+1] END AS d
     FROM generate_series(lo,hi) AS p(i)
   ), original AS MATERIALIZED (
     SELECT a.i AS left_idx,b.i AS right_idx,a.d AS left_day,b.d-a.d AS span,
            row_number() OVER (ORDER BY a.i DESC,b.i DESC) AS insertion
     FROM points AS a JOIN points AS b ON b.i>=a.i+6
     WHERE b.d-a.d BETWEEN 252 AND 5781
       AND ((direction=0 AND a.d<c AND c<=b.d)
         OR (direction=1 AND a.i=pivot_idx)
         OR (direction=-1 AND b.i=pivot_idx))
   ), permitted AS MATERIALIZED (
     SELECT * FROM original WHERE span<=5778
   ), stable_order AS MATERIALIZED (
     SELECT *,row_number() OVER (ORDER BY span,insertion) AS old_pos FROM permitted
   ), adjusted AS (
     -- சமநீளத் தொடரின் முதல் இடத்தை மாற்றாமல் அதனுள் மட்டும் மறுவரிசை.
     SELECT left_idx,right_idx,min(old_pos) OVER (PARTITION BY span)
            +row_number() OVER (PARTITION BY span ORDER BY left_day)-1 AS new_pos
     FROM stable_order
   )
   SELECT array_agg(left_idx ORDER BY new_pos),array_agg(right_idx ORDER BY new_pos)
     INTO openings,closings FROM adjusted;
   n := cardinality(openings);
   IF n IS NULL OR n<1 THEN RAISE EXCEPTION 'ஆண்டு %க்கு வாயில் இணை இல்லை',year_no; END IF;
   mix := stage54.sauceWithScars(c,centre);
   q := stage54.pick(mix,1,CASE direction WHEN 0 THEN 10 WHEN 1 THEN 11 ELSE 12 END,n::numeric);
   IF q IS NULL OR q<>trunc(q) OR q NOT BETWEEN 1 AND n THEN
     RAISE EXCEPTION 'ஆண்டு %க்கு தரவரிசை தவறு',year_no;
   END IF;
   oi := openings[q::integer];
   ci := closings[q::integer];
   SELECT array_agg(CASE WHEN i<0 THEN neg_days[1-i] ELSE pos_days[i+1] END ORDER BY i)
     INTO gates FROM generate_series(oi,ci) AS p(i);
   IF ci-oi<6 OR cardinality(gates)<>ci-oi+1
      OR gates[ci-oi+1]-gates[1] NOT BETWEEN 252 AND 5778 THEN
     RAISE EXCEPTION 'ஆண்டு %க்கு வாயில் எல்லைகள் தவறு',year_no;
   END IF;
   yr := ROW(year_no,oi,ci,gates[1],gates[ci-oi+1])::pastafari_sql_tamil.year_rec;
   IF steps=0 THEN
     -- 365 நாள் ஊகம் புள்ளிவிவரத்திற்கு மட்டும். எதிர்மறையிலும் கீழ்நோக்கி வகுக்கிறோம்.
     delta := t-(gates[1]+1);
     ignored := 5000+div(delta,365)-CASE WHEN mod(delta,365)<0 THEN 1 ELSE 0 END;
   ELSIF (direction=1 AND oi<>pivot_idx) OR (direction=-1 AND ci<>pivot_idx) THEN
     RAISE EXCEPTION 'ஆண்டு %க்கு முந்தைய வாயில் இணைப்பு தொலைந்தது',year_no;
   END IF;

   -- பழைய மூடிய இடைவெளி நடை திறப்பு நாளில் நின்றது. அந்நாளில் மட்டும்
   -- திசையைப் பின்னோக்கித் திருத்தி, ஒவ்வொரு முறையும் ஓர் ஆண்டே நகர்கிறோம்.
   prior_direction := CASE WHEN t>(yr).close_gate_day THEN 1
                           WHEN t<(yr).open_gate_day THEN -1 ELSE 0 END;
   direction := CASE WHEN t=(yr).open_gate_day THEN -1 ELSE prior_direction END;
   IF direction=0 THEN
     RETURN NEXT;
     RETURN;
   END IF;
   pivot_idx := CASE WHEN direction=1 THEN ci ELSE oi END;
   pivot_day := CASE WHEN direction=1 THEN (yr).close_gate_day ELSE (yr).open_gate_day END;
   centre := pivot_day;
   year_no := year_no+direction;
   steps := steps+1;
 END LOOP;
END;
$fn$;
