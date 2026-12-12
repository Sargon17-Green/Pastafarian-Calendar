-- கட்டம் 54. ஒவ்வொரு அழைப்பிற்கும் தனி நிலை. உறுதி செய்த ஆண்டுகள் மட்டும்
-- அதே அமர்வில் அடுத்த அழைப்புக்குக் கிடைக்கும். மூல அட்டவணையில் எழுதுவதில்லை.
CREATE TYPE stage54.outcome AS (
 answer pastafari_sql_tamil.calendar_result_text,
 ctx pastafari_sql_tamil.monster_context,
 reused boolean,attempts integer
);

CREATE FUNCTION stage54.dispatch(c numeric,t numeric,failures integer,emit_log boolean)
RETURNS stage54.outcome LANGUAGE plpgsql VOLATILE STRICT AS $run$
DECLARE
 ctx pastafari_sql_tamil.monster_context;
 checkpoint pastafari_sql_tamil.monster_context;
 pc integer := 0;
 attempts integer := 0;
 path record;
 y pastafari_sql_tamil.year_rec;
 gates numeric[];
 committed jsonb;
 staged jsonb;
 hit jsonb;
 reused boolean := false;
 pending pastafari_sql_tamil.year_structure;
 copy_state pastafari_sql_tamil.year_structure;
 choice pastafari_sql_tamil.calendar_result_text;
 guessed numeric;
 pos integer;
 month_id integer;
 month_day integer;
 part_day numeric;
 part_name text;
 month_name text;
 part_index integer;
 left_gate integer;
 right_gate integer;
 seen integer;
BEGIN
 IF c IN ('NaN','Infinity','-Infinity') OR t IN ('NaN','Infinity','-Infinity')
    OR c<>trunc(c) OR t<>trunc(t) OR failures NOT BETWEEN 0 AND 3 THEN
    RAISE EXCEPTION 'தவறான நாள் அல்லது மீட்பு எண்' USING ERRCODE='22023';
 END IF;
 ctx := pastafari_sql_tamil.base_dispatch(pastafari_sql_tamil.new_monster_context(c,t));
 IF ctx.status IS DISTINCT FROM 'READY' THEN RAISE EXCEPTION 'தொடக்க நிலை'; END IF;
 ctx.retry_budget := 2;
 -- உறுதியான ஒரே அழைப்பு முறை. அளவீடுகள் கட்டுப்பாட்டு உள்ளீடுகளல்ல.
 ctx.diagnostics := jsonb_build_object('latch',true,'alias',true,'shadow',true,
    'virtual',true,'ghost',true,'strict',true);
 IF to_regclass('pg_temp.sql_tamil_stage54_years') IS NULL THEN
    CREATE TEMP TABLE sql_tamil_stage54_years (
       slot boolean PRIMARY KEY CHECK(slot), entries jsonb NOT NULL
    ) ON COMMIT PRESERVE ROWS;
 END IF;
 SELECT entries INTO committed FROM pg_temp.sql_tamil_stage54_years WHERE slot;
 committed := coalesce(committed,'{}'::jsonb);
 checkpoint := ctx;
 <<attempt_loop>>
 LOOP
   attempts := attempts+1;
   ctx := checkpoint;
   ctx.recovery_depth := attempts-1;
   pc := 10;
   choice := NULL;
   pending := NULL;
   staged := NULL;
   hit := NULL;
   reused := false;
   BEGIN
     <<dispatcher>>
     LOOP
       ctx.sub_phase := pc;
       ctx.previous_handler := ctx.current_handler;
       ctx.current_handler := 'H'||pc;
       ctx.branch_trace := array_append(ctx.branch_trace,ctx.current_handler);
       IF emit_log THEN
         ctx.logs := ctx.logs || jsonb_build_array(jsonb_build_object('pc',pc,'attempt',attempts));
       END IF;
       CASE pc
       WHEN 10 THEN
         ctx.phase := 'YEAR';
         SELECT * INTO STRICT path FROM stage54.locate(c,t);
         y := path.yr;
         gates := path.gates;
         IF y IS NULL OR t<=y.open_gate_day OR t>y.close_gate_day
            OR cardinality(gates) IS DISTINCT FROM (y.close_gate_index-y.open_gate_index+1)::integer
            OR gates[1] IS DISTINCT FROM y.open_gate_day
            OR gates[cardinality(gates)] IS DISTINCT FROM y.close_gate_day
         THEN RAISE EXCEPTION 'ஆண்டு எல்லை முரண்பாடு'; END IF;
         ctx.metrics := jsonb_build_object('steps',path.steps,'ignored',path.ignored);
         pc := 20;
       WHEN 20 THEN
         ctx.phase := 'CACHE';
         hit := stage39_patch.get_entry(committed,y,c);
         IF hit IS NOT NULL THEN
           pending := jsonb_populate_record(NULL::pastafari_sql_tamil.year_structure,hit);
           IF stage54.valid_structure(y,gates,c,pending) IS TRUE THEN
             reused := true;
             pc := 40;
           ELSE
             pending := NULL;
             ctx.warnings := ctx.warnings || jsonb_build_array('CACHE_REJECT');
             pc := 30;
           END IF;
         ELSE
           pc := 30;
         END IF;
       WHEN 30 THEN
         ctx.phase := 'BUILD';
         pending := stage54.build_structure(c,t,y,gates);
         pc := 40;
       WHEN 40 THEN
         ctx.phase := 'VALIDATE';
         IF stage54.valid_structure(y,gates,c,pending) IS NOT TRUE
           OR pending.year_data IS DISTINCT FROM y THEN
             RAISE EXCEPTION 'ஆண்டு அமைப்பு செல்லாது';
         END IF;
         copy_state := jsonb_populate_record(NULL::pastafari_sql_tamil.year_structure,to_jsonb(pending));
         IF copy_state IS DISTINCT FROM pending THEN RAISE EXCEPTION 'பிரதி முரண்பாடு'; END IF;
         IF attempts<=failures THEN RAISE EXCEPTION 'மீட்பு சோதனை' USING ERRCODE='P5401'; END IF;
         staged := stage38_legacy.put_entry(committed,y,c,to_jsonb(pending));
         IF stage39_patch.get_entry(staged,y,c) IS DISTINCT FROM to_jsonb(pending)
         THEN RAISE EXCEPTION 'மறுவாசிப்பு முரண்பாடு'; END IF;
         pc := 50;
       WHEN 50 THEN
         ctx.phase := 'CUTLET';
         left_gate := 1;
         part_index := 0;
         seen := 0;
         FOR j IN 1..pending.cutlet_count LOOP
           right_gate := left_gate+pending.cutlet_partition[j];
           IF gates[left_gate]<t AND t<=gates[right_gate] THEN
             part_index := j;
             part_day := t-gates[left_gate];
             seen := seen+1;
           END IF;
           left_gate := right_gate;
         END LOOP;
         IF seen<>1 OR left_gate<>cardinality(gates) THEN RAISE EXCEPTION 'துண்டு எல்லை'; END IF;
         part_name := pastafari_sql_tamil.source_name('CUTLET',pending.cutlet_name_indices[part_index]);
         pc := 60;
       WHEN 60 THEN
         ctx.phase := 'MONTH';
         pos := (t-y.open_gate_day)::integer;
         month_id := pending.month_weaving[pos];
         SELECT x.guess,x.patched INTO STRICT guessed,month_day
           FROM stage51_patch.resolve_day(y.open_gate_day+1,t,pending.month_weaving) x;
         IF guessed<>pos OR month_day NOT BETWEEN 1 AND pending.month_lengths[month_id] OR
            month_day IS DISTINCT FROM (SELECT count(*)::integer FROM unnest(pending.month_weaving)
                 WITH ORDINALITY z(m,p) WHERE p<=pos AND m=month_id)
         THEN RAISE EXCEPTION 'மாத நாள் முரண்பாடு'; END IF;
         month_name := pastafari_sql_tamil.source_name('MONTH',pending.month_name_indices[month_id]);
         ctx.metrics := ctx.metrics || jsonb_build_object('old',guessed,'month',month_id,'cache',reused);
         pc := 70;
       WHEN 70 THEN
         ctx.phase := 'COMMIT';
         choice := ROW(y.year_number,part_name,part_day,month_name,month_day)::pastafari_sql_tamil.calendar_result_text;
         IF choice IS NOT NULL AND part_day>=1 AND month_day>=1 THEN
           IF NOT reused THEN
             INSERT INTO pg_temp.sql_tamil_stage54_years(slot,entries) VALUES(true,staged)
             ON CONFLICT(slot) DO UPDATE SET entries=excluded.entries;
           END IF;
           ctx.status := 'DONE';
           pc := 80;
         ELSE
           RAISE EXCEPTION 'ஐந்து முழுப் புலங்கள் தேவை';
         END IF;
       WHEN 80 THEN
         RETURN ROW(choice,ctx,reused,attempts)::stage54.outcome;
       ELSE RAISE EXCEPTION 'அறியாத செயல்நிலை';
       END CASE;
     END LOOP dispatcher;
   EXCEPTION WHEN SQLSTATE 'P5401' OR serialization_failure OR deadlock_detected THEN
     -- உட்பரிமாற்றம் தானாகப் பின்வாங்கும். கணக்கின் இடைக்கால மதிப்புகள் கைவிடப்படும்.
     pending := NULL;
     staged := NULL;
     IF attempts>checkpoint.retry_budget THEN RAISE; END IF;
     CONTINUE attempt_loop;
   END;
 END LOOP attempt_loop;
END
$run$;

CREATE FUNCTION stage54.calendarDateSpaghetti(c numeric,t numeric)
RETURNS pastafari_sql_tamil.calendar_result_text LANGUAGE plpgsql VOLATILE STRICT AS $fn$
DECLARE
 resolved stage54.outcome;
BEGIN
 resolved := stage54.dispatch(c,t,0,true);
 RETURN resolved.answer;
END
$fn$;
