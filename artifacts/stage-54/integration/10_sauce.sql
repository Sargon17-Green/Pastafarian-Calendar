-- கட்டம் 54. சேமிப்பின் பழைய பூச்சிய மீதியை மட்டும் மேல் எல்லைக்கு மாற்றுக.
CREATE FUNCTION stage54.scarSave(x numeric) RETURNS numeric
LANGUAGE plpgsql IMMUTABLE STRICT AS $fn$
DECLARE
 m constant numeric := pastafari_sql_tamil.save_modulus();
 r numeric := mod(x,m);
BEGIN
 IF r<0 THEN r := r+m; END IF;
 IF r=0 THEN r := m; END IF;
 IF r NOT BETWEEN 1 AND m OR r<>trunc(r) THEN
   RAISE EXCEPTION 'சேமிக்கத் தகுதியற்ற முழு எண் %',x;
 END IF;
 RETURN r;
END;
$fn$;

CREATE FUNCTION stage54.sauceWithScars(c numeric,t numeric)
RETURNS pastafari_sql_tamil.sauce_result
LANGUAGE plpgsql VOLATILE STRICT AS $fn$
DECLARE
 f constant numeric := pastafari_sql_tamil.foundation_day();
 m constant numeric := pastafari_sql_tamil.save_modulus();
 programCounter integer := 1;
 changes integer := 0;
 ctx pastafari_sql_tamil.monster_context;
 tags numeric[];
 span numeric;
 counts pastafari_sql_tamil.work_counts;
 stones numeric[] := ARRAY[17,29,43,71,101]::numeric[];
 frozen numeric[];
 trial numeric[];
 pending numeric[];
 recovered numeric[];
 book numeric[] := array_fill(NULL::numeric,ARRAY[46,5]);
 hidden numeric[] := array_fill(NULL::numeric,ARRAY[7]);
 drops numeric[] := array_fill(NULL::numeric,ARRAY[46]);
 gaps constant integer[] := ARRAY[1,3,7];
 prior numeric[] := array_fill(NULL::numeric,ARRAY[3]);
 -- பழைய பூச்சியத் தொடக்க அட்டவணையின் முன் வரிசை 0 வெறுமை.
 coeff constant integer[] := '[0:14]={0,3,5,7,11,13,17,19,23,29,31,37,41,43,47}';
 kinds constant integer[] := '[0:11]={0,1,2,3,4,5,1,2,3,4,5,1}';
 primes constant integer[] := ARRAY[17,19,23,29,31,37];
 fac constant integer[] := ARRAY[120,24,6,2,1,1];
 ids constant integer[] := ARRAY[1,2,3,4,5,6];
 bowls numeric[] := array_fill(NULL::numeric,ARRAY[6]);
 pours numeric[] := array_fill(0::numeric,ARRAY[6]);
 aliases integer[];
 unused integer[];
 seq integer[] := array_fill(NULL::integer,ARRAY[6]);
 latch integer[];
 rank1 integer;
 rank0 integer;
 slot integer;
 idx integer;
 prv integer;
 nxt integer;
 i integer := 1;
 stir integer := 0;
 x numeric;
 y numeric;
 mix numeric;
 sq numeric;
 hiddenReads integer := 0;
 aliasReads integer := 0;
 stoneDiff integer := 0;
 bowlDiff integer := 0;
 commits integer := 0;
 grinds integer := 0;
BEGIN
 IF c IN ('NaN'::numeric,'Infinity'::numeric,'-Infinity'::numeric)
    OR t IN ('NaN'::numeric,'Infinity'::numeric,'-Infinity'::numeric)
    OR c<>trunc(c) OR t<>trunc(t) THEN
   RAISE EXCEPTION 'சாறு தயாரிக்க இரு முழு நாட்கள் தேவை' USING ERRCODE='22023';
 END IF;
 ctx := pastafari_sql_tamil.base_dispatch(
            pastafari_sql_tamil.new_monster_context(trunc(c),trunc(t)));
 IF ctx.status IS DISTINCT FROM 'READY' THEN
   RAISE EXCEPTION 'சாற்றின் தனிச் சூழலைத் தொடங்க இயலவில்லை';
 END IF;
 ctx.retry_budget := 1;
 LOOP
   changes := changes+1;
   IF changes>1024 THEN RAISE EXCEPTION 'சாற்றின் நிலைமாற்ற வரம்பு மீறப்பட்டது'; END IF;
   CASE programCounter
   WHEN 1 THEN
     -- பழைய நாள் எண்ணில் அடித்தளம் பூச்சியம். இங்கு மட்டும் ஒன்றாகக் காக்கிறோம்.
     tags := ARRAY[ctx.calculation_day,ctx.target_day];
     FOR j IN 1..2 LOOP
       x := tags[j];
       tags[j] := 2*abs(x-f);
       IF x>=f THEN tags[j] := tags[j]+1; END IF;
       IF x=f AND tags[j]<>1 THEN tags[j] := 1; END IF;
     END LOOP;
     span := abs(tags[2]-tags[1]);
     IF span<>abs(t-c) THEN span := abs(t-c); END IF;
     counts := ROW(tags[1],tags[2],trunc(span)+1,tags[1]+tags[2],
                   CASE WHEN t<c THEN 1 WHEN t=c THEN 2 ELSE 3 END)
                   ::pastafari_sql_tamil.work_counts;
     IF counts IS DISTINCT FROM pastafari_sql_tamil.work_counts(c,t) THEN
       RAISE EXCEPTION 'நாள் எண்ணிக்கைகள் பொருந்தவில்லை';
     END IF;
     FOR j IN 1..6 LOOP
       x := counts.action+j*counts.target+counts.distance+counts.connection
            +counts.direction+primes[j]*primes[j];
       bowls[j] := stage54.scarSave(x*x+j);
     END LOOP;
     programCounter := 10;
   WHEN 10 THEN
     frozen := stones;
     FOR j IN 1..5 LOOP book[i][j] := frozen[j]; END LOOP;
     IF i=46 THEN
       i := 1;
       programCounter := 20;
     ELSE
       programCounter := 11;
     END IF;
   WHEN 11 THEN
     -- இடத்திலேயே மாறும் பழைய வரிசை. அடுத்த கல் மாறிய முந்தைய கல்லைப் படிக்கும்.
     trial := frozen;
     trial[1] := stage54.scarSave(trial[1]*trial[1]+3*trial[2]+i+1);
     trial[2] := stage54.scarSave(trial[2]*trial[2]+5*trial[3]+trial[1]);
     trial[3] := stage54.scarSave(trial[3]*trial[3]+7*trial[4]+trial[2]);
     trial[4] := stage54.scarSave(trial[4]*trial[4]+11*trial[5]+trial[3]);
     trial[5] := stage54.scarSave(trial[5]*trial[5]+13*trial[1]+trial[4]);
     programCounter := 12;
   WHEN 12 THEN
     -- ஐந்தையும் ஒரே உறைந்த பிரதியிலிருந்து எழுதிய பின்பே நிலைக்கு ஒப்புதல்.
     pending := ARRAY[
       stage54.scarSave(frozen[1]*frozen[1]+3*frozen[2]+i+1),
       stage54.scarSave(frozen[2]*frozen[2]+5*frozen[3]+frozen[1]),
       stage54.scarSave(frozen[3]*frozen[3]+7*frozen[4]+frozen[2]),
       stage54.scarSave(frozen[4]*frozen[4]+11*frozen[5]+frozen[3]),
       stage54.scarSave(frozen[5]*frozen[5]+13*frozen[1]+frozen[4])];
     IF array_position(pending,NULL::numeric) IS NOT NULL THEN
       RAISE EXCEPTION 'கல் வரிசை % முழுமையில்லை',i+1;
     END IF;
     IF trial<>pending THEN stoneDiff := stoneDiff+1; END IF;
     stones := pending;
     i := i+1;
     programCounter := 10;
   WHEN 20 THEN
     x := stage54.scarSave(counts.action+(2*i+1)*counts.target
             +(3*i+1)*counts.distance+(4*i+2)*counts.connection
             +4*(i+1)*counts.direction+book[i][1]+book[i][2]+book[i][3]
             +book[i][4]+book[i][5]);
     FOR j IN 1..7 LOOP
       x := stage54.scarSave(x*x+3*x+book[i][kinds[j]]+j);
     END LOOP;
     hidden[8-i] := x;
     IF i<7 THEN i := i+1;
     ELSE i := 1; programCounter := 30;
     END IF;
   WHEN 30 THEN
     -- முன்னைய வெளித்துளி கிடைக்காத இடத்தில் 0,-1,...,-6 ஐ
     -- மறைத் துளி 1..7 ஆக மாற்றி, தலைகீழ் சேமிப்பில் வாசிக்கிறோம்.
     FOR j IN 1..3 LOOP
       slot := i-gaps[j];
       prior[j] := drops[slot];
       IF slot<=0 THEN
         prior[j] := hidden[8-(1-slot)];
         hiddenReads := hiddenReads+1;
       END IF;
       IF prior[j] IS NULL THEN RAISE EXCEPTION 'முந்தைய துளி % இல்லை',slot; END IF;
     END LOOP;
     FOR j IN 1..5 LOOP stones[j] := book[i][j]; END LOOP;
     x := stage54.scarSave(stones[1]*counts.action+stones[2]*counts.target
            +stones[3]*counts.distance+stones[4]*counts.connection
            +stones[5]*counts.direction+prior[1]+3*prior[2]+5*prior[3]+i);
     programCounter := 31;
   WHEN 31 THEN
     FOR j IN 1..11 LOOP
       x := stage54.scarSave(x*x+coeff[j]*x+coeff[j+1]*prior[1]+coeff[j+2]*prior[2]
                            +coeff[j+3]*prior[3]+stones[kinds[j]]);
       grinds := grinds+1;
     END LOOP;
     drops[i] := x;
     programCounter := 40;
   WHEN 40 THEN
     -- துளிக்கும் பிந்தைய கலக்கத்திற்கும் பொதுவான வரிசை நினைவகம்.
     rank1 := mod(x-1,720)::integer+1;
     rank0 := rank1-1;
     unused := ids;
     FOR j IN 1..6 LOOP
       slot := 1+rank0/fac[j];
       seq[j] := unused[slot];
       unused := array_remove(unused,seq[j]);
       rank0 := rank0%fac[j];
     END LOOP;
     IF rank0<>0 OR cardinality(unused)<>0 OR array_position(seq,NULL::integer) IS NOT NULL THEN
       RAISE EXCEPTION 'வரிசைத் தரம் % செல்லாது',rank1;
     END IF;
     frozen := bowls;
     pending := array_fill(NULL::numeric,ARRAY[6]);
     programCounter := CASE WHEN stir=0 THEN 41 ELSE 61 END;
   WHEN 41 THEN
     -- பழைய ஊற்றியின் 1,2,3 இங்கு இடங்கள். நிலையான கிண்ண எண்களாக வாசிக்கக் கூடாது.
     aliases := seq;
     sq := x*x;
     FOR j IN 1..3 LOOP
       pours[j] := stage54.scarSave(sq+stones[j]*frozen[aliases[j]]+(2*j+1)*i);
       IF recovered IS NULL THEN aliasReads := aliasReads+1; END IF;
     END LOOP;
     trial := frozen;
     programCounter := 42;
   WHEN 42 THEN
     -- பழைய மாறும் பிரதியும், நிலையான ஆறு உள்ளீடுகளின் நிழல் பிரதியும் தனித்தனி.
     FOR j IN 1..6 LOOP
       idx := seq[j];
       prv := seq[1+(j+4)%6];
       nxt := seq[1+j%6];
       y := pours[j]+x+stones[kinds[j]];
       mix := trial[idx]+2*trial[prv]+3*trial[nxt]+y;
       trial[idx] := stage54.scarSave(mix*mix+5*trial[prv]*trial[nxt]+i*j);
       mix := frozen[idx]+2*frozen[prv]+3*frozen[nxt]+y;
       pending[idx] := stage54.scarSave(mix*mix+5*frozen[prv]*frozen[nxt]+i*j);
     END LOOP;
     IF recovered IS NULL AND trial<>pending THEN bowlDiff := bowlDiff+1; END IF;
     programCounter := 50;
   WHEN 50 THEN
     IF recovered IS NOT NULL AND recovered IS DISTINCT FROM pending THEN
       RAISE EXCEPTION 'மீட்ட கிண்ணங்கள் முதன்மை மீள்கணக்கீட்டுடன் பொருந்தவில்லை. துளி %, கலக்கம் %',i,stir;
     END IF;
     IF cardinality(pending) IS DISTINCT FROM 6
        OR array_position(pending,NULL::numeric) IS NOT NULL
        OR NOT (1<=ALL(pending) AND m>=ALL(pending)) THEN
       programCounter := 90;
     ELSE
       bowls := pending;
       recovered := NULL;
       commits := commits+1;
       IF stir>0 THEN
         programCounter := CASE WHEN stir=12 THEN 70 ELSE 60 END;
       ELSIF i=46 THEN
         latch := seq;
         programCounter := 60;
       ELSE
         i := i+1;
         programCounter := 30;
       END IF;
     END IF;
   WHEN 60 THEN
     stir := stir+1;
     x := stage54.scarSave(bowls[1]+bowls[2]+bowls[3]+bowls[4]+bowls[5]+bowls[6]+149*stir);
     programCounter := 40;
   WHEN 61 THEN
     FOR j IN 1..6 LOOP
       idx := seq[j];
       prv := seq[1+(j+4)%6];
       nxt := seq[1+j%6];
       mix := frozen[idx]+3*frozen[prv]+5*frozen[nxt]+x+stir+j*j;
       pending[idx] := stage54.scarSave(mix*mix+7*frozen[prv]*frozen[nxt]);
     END LOOP;
     programCounter := 50;
   WHEN 70 THEN
     IF i<>46 OR stir<>12 OR commits<>58 OR hiddenReads<>11 OR grinds<>506
        OR aliasReads<>138 OR latch IS DISTINCT FROM
          pastafari_sql_tamil.bowl_order_from_drop(drops[46]) THEN
       RAISE EXCEPTION 'சாற்றின் சுற்றுகள் அல்லது துளி 46 வரிசை பொருந்தவில்லை';
     END IF;
     ctx.metrics := jsonb_build_object('நிலைமாற்றங்கள்',changes,'கல் வேறுபாடுகள்',stoneDiff,
          'மறை வாசிப்புகள்',hiddenReads,'அரைப்புகள்',grinds,'ஊற்றுகள்',aliasReads,
          'கிண்ண வேறுபாடுகள்',bowlDiff,'முழு ஒப்புதல்கள்',commits,'இறுதிக் கலக்கங்கள்',stir,
          'மீட்புகள்',ctx.recovery_depth);
     RAISE DEBUG 'சாற்றின் அளவீடுகள் %',ctx.metrics;
     RETURN ROW(bowls,latch)::pastafari_sql_tamil.sauce_result;
   WHEN 90 THEN
     -- ஒரு முறைக்கு மட்டும் ஆய்வு முடிந்த முந்தைய நிலையிலிருந்து தனி வழியில் மீட்டல்.
     IF ctx.retry_budget<1 THEN
       RAISE EXCEPTION 'கிண்ண மீட்பு தோல்வி. துளி %, கலக்கம் %',i,stir;
     END IF;
     ctx.retry_budget := ctx.retry_budget-1;
     ctx.recovery_depth := ctx.recovery_depth+1;
     RAISE DEBUG 'உறைந்த கிண்ணங்களிலிருந்து மீட்பு. துளி %, கலக்கம் %',i,stir;
     IF stir=0 THEN pending := pastafari_sql_tamil.bowl_round(frozen,drops[i],i);
     ELSE pending := pastafari_sql_tamil.post_stir_round(frozen,stir);
     END IF;
     IF array_ndims(pending) IS DISTINCT FROM 1 OR array_lower(pending,1) IS DISTINCT FROM 1
        OR cardinality(pending) IS DISTINCT FROM 6 OR array_position(pending,NULL::numeric) IS NOT NULL
        OR NOT (1<=ALL(pending) AND m>=ALL(pending)) THEN
       RAISE EXCEPTION 'மீட்ட கிண்ணங்களின் வடிவம் அல்லது மதிப்பு செல்லாது. துளி %, கலக்கம் %',i,stir;
     END IF;
     -- தனி வழியின் விடையை வைத்துவிட்டு அதே உறைந்த நிலையிலிருந்து
     -- முதன்மை வழியில் புதிதாகக் கணக்கிடுக. ஒப்பீடு நிலை 50 இல் நடைபெறும்.
     recovered := pending;
     pending := array_fill(NULL::numeric,ARRAY[6]);
     programCounter := CASE WHEN stir=0 THEN 41 ELSE 61 END;
   ELSE
     RAISE EXCEPTION 'அறியாத சாற்று நிலை %',programCounter;
   END CASE;
 END LOOP;
END;
$fn$;

CREATE FUNCTION stage54.pick(s pastafari_sql_tamil.sauce_result,b integer,seal integer,n numeric)
RETURNS numeric LANGUAGE plpgsql VOLATILE STRICT AS $fn$
DECLARE
 m constant numeric := pastafari_sql_tamil.save_modulus();
 oldNext integer;
 successor integer;
 stream pastafari_sql_tamil.answer_stream;
 x numeric;
 z numeric;
 step integer;
 places integer := 1;
 space numeric := m;
 ticket numeric;
 lastOk numeric;
 advances numeric := 0;
 chosen numeric;
 selected numeric;
BEGIN
 IF b NOT BETWEEN 1 AND 6 OR n IN ('NaN'::numeric,'Infinity'::numeric,'-Infinity'::numeric)
    OR n<1 OR n<>trunc(n) OR array_ndims(s.bowls) IS DISTINCT FROM 1
    OR array_lower(s.bowls,1) IS DISTINCT FROM 1 OR cardinality(s.bowls) IS DISTINCT FROM 6
    OR array_ndims(s.order_at_drop_46) IS DISTINCT FROM 1
    OR array_lower(s.order_at_drop_46,1) IS DISTINCT FROM 1
    OR cardinality(s.order_at_drop_46) IS DISTINCT FROM 6 THEN
   RAISE EXCEPTION 'தவறான கிண்ணம், வரிசை அல்லது தேர்வு எண்ணிக்கை' USING ERRCODE='22023';
 END IF;
 FOREACH x IN ARRAY s.bowls LOOP
   IF x IS NULL OR x NOT BETWEEN 1 AND m OR x<>trunc(x) THEN
     RAISE EXCEPTION 'கிண்ணத்தின் மதிப்பு செல்லாது' USING ERRCODE='22023';
   END IF;
 END LOOP;
 -- பழைய நிலையான சுழற்சி நினைவில் உள்ள அடுத்த கிண்ணத்துடன் ஒத்தால் மட்டும் பயன்படும்.
 oldNext := 1+b%6;
 successor := pastafari_sql_tamil.next_bowl_in_drop46_order(s,b);
 IF successor IS NULL THEN
   RAISE EXCEPTION 'துளி 46 வரிசை செல்லாது' USING ERRCODE='22023';
 END IF;
 IF oldNext<>successor THEN oldNext := successor; END IF;
 z := s.bowls[b]+seal+181;
 x := stage54.scarSave(z*z+179*s.bowls[oldNext]+seal);
 z := x+seal+194;
 step := CASE WHEN mod(stage54.scarSave(z*z+193*x+197*s.bowls[6]),2)=1 THEN 1 ELSE -1 END;
 stream := ROW(x,step)::pastafari_sql_tamil.answer_stream;
 ticket := pastafari_sql_tamil.answer_at(stream,0);
 IF n>m THEN
   -- முதல் பதிலுக்குக் குறைந்த இடமதிப்பு. தேவையான அளவு வரை மட்டும் வளையம் விரியும்.
   WHILE space<n LOOP
     IF places>=3428 THEN
       RAISE EXCEPTION 'விரிந்த தேர்வு எண் துல்லிய எண் வகையின் வரம்பை மீறுகிறது'
         USING ERRCODE='22003';
     END IF;
     ticket := ticket+(pastafari_sql_tamil.answer_at(stream,places)-1)*space;
     space := space*m;
     places := places+1;
   END LOOP;
 END IF;
 IF ticket IS NULL OR ticket NOT BETWEEN 1 AND space THEN
   RAISE EXCEPTION 'தேர்வு வளையத்தின் எல்லை மீறப்பட்டது';
 END IF;
 -- முழுத் தொகுதிகளுக்கு வெளியே உள்ள வால் முழுவதும் நிராகரிக்கப்படும்.
 -- ஒரே திசையில் முதல் ஏற்கத்தக்க இடம் வரை நகர்வதற்குச் சமமான தாவல்.
 lastOk := div(space,n)*n;
 IF ticket>lastOk THEN
   advances := CASE WHEN step=1 THEN space-ticket+1 ELSE ticket-lastOk END;
 END IF;
 IF places=1 THEN
   chosen := pastafari_sql_tamil.answer_at(stream,advances);
 ELSE
   chosen := ticket+step*advances;
   IF chosen>space THEN chosen := chosen-space; END IF;
 END IF;
 IF chosen IS NULL OR chosen NOT BETWEEN 1 AND lastOk THEN
   RAISE EXCEPTION 'நிராகரிப்புக்குப் பின் முறையற்ற தேர்வு';
 END IF;
 selected := 1+mod(chosen-1,trunc(n));
 RAISE DEBUG 'கிண்ணம் %, அடுத்தது %, திசை %, இலக்கங்கள் %, நிராகரிப்புகள் %, தரவரிசை %',
             b,successor,step,places,advances,selected;
 RETURN trunc(selected);
END;
$fn$;
