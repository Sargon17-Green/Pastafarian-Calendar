-- சோதனை முடிவுகள் மட்டும். ஒப்பீட்டு விடை தரவுத்தளத்தில் ஏற்றப்படாது.
CREATE UNLOGGED TABLE stage54.measured (
 case_id text PRIMARY KEY, calculation_day numeric NOT NULL, target_day numeric NOT NULL,
 answer pastafari_sql_tamil.calendar_result_text NOT NULL
);
CREATE FUNCTION stage54.exercise(tag text,c numeric,t numeric,failures integer,warm boolean)
RETURNS jsonb LANGUAGE plpgsql VOLATILE STRICT AS $fn$
DECLARE
 v stage54.outcome;
 saved jsonb;
BEGIN
 IF warm THEN
    PERFORM stage54.calendarDateSpaghetti(c,t);
    SELECT entries INTO STRICT saved FROM pg_temp.sql_tamil_stage54_years;
 END IF;
 v := stage54.dispatch(c,t,failures,false);
 IF v.reused IS DISTINCT FROM warm OR v.attempts IS DISTINCT FROM failures+1
    OR (v.ctx).status IS DISTINCT FROM 'DONE'
    OR (v.ctx).logs IS DISTINCT FROM '[]'::jsonb
    OR (v.ctx).recovery_depth IS DISTINCT FROM failures
    OR (v.ctx).sub_phase IS DISTINCT FROM 80 THEN
   RAISE EXCEPTION 'கட்டுப்பாட்டு வழித்தடம் %',tag;
 END IF;
 IF warm AND (SELECT entries FROM pg_temp.sql_tamil_stage54_years) IS DISTINCT FROM saved
 THEN RAISE EXCEPTION 'நினைவகம் மாறியது'; END IF;
 INSERT INTO stage54.measured VALUES(tag,c,t,v.answer);
 RETURN jsonb_build_object('case',tag,'attempts',v.attempts,'hit',v.reused,
                           'trace',(v.ctx).branch_trace,'metrics',(v.ctx).metrics);
END;
$fn$;
