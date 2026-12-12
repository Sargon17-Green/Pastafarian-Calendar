"""கட்டம் 55. மாற்றாத ஆண்டு நடை மற்றும் அதன் இடைநிலைகளுக்கான தனிப்பிரதி."""
import json
import runpy
from functools import lru_cache
from pathlib import Path

_Y = runpy.run_path(str(Path(__file__).resolve().parents[2] / 'stage-54/verification/years54.py'))
F = _Y['F']
SRC_SHA = '086f1ef1da6204158e1d2aa697a4fa4e8b1da3ca86621ee2e312cff8c6302288'


def check(ok, problem):
    if not ok:
        raise ValueError(problem)


@lru_cache(maxsize=3)
def reference(c):
    trace = {}
    data, _ = _Y['years'](c, trace=trace)
    return data, trace


def targets():
    # வெளிப்புறத் தனிக் கணக்கிலிருந்து அனுப்புவது தேடலுக்குரிய இரு நாட்கள் மட்டுமே.
    for c in (F-1, F, F+1):
        data, _ = reference(c)
        anchor = data[5000]['gates']
        first = anchor[0]+1
        days = {c, *anchor, *(data[n]['gates'][0]+1 for n in range(4996, 5005))}
        days.add(data[5001]['gates'][-1])
        days.update(first+x for x in (-366, -365, -364, 364, 365, 366))
        for t in sorted(days):
            yield c, t


def windows():
    # ஆறு இடைவெளிகளில் 5778க்கு மேல் இயலாது. நீண்ட எல்லைக்கு ஏழு தேவை.
    for length in (252, 5777, 5778, 5779, 5780, 5781, 5782):
        k = 6 if length == 252 else 7
        days = [i*length//k for i in range(k+1)]
        check(all(42 <= y-x <= 963 for x, y in zip(days, days[1:])), days)
        yield length, 1, days
    # பின்னோக்கிச் சேர்த்த சமநீள வேட்பாளர்கள் தொடக்க நாள் வரிசையில் மாற வேண்டும்.
    yield 5500, 2501, list(range(0, 5501, 500))


def run(query, db):
    sql = r"""
BEGIN;
DO $install$
DECLARE
 src text;
 copied text;
 portion text;
 marker constant text := 'IF steps=0 THEN';
 first_part constant text := 'WITH points AS MATERIALIZED (';
 after_part constant text := 'n := cardinality(openings);';
 into_part constant text := 'INTO openings,closings FROM adjusted;';
 needle text;
BEGIN
 SELECT prosrc INTO STRICT src FROM pg_proc WHERE oid='stage54.locate(numeric,numeric)'::regprocedure;
 IF encode(sha256(convert_to(src,'UTF8')),'hex') IS DISTINCT FROM '__SHA__' THEN
   RAISE EXCEPTION 'ஆண்டு நடை மூலம் மாறியுள்ளது';
 END IF;
 FOREACH needle IN ARRAY ARRAY[marker,first_part,after_part,into_part] LOOP
   IF length(src)-length(replace(src,needle,''))<>length(needle) THEN
     RAISE EXCEPTION 'ஆண்டு நடை செருகுமிடம் மாறியது %',needle;
   END IF;
 END LOOP;

 -- தேர்வு முடிந்த பின்பே தடம் சேர்கிறது. முடிவு, நகர்வு, வடிகட்டி மாறுவதில்லை.
 copied := replace(src,marker,$observe$
   route55 := coalesce(route55,'[]'::jsonb) || jsonb_build_array(jsonb_build_object(
     'year',year_no,'oi',oi,'ci',ci,'gates',gates,'rank',q,'centre',centre,
     'direction',direction,'candidates',
       (SELECT jsonb_agg(jsonb_build_array(openings[z],closings[z]) ORDER BY z)
        FROM generate_series(1,n) AS pair55(z))));
   IF steps=0 THEN
 $observe$);
 EXECUTE format('CREATE FUNCTION stage55.locate_trace(c numeric,t numeric)
   RETURNS TABLE(yr pastafari_sql_tamil.year_rec,gates numeric[],steps integer,
                 ignored numeric,route55 jsonb)
   LANGUAGE plpgsql VOLATILE STRICT AS %L',copied);

 -- முதன்மைச் செயலின் அதே வேட்பாளர் வினவல். வடிகட்டும் முன் பட்டியலும்
 -- நீளத்தின்படி நிலையாக வரிசைப்படுத்திய இடங்களும் கூடுதலாகப் பதிவாகின்றன.
 portion := substr(src,strpos(src,first_part),strpos(src,after_part)-strpos(src,first_part));
 portion := replace(portion,into_part,$inspect$
    ,(SELECT jsonb_agg(jsonb_build_array(left_idx,right_idx) ORDER BY insertion) FROM original)
    ,(SELECT jsonb_agg(jsonb_build_array(left_idx,right_idx) ORDER BY old_pos) FROM stable_order)
    INTO openings,closings,raw55,stable55 FROM adjusted;
 $inspect$);
 copied := $head$
 DECLARE
   lo integer := 0;
   hi integer := cardinality(window_days)-1;
   direction integer := 0;
   pivot_idx integer := 0;
   openings integer[];
   closings integer[];
   raw55 jsonb;
   stable55 jsonb;
 BEGIN
 $head$ || portion || $tail$
   RETURN jsonb_build_object('days',window_days,'c',c,
     'original',coalesce(raw55,'[]'::jsonb),'stable',coalesce(stable55,'[]'::jsonb),
     'final',coalesce((SELECT jsonb_agg(jsonb_build_array(openings[z],closings[z]) ORDER BY z)
            FROM generate_subscripts(openings,1) AS pair55(z)),'[]'::jsonb));
 END;
 $tail$;
 EXECUTE format('CREATE FUNCTION stage55.candidate_window(c numeric,window_days numeric[])
    RETURNS jsonb LANGUAGE plpgsql VOLATILE STRICT AS %L',copied);
END;
$install$;
WITH inputs(c,t) AS (VALUES __TARGETS__)
SELECT jsonb_build_object('c',v.c,'t',v.t,'actual',to_jsonb(a),
                          'copy',to_jsonb(b)-'route55','trace',b.route55)
FROM inputs AS v
CROSS JOIN LATERAL stage54.locate(v.c,v.t) AS a
CROSS JOIN LATERAL stage55.locate_trace(v.c,v.t) AS b ORDER BY v.c,v.t;
WITH inputs(span,c,days) AS (VALUES __WINDOWS__)
SELECT jsonb_build_object('span',span,'window',stage55.candidate_window(c,days))
FROM inputs ORDER BY span;
ROLLBACK;
"""
    day_pairs = ','.join(f'({c},{t})' for c, t in targets())
    synthetic = ','.join(f'({span},{c},ARRAY{days}::numeric[])' for span, c, days in windows())
    sql = sql.replace('__SHA__', SRC_SHA).replace('__TARGETS__', day_pairs).replace('__WINDOWS__', synthetic)
    query(db, 'year-trace', sql, save='year-trace.jsonl')


def reference_record(c, t):
    data, trace = reference(c)
    matches = [n for n, r in data.items() if r['gates'][0] < t <= r['gates'][-1]]
    check(len(matches) == 1, ('ஆண்டின் எல்லை', c, t, matches))
    goal = matches[0]
    r = data[goal]
    yr = dict(year_number=goal, open_gate_index=r['oi'], close_gate_index=r['ci'],
              open_gate_day=r['gates'][0], close_gate_day=r['gates'][-1])
    # கீழ்நோக்கிய முழு வகுத்தல் எதிர்மறை மீதியிலும் அவசியம்.
    guess = 5000 + (t-data[5000]['gates'][0]-1)//365
    answer = dict(yr=yr, gates=r['gates'], steps=abs(goal-5000), ignored=guess)
    direction = -1 if goal < 5000 else 1
    path = []
    for n in range(5000, goal+direction, direction):
        centre = c if n == 5000 else data[n-direction]['gates'][0 if direction < 0 else -1]
        path.append(dict(year=n, centre=centre, direction=0 if n == 5000 else direction,
                         **data[n], **trace[n]))
    return dict(c=c, t=t, actual=answer, copy=answer, trace=path)


def reference_window(span, c, days):
    raw = [[i, j] for i in reversed(range(len(days))) for j in reversed(range(i+6, len(days)))
           if days[i] < c <= days[j] and 252 <= days[j]-days[i] <= 5781]
    kept = [pair for pair in raw if days[pair[1]]-days[pair[0]] <= 5778]
    stable = sorted(kept, key=lambda pair: days[pair[1]]-days[pair[0]])
    final = sorted(kept, key=lambda pair: (days[pair[1]]-days[pair[0]], days[pair[0]]))
    whole = [0, len(days)-1]
    check((whole in raw) == (span <= 5781) and (whole in final) == (span <= 5778), span)
    if span == 5500:
        check(stable != final, 'சமநீளச் சோதனை வேறுபட வேண்டும்')
    return dict(span=span, window=dict(days=days, c=c, original=raw, stable=stable, final=final))


def unique(pairs):
    obj = dict(pairs)
    check(len(obj) == len(pairs), 'நகல் புலம்')
    return obj


def noninteger(token):
    raise ValueError(('முழு எண் அல்ல', token))


def verify(read):
    expected = [reference_record(c, t) for c, t in targets()]
    probes = sorted((reference_window(*item) for item in windows()), key=lambda r: r['span'])
    lines = read('year-trace.jsonl').splitlines()
    check(len(lines) == len(expected)+len(probes), ('தடங்களின் எண்ணிக்கை', len(lines)))
    years_seen = set()
    choices = pairs = 0
    for line, want in zip(lines, expected+probes):
        got = json.loads(line, object_pairs_hook=unique, parse_float=noninteger, parse_constant=noninteger)
        # பூலியன் மதிப்பும் முழு எண்ணும் சமமாகக் கருதப்படாமல் வகைக்கும் ஒப்பீடு.
        check(json.dumps(got, sort_keys=True) == json.dumps(want, sort_keys=True),
              ('ஆண்டுத் தட வேறுபாடு', want.get('c'), want.get('t'), want.get('span')))
        for stage in got.get('trace', []):
            years_seen.add((got['c'], stage['year']))
            choices += 1
            pairs += len(stage['candidates'])
    check(len(years_seen) == 27, 'மூன்று கணக்கீட்டு நாட்களிலும் ஒன்பது ஆண்டுகள் தேவை')
    return dict(cases=len(expected), distinct_years=len(years_seen), choices=choices,
                candidate_pairs=pairs, synthetic_windows=len(probes), differences=0)
