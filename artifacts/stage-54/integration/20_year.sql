-- கட்டம் 54. வாயில் இடைவெளிக்கு மட்டும் உரிய, மீண்டும் கணக்கிடக்கூடிய நினைவகம்.
-- இயக்க உரிமையாளரே பதிவுகளை உருவாக்குவார். வெளியில் இருந்து விடைகள் வருவதில்லை.
CREATE UNLOGGED TABLE stage54.gap_memo (
 idx integer PRIMARY KEY CHECK (idx<>0),
 foundation numeric NOT NULL,
 target_day numeric NOT NULL CHECK (target_day=foundation+idx),
 bowls numeric[] NOT NULL CHECK (array_ndims(bowls)=1 AND array_lower(bowls,1)=1
   AND cardinality(bowls)=6 AND array_position(bowls,NULL::numeric) IS NULL
   AND 1<=ALL(bowls) AND 170141183460469231731687303715884105727::numeric>=ALL(bowls)),
 ord integer[] NOT NULL CHECK (array_ndims(ord)=1 AND array_lower(ord,1)=1
   AND cardinality(ord)=6 AND ord @> ARRAY[1,2,3,4,5,6]),
 gap integer NOT NULL CHECK (gap BETWEEN 42 AND 963),
 source_tag text NOT NULL,
 proof bytea NOT NULL CHECK (octet_length(proof)=32)
);
REVOKE ALL ON TABLE stage54.gap_memo FROM PUBLIC;

-- கணக்கிட்ட செயல்பாடுகளின் வரையறைகள் மாறினால் பழைய பதிவுகளைப் பயன்படுத்தக் கூடாது.
CREATE FUNCTION stage54.gap_identity() RETURNS text LANGUAGE sql STABLE
SET search_path=pg_catalog AS $id$
 SELECT 'stage54.sauceWithScars(F,F+i)/pick(1,1,922)/' ||
   encode(sha256(convert_to(string_agg(pg_get_functiondef(fn::regprocedure),E'\n' ORDER BY fn),
                             'UTF8')),'hex')
 FROM unnest(ARRAY[
    'stage54.scarSave(numeric)',
    'stage54.sauceWithScars(numeric,numeric)',
    'stage54.pick(pastafari_sql_tamil.sauce_result,integer,integer,numeric)',
    'pastafari_sql_tamil.foundation_day()',
    'pastafari_sql_tamil.answer_at(pastafari_sql_tamil.answer_stream,numeric)',
    'pastafari_sql_tamil.next_bowl_in_drop46_order(pastafari_sql_tamil.sauce_result,integer)'
 ]) AS definitions(fn)
$id$;
REVOKE ALL ON FUNCTION stage54.gap_identity() FROM PUBLIC;

CREATE FUNCTION stage54.prime_gaps(first_idx integer,last_idx integer)
RETURNS integer LANGUAGE plpgsql VOLATILE STRICT AS $prime$
DECLARE
 f numeric := pastafari_sql_tamil.foundation_day();
 tag text;
 mix pastafari_sql_tamil.sauce_result;
 v numeric;
 jump integer;
 stamp bytea;
 total integer := 0;
BEGIN
 IF first_idx=0 OR last_idx=0 OR (first_idx<0)<>(last_idx<0)
    OR abs(last_idx::bigint-first_idx::bigint)>=512 THEN
   RAISE EXCEPTION 'ஒரே திசையில் 1 முதல் 512 பூச்சியமற்ற குறியீடுகள் தேவை' USING ERRCODE='22023';
 END IF;
 IF NOT EXISTS (SELECT FROM pg_catalog.pg_class AS p
     WHERE p.oid='stage54.gap_memo'::regclass AND pg_catalog.pg_get_userbyid(p.relowner)=current_user) THEN
   RAISE EXCEPTION 'வாயில் நினைவகம் உரிமையாளருக்கு மட்டும்' USING ERRCODE='42501';
 END IF;
 tag := stage54.gap_identity();
 FOR j IN least(first_idx,last_idx)..greatest(first_idx,last_idx) LOOP
   -- மறுஅழைப்பில் ஏற்கெனவே சரியான பதிவுக்கு மீண்டும் சாறு தயாரிக்க வேண்டாம்.
   IF EXISTS (SELECT FROM stage54.gap_memo AS m WHERE m.idx=j AND m.foundation=f
       AND m.target_day=f+j AND m.source_tag=tag
       AND m.proof=sha256(jsonb_send(jsonb_build_array(tag,j,f,f+j,m.bowls,m.ord,m.gap)))
       AND m.gap=41+stage54.pick(ROW(m.bowls,m.ord)::pastafari_sql_tamil.sauce_result,1,1,922))
   THEN
     total := total+1;
     CONTINUE;
   END IF;
   mix := stage54.sauceWithScars(f,f+j);
   v := 41+stage54.pick(mix,1,1,922);
   IF v IS NULL OR v<>trunc(v) OR v NOT BETWEEN 42 AND 963 THEN
     RAISE EXCEPTION 'செல்லாத வாயில் இடைவெளி %',j;
   END IF;
   jump := v::integer;
   stamp := sha256(jsonb_send(jsonb_build_array(tag,j,f,f+j,mix.bowls,mix.order_at_drop_46,jump)));
   INSERT INTO stage54.gap_memo(idx,foundation,target_day,bowls,ord,gap,source_tag,proof)
   VALUES (j,f,f+j,mix.bowls,mix.order_at_drop_46,jump,tag,stamp)
   ON CONFLICT (idx) DO UPDATE SET foundation=excluded.foundation,target_day=excluded.target_day,
       bowls=excluded.bowls,ord=excluded.ord,gap=excluded.gap,
       source_tag=excluded.source_tag,proof=excluded.proof;
   total := total+1;
 END LOOP;
 RETURN total;
END;
$prime$;
REVOKE ALL ON FUNCTION stage54.prime_gaps(integer,integer) FROM PUBLIC;

-- ஒவ்வொரு அழைப்புக்கும் தனியாக 512 இடங்கள். ஒவ்வோர் இடத்திலும் உண்மைக்
-- குறியீடும் நாளும் இருப்பதால் சுற்றி வந்தபின் பழைய நாள் பயன்படாது.
CREATE FUNCTION stage54.locate(c numeric,t numeric)
RETURNS TABLE(yr pastafari_sql_tamil.year_rec,gates numeric[],steps integer,ignored numeric)
LANGUAGE plpgsql VOLATILE STRICT AS $fn$
DECLARE
 f numeric := pastafari_sql_tamil.foundation_day();
 local_idx integer[] := array_fill(NULL::integer,ARRAY[512]);
 local_days numeric[] := array_fill(NULL::numeric,ARRAY[512]);
 window_days numeric[];
 slot integer;
 signed_idx integer;
 tag text;
 memo record;
 memo_hits integer := 0;
 computed integer := 0;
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
 IF EXISTS (SELECT FROM pg_catalog.pg_class AS p
     WHERE p.oid=to_regclass('stage54.gap_memo') AND pg_catalog.pg_get_userbyid(p.relowner)=current_user)
 THEN tag := stage54.gap_identity(); END IF;
 local_idx[1] := 0;
 local_days[1] := f;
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
       slot := 1+(idx & 511);
       IF local_idx[slot]=idx THEN
         at_day := local_days[slot];
       ELSE
         -- இரு முனைகளில் அடித்தளத்திலிருந்து தொலைவான முனையின் குறியீடு.
         -- எதிர்த்திசையில் நகரும்போதும் அதே இடைவெளியே பயன்படுகிறது.
         signed_idx := CASE WHEN walk=1 THEN CASE WHEN idx>0 THEN idx ELSE idx-1 END
                            ELSE CASE WHEN idx<0 THEN idx ELSE idx+1 END END;
         jump := NULL;
         IF tag IS NOT NULL THEN
           SELECT m.bowls,m.ord,m.gap,m.proof INTO memo
           FROM stage54.gap_memo AS m WHERE m.idx=signed_idx AND m.foundation=f
               AND m.target_day=f+signed_idx AND m.source_tag=tag;
           IF FOUND AND memo.proof=sha256(jsonb_send(jsonb_build_array(
                   tag,signed_idx,f,f+signed_idx,memo.bowls,memo.ord,memo.gap))) THEN
             mix := ROW(memo.bowls,memo.ord)::pastafari_sql_tamil.sauce_result;
             IF memo.gap=41+stage54.pick(mix,1,1,922::numeric) THEN
               jump := memo.gap;
               memo_hits := memo_hits+1;
             END IF;
           END IF;
         END IF;
         IF jump IS NULL THEN
           mix := stage54.sauceWithScars(f,f+signed_idx);
           jump := 41+stage54.pick(mix,1,1,922::numeric);
           computed := computed+1;
         END IF;
         IF jump IS NULL OR jump<>trunc(jump) OR jump NOT BETWEEN 42 AND 963 THEN
           RAISE EXCEPTION 'செல்லாத வாயில் இடைவெளி %',signed_idx;
         END IF;
         at_day := at_day+walk*jump;
         local_idx[slot] := idx;
         local_days[slot] := at_day;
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
   IF hi-lo>280 THEN RAISE EXCEPTION 'வாயில் சாளரம் மிகப் பெரியது'; END IF;
   window_days := ARRAY[]::numeric[];
   FOR j IN lo..hi LOOP
     slot := 1+(j & 511);
     IF local_idx[slot] IS DISTINCT FROM j THEN RAISE EXCEPTION 'வாயில் % விடுபட்டது',j; END IF;
     window_days := array_append(window_days,local_days[slot]);
   END LOOP;
   WITH points AS MATERIALIZED (
     SELECT i,window_days[i-lo+1] AS d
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
   gates := window_days[(oi-lo+1):(ci-lo+1)];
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
     RAISE DEBUG 'வாயில் மீள்பயன்பாடு %, புதிய கணக்கு %, ஆண்டு நகர்வுகள் %',memo_hits,computed,steps;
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
