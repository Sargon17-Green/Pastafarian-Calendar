"""ஒரே அமர்வின் நினைவகம், பிழை மீட்பு, தனி நிலை மற்றும் காட்சிப் பெயர்களைச் சோதிக்கவும்."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
STAGE = ROOT / 'artifacts/stage-54'
F = -15055671


def check(ok, why):
    if not ok:
        raise ValueError(why)


def once(source, needle, replacement):
    check(source.count(needle) == 1, ('மூல இணைப்பு மாறியது', needle))
    return source.replace(needle, replacement)


def variants():
    # முதன்மை வழியைத் தொடாமல், ஒரே பரிமாற்றத்திற்குள் சோதனைப் பிரதிகள் மட்டும்.
    raw = (STAGE / 'integration/40_calendar.sql').read_text(encoding='utf-8')
    check(raw.count('$run$') == 2, 'இயக்கியின் உடல்')
    body = raw.split('$run$')[1]
    guard = """
DO $guard$
BEGIN
 IF (SELECT prosrc FROM pg_proc
     WHERE oid='stage54.dispatch(numeric,numeric,integer,boolean)'::regprocedure)
    IS DISTINCT FROM $source$""" + body + """$source$ THEN
    RAISE EXCEPTION 'இயக்கியுடன் சோதனைப் பிரதியின் மூலம் பொருந்தவில்லை';
 END IF;
END
$guard$;
"""

    def clone(name, changed):
        return (f'CREATE FUNCTION stage55.{name}(c numeric,t numeric,failures integer,emit_log boolean) '
                'RETURNS stage54.outcome LANGUAGE plpgsql VOLATILE STRICT AS $probe$'
                + changed + '$probe$;\n')

    previous = once(body, "ctx.warnings := ctx.warnings || jsonb_build_array('CACHE_REJECT');",
                    "ctx.warnings := array_append(ctx.warnings,'CACHE_REJECT');")
    import hashlib
    b=raw.replace(body,previous).encode()
    check(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()=='7288bd11c6a3f75c2265479d98395e5175969599','முந்தைய பிழை மூலத்தின் அடையாளம்')
    seeded = once(body, 'checkpoint := ctx;',
                  "ctx.metrics := jsonb_build_object('steps',999,'cache',true,'முன்',123); checkpoint := ctx;")
    order = once(body, "'latch',true,'alias',true,'shadow',true,\n    'virtual',true,'ghost',true,'strict',true",
                 "'strict',true,'ghost',true,'virtual',true,'shadow',true,'alias',true,'latch',true")
    changed = once(body, 'IF copy_state IS DISTINCT FROM pending THEN',
                   'copy_state.cutlet_count := 0; IF copy_state IS DISTINCT FROM pending THEN')
    interrupted = once(body, "ctx.status := 'DONE';",
                       "RAISE EXCEPTION 'எழுதியபின் சோதனைப் பிழை' USING ERRCODE='P5509';")
    check(body.count(':= pastafari_sql_tamil.source_name(') == 2, 'பெயர்த் தீர்வு')
    localized = body.replace(':= pastafari_sql_tamil.source_name(', ":= 'காட்சி ' || pastafari_sql_tamil.source_name(")
    return (guard + clone('previous_dispatch',previous) + clone('seeded', seeded) + clone('shuffled', order) + clone('different_copy', changed)
            + clone('interrupted', interrupted) + clone('localized', localized))


CORE = """
-- அடுத்த எண் பரிமாற்றம் பின்வாங்கினாலும் மாறாது. தற்காலிக நினைவக எழுத்துகளை மட்டும் எண்ணும்.
CREATE TEMP SEQUENCE audit_writes;
CREATE FUNCTION stage55.count_writes() RETURNS trigger LANGUAGE plpgsql AS $fn$
BEGIN
 PERFORM nextval('pg_temp.audit_writes'::regclass);
 RETURN NEW;
END
$fn$;
CREATE FUNCTION stage55.reliability_core() RETURNS jsonb LANGUAGE plpgsql AS $fn$
DECLARE
 f constant numeric := pastafari_sql_tamil.foundation_day();
 t constant numeric := f-18366;
 a stage54.outcome;
 baseline jsonb;
 damaged jsonb;
 report jsonb;
BEGIN
 a := stage54.dispatch(f,t,0,false);
 SELECT entries INTO STRICT baseline FROM pg_temp.sql_tamil_stage54_years;
 IF baseline#>>'{4996,value,cutlet_count}' IS NULL THEN RAISE EXCEPTION 'ஆரம்ப நிலை'; END IF;
 CREATE TRIGGER write_count AFTER INSERT OR UPDATE ON pg_temp.sql_tamil_stage54_years
    FOR EACH ROW EXECUTE FUNCTION stage55.count_writes();
 report := jsonb_build_object('cold',a);
 FOR i IN 0..2 LOOP
   a := stage54.dispatch(f,t,i,true);
   report := report || jsonb_build_object('warm'||i,a);
 END LOOP;
 report := report || jsonb_build_object(
    'quiet',stage54.dispatch(f,t,0,false),
    'seeded',stage55.seeded(f,t,0,true),
    'shuffled',stage55.shuffled(f,t,0,true),
    'localized',stage55.localized(f,t,0,true),
    'public',stage54.calendarDateSpaghetti(f,t));
 BEGIN
   PERFORM stage54.dispatch(f,t,3,true);
   RAISE EXCEPTION 'மூன்றாம் தோல்வி மறைக்கப்பட்டது';
 EXCEPTION WHEN SQLSTATE 'P5401' THEN
   report := report || jsonb_build_object('exhaustion',SQLSTATE);
 END;
 BEGIN
   PERFORM stage55.different_copy(f,t,0,true);
   RAISE EXCEPTION 'வேறுபட்ட பிரதி ஏற்கப்பட்டது';
 EXCEPTION WHEN SQLSTATE 'P0001' THEN
   IF SQLERRM IS DISTINCT FROM 'பிரதி முரண்பாடு' THEN RAISE; END IF;
   report := report || jsonb_build_object('validation',SQLERRM);
 END;
 IF (SELECT is_called FROM pg_temp.audit_writes) IS DISTINCT FROM false OR
    (SELECT entries FROM pg_temp.sql_tamil_stage54_years) IS DISTINCT FROM baseline
 THEN RAISE EXCEPTION 'மீள்பயன்பாட்டில் எழுத்து'; END IF;

 -- அளவு பூச்சியமாக மாறிய பிரதியை ஏற்கவோ தோல்விக்குப் பின் பகுதி விடை தரவோ கூடாது.
 damaged := jsonb_set(baseline,'{4996,value,cutlet_count}','0'::jsonb,false);
 IF damaged=baseline THEN RAISE EXCEPTION 'சேதமடையாத பிரதி'; END IF;
 UPDATE pg_temp.sql_tamil_stage54_years SET entries=damaged WHERE slot;
 BEGIN
   PERFORM stage55.previous_dispatch(f,t,0,true);
   RAISE EXCEPTION 'முந்தைய பிழை மீளவில்லை';
 EXCEPTION WHEN undefined_function THEN
   IF position('array_append(jsonb' in SQLERRM)=0 THEN RAISE; END IF;
   report := report || jsonb_build_object('previous',SQLSTATE);
 END;
 BEGIN
   PERFORM stage55.interrupted(f,t,0,true);
   RAISE EXCEPTION 'எழுத்துக்குப் பின் பிழை இல்லை';
 EXCEPTION WHEN SQLSTATE 'P5509' THEN
   report := report || jsonb_build_object('late_failure',SQLSTATE);
 END;
 IF (SELECT last_value FROM pg_temp.audit_writes) IS DISTINCT FROM 2::bigint OR
    (SELECT entries FROM pg_temp.sql_tamil_stage54_years) IS DISTINCT FROM damaged
 THEN RAISE EXCEPTION 'உட்பரிமாற்றப் பின்வாங்கல் தோல்வி'; END IF;
 a := stage54.dispatch(f,t,1,true);
 IF (SELECT last_value FROM pg_temp.audit_writes) IS DISTINCT FROM 3::bigint OR
    (SELECT entries FROM pg_temp.sql_tamil_stage54_years) IS DISTINCT FROM baseline
 THEN RAISE EXCEPTION 'சரிபார்ப்பிற்கு முன் எழுத்து அல்லது முழுமையற்ற மீட்பு'; END IF;
 RETURN report || jsonb_build_object('rebuilt',a,'writes',(SELECT last_value FROM pg_temp.audit_writes),
     'restored',(SELECT entries FROM pg_temp.sql_tamil_stage54_years)=baseline,
     'after',stage54.dispatch(f,t,0,true));
END
$fn$;
SELECT stage55.reliability_core();
ROLLBACK;
"""

ALTERNATING = """
BEGIN;
CREATE FUNCTION stage55.alternating() RETURNS jsonb LANGUAGE plpgsql AS $fn$
DECLARE
 f constant numeric := pastafari_sql_tamil.foundation_day();
 a stage54.outcome;
 c numeric;
 slot_id integer;
 snapshot jsonb;
 saved jsonb[] := ARRAY[NULL,NULL]::jsonb[];
 report jsonb := '[]'::jsonb;
BEGIN
 FOR j IN 1..4 LOOP
   slot_id := 1+mod(j-1,2);
   c := CASE slot_id WHEN 1 THEN f-1 ELSE f+3 END;
   a := stage54.dispatch(c,c,0,j>2);
   SELECT entries INTO STRICT snapshot FROM pg_temp.sql_tamil_stage54_years;
   IF a.reused OR (snapshot#>'{5000,calculationDayFingerprint}') IS DISTINCT FROM to_jsonb(c)
   THEN RAISE EXCEPTION 'அயல் நாளின் ஆண்டு'; END IF;
   IF j<=2 THEN saved[slot_id] := snapshot;
   ELSIF saved[slot_id] IS DISTINCT FROM snapshot THEN RAISE EXCEPTION 'மாறிய ஆண்டு அமைப்பு'; END IF;
   report := report || jsonb_build_array(a);
 END LOOP;
 IF saved[1]=saved[2] THEN RAISE EXCEPTION 'பிரிக்கப்படாத ஆண்டுகள்'; END IF;
 RETURN report;
END
$fn$;
SELECT stage55.alternating();
ROLLBACK;
"""

NAMES = """
BEGIN;
-- மனிதருக்கான காட்சி வரிசையை மாற்றும்போதும் குறியீட்டின்படி மீளப்பெறும் பெயர் மாறாது.
CREATE FUNCTION stage55.name_order() RETURNS jsonb LANGUAGE plpgsql AS $fn$
DECLARE
 chosen text;
 result jsonb;
BEGIN
 SELECT collname INTO chosen FROM pg_catalog.pg_collation
  WHERE collnamespace='pg_catalog'::regnamespace AND collname IN ('ta-x-icu','ta-IN-x-icu')
    AND collprovider='i' AND collencoding IN (-1,pg_char_to_encoding(current_setting('server_encoding')))
  ORDER BY collname COLLATE "C" LIMIT 1;
 IF chosen IS NULL THEN RAISE EXCEPTION 'தமிழ் ஒப்பீட்டு முறை இல்லை'; END IF;
 EXECUTE format($q$
   WITH presentation AS MATERIALIZED (
     SELECT category,canonical_index AS i,source_text_tamil AS label,
       row_number() OVER(PARTITION BY category ORDER BY source_text_tamil COLLATE pg_catalog.%I,canonical_index) AS shown,
       row_number() OVER(PARTITION BY category ORDER BY source_text_tamil COLLATE "C",canonical_index) AS binary_pos
     FROM pastafari_sql_tamil.source_language_catalog
     ORDER BY shown DESC,category DESC
   )
   SELECT jsonb_agg(jsonb_build_array(category,i,label,shown,binary_pos,
     pastafari_sql_tamil.source_name(category,i),'காட்சி '||label)
     ORDER BY category COLLATE "C",i) FROM presentation
 $q$,chosen) INTO result;
 RETURN jsonb_build_object('collation',chosen,'rows',result);
END
$fn$;
SELECT stage55.name_order();
ROLLBACK;
"""


def run(query, db):
    query(db, 'reliability-names', NAMES, save='reliability-names.jsonl')
    query(db, 'reliability-core', 'BEGIN;\n'+variants()+CORE, save='reliability-core.jsonl')
    query(db, 'reliability-alternating', ALTERNATING, save='reliability-alternating.jsonl')


def verify(read):
    sys.path.insert(0, str(STAGE/'verification'))
    from compare54 import answer, evaluate, names
    from years54 import years
    book = names()
    catalog = json.loads(read('reliability-names.jsonl'))
    check(catalog['collation'] in ('ta-x-icu', 'ta-IN-x-icu'), 'தமிழ் ஒப்பீடு')
    rows = catalog['rows']
    check([(r[0], r[1]) for r in rows] == sorted(book), 'பெயர் அடையாளங்கள்')
    for family, n in [('CUTLET', 17), ('MONTH', 47)]:
        group = [r for r in rows if r[0] == family]
        check([r[1] for r in group] == list(range(1,n+1)), 'குறியீடுகள்')
        check(sorted(r[3] for r in group) == list(range(1,n+1)) and any(r[3]!=r[1] for r in group),
              'காட்சி வரிசை')
        binary = sorted(r[2] for r in group)
        for _, i, label, _, pos, looked, display in group:
            check(label == book[family,i] == looked == binary[pos-1] and display == 'காட்சி '+label, 'காட்சி')

    core = json.loads(read('reliability-core.jsonl'))
    cases = json.loads(read('reliability-alternating.jsonl'))
    check(len(cases) == 4, 'மாறி மாறி அழைத்தல்')
    check(core['previous']=='42883' and core['exhaustion']=='P5401' and core['validation']=='பிரதி முரண்பாடு' and core['late_failure']=='P5509'
          and core['writes']==3 and core['restored'] is True, 'தோல்வி மீட்பு')
    flags = dict.fromkeys(('latch','alias','shadow','virtual','ghost','strict'),True)

    def inspect(entry, c, t, wanted, hit, logging, failures=0, warned=False):
        ctx = entry['ctx']
        check(entry['answer']==wanted and entry['reused'] is hit and entry['attempts']==failures+1, 'விடை அல்லது முயற்சி')
        check(ctx['calculation_day']==c and ctx['target_day']==t and ctx['mode']=='AUTHORITATIVE_SPAGHETTI'
              and ctx['diagnostics']==flags and ctx['recovery_depth']==failures and ctx['status']=='DONE'
              and ctx['retry_budget']==2 and ctx['metrics']['cache'] is hit and 'முன்' not in ctx['metrics']
              and ctx['warnings']==(['CACHE_REJECT'] if warned else []), 'தொடக்க நிலை அல்லது பாதுகாப்பு')
        steps = [10,20]+([] if hit else [30])+[40,50,60,70,80]
        logs = [dict(pc=j,attempt=failures+1) for j in steps] if logging else []
        check(ctx['branch_trace']==['BOOTSTRAP_ENTER','BOOTSTRAP_VALIDATE']+['H'+str(j) for j in steps]
              and ctx['logs']==logs, 'பதிவு அல்லது பின்வாங்கல்')

    golden = next((ROOT/'sql/test').glob('151_*.jsonl'))
    rec, = [row for row in map(json.loads,golden.read_text(encoding='utf-8').splitlines())
            if (row['calculation_day'],row['target_day'])==(F,F-18366)]
    want = rec['expected']
    check(core['public']==want, 'முதன்மை விடை')
    inspect(core['cold'],F,F-18366,want,False,False)
    for i in range(3):
        inspect(core['warm'+str(i)],F,F-18366,want,True,True,i)
    for key in ('seeded','shuffled','after','quiet','localized'):
        target = {k:('காட்சி '+v if key=='localized' and k.endswith('_name') else v) for k,v in want.items()}
        inspect(core[key],F,F-18366,target,True,key!='quiet')
    inspect(core['rebuilt'],F,F-18366,want,False,True,1,True)
    for index,c in enumerate([F-1,F+3]):
        bounds = years(c,5000,5000)[0][5000]['gates']
        shape = evaluate(c,5000,bounds)[0]
        expected = answer(c,5000,bounds,shape,book)
        for j in (index,index+2):
            inspect(cases[j],c,c,expected,False,j>=2)
    return dict(previous=core['previous'],answers=15,retries=[0,1,2],exhaustion='P5401',interleaved=4,
                restored=True,names=len(rows),collation=catalog['collation'],guarded_writes=core['writes'])
