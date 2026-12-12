-- ஆண்டு அமைப்பின் தனித்த நிலைமாற்றங்கள். ஆண்டில் அதிகபட்சம் 5778 நாட்கள்.
-- இடைவெளி குறைந்தது 42 என்பதால் G ≤ 137.
CREATE FUNCTION stage54.partition_at(g integer,k integer,r integer,q numeric)
RETURNS TABLE(family_size numeric,parts integer[])
LANGUAGE plpgsql IMMUTABLE AS $fn$
DECLARE
 keep boolean;
 free_sites integer;
 need integer;
 block_size numeric;
 wanted numeric := q;
 last_pos integer := 0;
BEGIN
 IF g IS NULL OR g NOT BETWEEN 6 AND 137 OR k IS NULL OR k NOT BETWEEN 6 AND least(g,17)
    OR (r IS NOT NULL AND r NOT BETWEEN 0 AND g)
    OR q IS NULL OR q<1 OR q<>trunc(q) THEN RETURN; END IF;
 -- பழைய குடும்பம் G−1 இடங்களிலிருந்து K−1 பிரிப்பான்களைத் தேர்கிறது.
 -- கட்டாய இடத்தை நீக்கி மீதி இடங்களை மட்டும் வரிசைப்படுத்தினாலும்
 -- முதல் வேறுபட்ட பிரிப்பானின் ஒப்பீடு மாறாது. அதனால் அகரவரிசை மாறாது.
 keep := r IS NOT NULL AND r>0 AND r<g;
 free_sites := g-1-keep::integer;
 need := k-1-keep::integer;
 family_size := div(factorial(free_sites),factorial(need)*factorial(free_sites-need));
 IF q>family_size THEN RETURN; END IF;
 parts := ARRAY[]::integer[];
 FOR pos IN 1..(g-1) LOOP
   IF NOT (keep AND pos=r) THEN
     IF need=0 THEN CONTINUE; END IF;
     free_sites := free_sites-1;
     block_size := div(factorial(free_sites),factorial(need-1)*factorial(free_sites-need+1));
     IF wanted>block_size THEN
       wanted := wanted-block_size;
       CONTINUE;
     END IF;
     need := need-1;
   END IF;
   parts := array_append(parts,pos-last_pos);
   last_pos := pos;
 END LOOP;
 IF need<>0 OR wanted<>1 OR cardinality(parts)<>k-1 THEN
   RAISE EXCEPTION 'துண்டுப் பகிர்வின் தரவரிசையைக் கண்டறிய இயலவில்லை';
 END IF;
 parts := array_append(parts,g-last_pos);
 RETURN NEXT;
END;
$fn$;

-- பழைய வழியில் 47 பெயர்களும் ஒவ்வொரு நிலையிலும் மீண்டும் கிடைக்கின்றன.
CREATE FUNCTION stage54.month_name_candidate(k integer,q numeric)
RETURNS integer[] LANGUAGE plpgsql IMMUTABLE STRICT AS $fn$
DECLARE
 digits numeric := q-1;
 candidate integer[] := ARRAY[]::integer[];
BEGIN
 IF k NOT BETWEEN 1 AND 47 OR q<1 OR q<>trunc(q)
    OR q>div(factorial(47),factorial(47-k)) THEN RETURN NULL; END IF;
 FOR pos IN 1..k LOOP
   candidate := array_append(candidate,1+mod(digits,47)::integer);
   digits := div(digits,47);
 END LOOP;
 RETURN candidate;
END;
$fn$;

-- இடைக்கால அமைப்பிற்கும் நினைவகத்திலிருந்து பெற்ற பிரதிக்கும் ஒரே சோதனை.
CREATE FUNCTION stage54.valid_structure(
 y pastafari_sql_tamil.year_rec,gates numeric[],c numeric,
 st pastafari_sql_tamil.year_structure
) RETURNS boolean LANGUAGE plpgsql IMMUTABLE STRICT AS $fn$
DECLARE
 g integer := cardinality(gates)-1;
 d integer := cardinality((st).month_weaving);
 k integer := (st).cutlet_count;
 m integer := (st).month_count;
 required integer;
 boundary integer := 0;
 included boolean;
 seen integer[];
 opened integer := 0;
 closed integer := 0;
 idx integer;
 v numeric;
BEGIN
 IF (st).year_data IS DISTINCT FROM y OR g NOT BETWEEN 6 AND 137
    OR array_ndims(gates) IS DISTINCT FROM 1 OR array_lower(gates,1)<>1
    OR d IS NULL OR d NOT BETWEEN 252 AND 5778
    OR k IS NULL OR k NOT BETWEEN 6 AND least(g,17)
    OR m IS NULL OR m NOT BETWEEN (d+122)/123 AND 47
    OR (y).close_gate_index-(y).open_gate_index IS DISTINCT FROM g::numeric
    OR (y).close_gate_day-(y).open_gate_day IS DISTINCT FROM d::numeric
    OR gates[1] IS DISTINCT FROM (y).open_gate_day
    OR gates[g+1] IS DISTINCT FROM (y).close_gate_day
    OR array_dims((st).cutlet_partition) IS DISTINCT FROM format('[1:%s]',k)
    OR array_dims((st).cutlet_name_indices) IS DISTINCT FROM format('[1:%s]',k)
    OR array_dims((st).month_lengths) IS DISTINCT FROM format('[1:%s]',m)
    OR array_dims((st).month_name_indices) IS DISTINCT FROM format('[1:%s]',m)
    OR array_dims((st).month_weaving) IS DISTINCT FROM format('[1:%s]',d)
 THEN RETURN false; END IF;
 FOREACH v IN ARRAY ARRAY[c,(y).year_number,(y).open_gate_index,(y).close_gate_index] || gates LOOP
   IF v IS NULL OR v IN ('Infinity','-Infinity','NaN') OR v<>trunc(v) THEN RETURN false; END IF;
 END LOOP;
 FOR j IN 1..g LOOP
   IF gates[j+1]-gates[j] NOT BETWEEN 42 AND 963 THEN RETURN false; END IF;
 END LOOP;
 required := array_position(gates,c)-1;
 included := required IS NULL OR required=0 OR required=g;
 FOR j IN 1..k LOOP
   idx := (st).cutlet_partition[j];
   IF idx IS NULL OR idx NOT BETWEEN 1 AND g-boundary THEN RETURN false; END IF;
   boundary := boundary+idx;
   IF boundary=required THEN included := true; END IF;
 END LOOP;
 IF boundary<>g OR NOT included
    OR (SELECT count(DISTINCT id) FROM unnest((st).cutlet_name_indices) a(id)
        WHERE id BETWEEN 1 AND 17)<>k
    OR (SELECT count(DISTINCT id) FROM unnest((st).month_name_indices) a(id)
        WHERE id BETWEEN 1 AND 47)<>m
    OR EXISTS(SELECT FROM unnest((st).month_lengths) a(len)
              WHERE len IS NULL OR len NOT BETWEEN 4 AND 123)
 THEN RETURN false; END IF;
 -- ஒவ்வொரு மாதத்தின் முதல், இறுதித் தோற்றங்களையும் எண்ணிக்கையையும்
 -- தனிப்பட்ட இடமிருந்து வலமான நடையில் உறுதிசெய்கிறோம்.
 seen := array_fill(0,ARRAY[m]);
 FOREACH idx IN ARRAY (st).month_weaving LOOP
   IF idx IS NULL OR idx NOT BETWEEN 1 AND m THEN RETURN false; END IF;
   IF seen[idx]=0 THEN
     opened := opened+1;
     IF idx<>opened THEN RETURN false; END IF;
   END IF;
   seen[idx] := seen[idx]+1;
   IF seen[idx]>(st).month_lengths[idx] THEN RETURN false; END IF;
   IF seen[idx]=(st).month_lengths[idx] THEN
     closed := closed+1;
     IF idx<>closed THEN RETURN false; END IF;
   END IF;
 END LOOP;
 RETURN opened=m AND closed=m AND seen=(st).month_lengths;
END;
$fn$;

CREATE FUNCTION stage54.build_structure(
 c numeric,t numeric,y pastafari_sql_tamil.year_rec,gates numeric[]
) RETURNS pastafari_sql_tamil.year_structure LANGUAGE plpgsql VOLATILE STRICT AS $fn$
DECLARE
 pc integer := 0;
 turns integer := 0;
 ghost pastafari_sql_tamil.sauce_result;
 s pastafari_sql_tamil.sauce_result;
 pending pastafari_sql_tamil.year_structure;
 g integer := cardinality(gates)-1;
 d integer;
 k integer;
 r integer;
 m integer;
 total numeric;
 q numeric;
 checked numeric;
 old_parts integer[];
 parts integer[];
 names integer[];
 lengths integer[];
 woven integer[];
 old_months integer[];
 correct_months integer[];
 month_names integer[];
 v numeric;
BEGIN
 LOOP
   turns := turns+1;
   IF turns>16 THEN RAISE EXCEPTION 'ஆண்டு அமைப்பின் நிலைமாற்ற வரம்பு'; END IF;
   CASE pc
   WHEN 0 THEN
     IF g NOT BETWEEN 6 AND 137 OR array_ndims(gates) IS DISTINCT FROM 1
        OR array_lower(gates,1)<>1 THEN RETURN NULL; END IF;
     FOREACH v IN ARRAY ARRAY[c,t,(y).year_number,(y).open_gate_index,(y).close_gate_index,
                              (y).open_gate_day,(y).close_gate_day] || gates LOOP
       IF v IS NULL OR v IN ('NaN','Infinity','-Infinity') OR v<>trunc(v) THEN RETURN NULL; END IF;
     END LOOP;
     IF (y).close_gate_index-(y).open_gate_index<>g
        OR gates[1]<>(y).open_gate_day OR gates[g+1]<>(y).close_gate_day
        OR gates[g+1]-gates[1] NOT BETWEEN 252 AND 5778
        OR t<=gates[1] OR t>gates[g+1] THEN RETURN NULL; END IF;
     FOR j IN 1..g LOOP
       IF gates[j+1]-gates[j] NOT BETWEEN 42 AND 963 THEN RETURN NULL; END IF;
     END LOOP;
     d := (gates[g+1]-gates[1])::integer;
     pc := 10;
   WHEN 10 THEN
     -- பழைய அழைப்பு நடக்கிறது. முதல் நாளில் மட்டும் அந்த முடிவு செல்லும்.
     ghost := stage54.sauceWithScars(c,t);
     IF ghost IS NULL THEN RAISE EXCEPTION 'பழைய கலவை இல்லை'; END IF;
     IF t=gates[1]+1 THEN
       s := ghost;
     ELSE
       s := stage54.sauceWithScars(c,gates[1]+1);
     END IF;
     IF s IS NOT NULL THEN pc := 20; ELSE RAISE EXCEPTION 'முதல் நாள் கலவை இல்லை'; END IF;
   WHEN 20 THEN
     k := 5+stage54.pick(s,2,20,least(g,17)-5)::integer;
     IF k IS NULL OR k NOT BETWEEN 6 AND least(g,17) THEN
       RAISE EXCEPTION 'துண்டு எண்ணிக்கை தவறு';
     END IF;
     r := array_position(gates,c)-1;
     IF r=0 OR r=g THEN r := NULL; END IF;
     pc := 21;
   WHEN 21 THEN
     -- அசல் பகிர்வை முதலில் கணக்கிட்டு, உள் வாயில் இருந்தால் அதற்கு
     -- இடம் ஒதுக்கிய குடும்பத்திலிருந்து மட்டுமே தரவரிசையைத் தேர்கிறோம்.
     total := div(factorial(g-1),factorial(k-1)*factorial(g-k));
     q := stage54.pick(s,2,21,total);
     SELECT a.family_size,a.parts INTO checked,old_parts
     FROM stage54.partition_at(g,k,NULL,q) a;
     IF checked IS DISTINCT FROM total THEN RAISE EXCEPTION 'பழைய பகிர்வு தவறு'; END IF;
     IF r IS NULL THEN
       parts := old_parts;
     ELSE
       total := div(factorial(g-2),factorial(k-2)*factorial(g-k));
       q := stage54.pick(s,2,21,total);
       SELECT a.family_size,a.parts INTO checked,parts
       FROM stage54.partition_at(g,k,r,q) a;
       IF checked IS DISTINCT FROM total THEN RAISE EXCEPTION 'கட்டாயப் பிரிப்பு தவறு'; END IF;
     END IF;
     pc := 22;
   WHEN 22 THEN
     SELECT a.chosen_rank,a.patched INTO q,names FROM stage45_patch.select_names(s,k) a;
     IF names IS NULL OR q IS DISTINCT FROM stage54.pick(s,5,22,div(factorial(17),factorial(17-k)))
     THEN RAISE EXCEPTION 'துண்டுப் பெயர்த் தேர்வு பிழை'; END IF;
     pc := 30;
   WHEN 30 THEN
     q := stage54.pick(s,3,30,48-(d+122)/123);
     m := pastafari_sql_tamil.month_count_by_rank(d,q);
     IF m IS NULL THEN RAISE EXCEPTION 'மாத எண்ணிக்கை தவறு'; END IF;
     pc := 31;
   WHEN 31 THEN
     total := stage47_patch.virtuallegacylist(d,m);
     q := stage54.pick(s,3,31,total);
     lengths := stage47_patch.itemat1(d,m,q);
     IF lengths IS NULL THEN RAISE EXCEPTION 'மாத நீளத் தேர்வு பிழை'; END IF;
     pc := 32;
   WHEN 32 THEN
     SELECT a.cnt,a.q,a.patched INTO total,q,woven
     FROM stage49_patch.weave(lengths,pastafari_sql_tamil.ask_bowl(s,4,32)) a;
     IF woven IS NULL OR q IS DISTINCT FROM stage54.pick(s,4,32,total)
     THEN RAISE EXCEPTION 'மாத நெசவின் தரவரிசை பிழை'; END IF;
     pc := 33;
   WHEN 33 THEN
     total := div(factorial(47),factorial(47-m));
     q := stage54.pick(s,5,33,total);
     old_months := stage54.month_name_candidate(m,q);
     correct_months := pastafari_sql_tamil.month_names_ranked(m,NULL,q);
     IF old_months IS NULL OR correct_months IS NULL THEN
       RAISE EXCEPTION 'மாதப் பெயர்த் தேர்வு பிழை';
     END IF;
     month_names := CASE WHEN old_months=correct_months THEN old_months ELSE correct_months END;
     pc := 40;
   WHEN 40 THEN
     pending := ROW(y,k,parts,names,m,lengths,woven,month_names)::pastafari_sql_tamil.year_structure;
     IF stage54.valid_structure(y,gates,c,pending) IS NOT TRUE THEN
       RAISE EXCEPTION 'முழுமையற்ற ஆண்டு அமைப்பு';
     END IF;
     RETURN pending;
   ELSE
     RAISE EXCEPTION 'அறியாத ஆண்டு அமைப்பு நிலை %',pc;
   END CASE;
 END LOOP;
END;
$fn$;
