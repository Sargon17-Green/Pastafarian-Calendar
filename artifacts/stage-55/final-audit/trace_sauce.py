"""கட்டம் 55. உறைந்த முதன்மைச் சாற்றின் இடைநிலைகளுக்கான தனிக் கணக்கு."""
from itertools import permutations
import json

F = -15055671
M = (1 << 127) - 1
SEEDS = ((F, F), (F-1, F-1), (F+1, F+1), (F-3, F+2), (F+2, F-3))
ORDERS = tuple(permutations(range(1, 7)))
WEIGHTS = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47)


def run(query, db):
    # பிரதிகள் அனைத்தும் ஒரே தனிப் பரிமாற்றத்தில் மறையும். சாற்றைத்
    # தரும் மூலத்தின் ஒவ்வொரு செருகுமிடமும் தனித்தது என்பதை முதலில் உறுதிசெய்.
    sql = r"""
BEGIN;
DO $install$
DECLARE
 src text;
 probe text;
 needle text;
 arm text;
 fault text;
 tail constant text := 'RETURN ROW(bowls,latch)::pastafari_sql_tamil.sauce_result;';
BEGIN
 SELECT prosrc INTO STRICT src FROM pg_proc
 WHERE oid='stage54.sauceWithScars(numeric,numeric)'::regprocedure;
 FOREACH needle IN ARRAY ARRAY['DECLARE','WHEN 50 THEN','bowls := pending;',
                                'recovered := pending;',tail] LOOP
   IF length(src)-length(replace(src,needle,''))<>length(needle) THEN
     RAISE EXCEPTION 'சாறு மூலத்தின் செருகுமிடம் மாறியது %',needle;
   END IF;
 END LOOP;
 src := replace(src,'DECLARE',$vars$DECLARE
   events55 jsonb[] := ARRAY[]::jsonb[];
   repair55 jsonb[] := ARRAY[]::jsonb[];
 $vars$);
 src := replace(src,'bowls := pending;',$event$
   events55 := array_append(events55,jsonb_build_array(i,stir,x,seq,frozen,pending,
                  CASE WHEN stir=0 THEN pours END,latch));
   IF recovered IS NOT NULL THEN
     repair55 := array_append(repair55,jsonb_build_array(i,stir,recovered));
   END IF;
   bowls := pending;
 $event$);
 src := replace(src,tail,$result$
   RETURN jsonb_build_object('stones',book,'hidden',hidden,'drops',drops,
      'events',events55,'repairs',repair55,'depth',ctx.recovery_depth,
      'final',ROW(bowls,latch)::pastafari_sql_tamil.sauce_result);
 $result$);
 FOREACH arm IN ARRAY ARRAY['normal','drop','stir','bad_drop','bad_stir'] LOOP
   probe := src;
   IF arm<>'normal' THEN
     -- முதல் துளி அல்லது இறுதிக் கலக்கம். முதலாவது ஒப்புதலை மட்டும் மறுக்கச் செய்.
     fault := CASE WHEN arm IN ('drop','bad_drop') THEN 'i=1 AND stir=0'
                   ELSE 'i=46 AND stir=12' END;
     probe := replace(probe,'WHEN 50 THEN','WHEN 50 THEN IF recovered IS NULL AND '
                      ||fault||' THEN pending[1] := 0; END IF;');
     IF arm IN ('bad_drop','bad_stir') THEN
       -- மீட்பு வரம்பு சரியாக இருந்தாலும் ஒரு கிண்ணம் மட்டும் வேறானால் பிழை வேண்டும்.
       probe := replace(probe,'recovered := pending;',
                'recovered := pending; recovered[1] := 1+mod(recovered[1],m);');
     END IF;
   END IF;
   EXECUTE format('CREATE FUNCTION stage55.%I(c numeric,t numeric)
     RETURNS jsonb LANGUAGE plpgsql VOLATILE STRICT AS %L','sauce55_'||arm,probe);
 END LOOP;
END
$install$;

CREATE FUNCTION stage55.sauce55_reject(c numeric,t numeric)
RETURNS jsonb LANGUAGE plpgsql VOLATILE STRICT AS $guard$
DECLARE
 reason text;
 rejected jsonb := '[]'::jsonb;
BEGIN
 FOR j IN 1..2 LOOP
   reason := CASE WHEN j=1 THEN '1, கலக்கம் 0' ELSE '46, கலக்கம் 12' END;
   BEGIN
     IF j=1 THEN PERFORM stage55.sauce55_bad_drop(c,t);
     ELSE PERFORM stage55.sauce55_bad_stir(c,t); END IF;
     RAISE EXCEPTION 'மாறிய மீட்பு ஏற்கப்பட்டது';
   EXCEPTION WHEN raise_exception THEN
     IF SQLERRM IS DISTINCT FROM
       ('மீட்ட கிண்ணங்கள் முதன்மை மீள்கணக்கீட்டுடன் பொருந்தவில்லை. துளி '||reason)
     THEN RAISE; END IF;
     rejected := rejected||jsonb_build_array(SQLERRM);
   END;
 END LOOP;
 RETURN rejected;
END
$guard$;

WITH inputs(id,c,t) AS (VALUES __SEEDS__),
measured AS MATERIALIZED (
 SELECT id,c,t,stage54.sauceWithScars(c,t) AS actual,
        stage55.sauce55_normal(c,t) AS observed FROM inputs
)
SELECT jsonb_build_object('id',id,'c',c,'t',t,'actual',actual,'trace',observed,
       'replay',CASE WHEN id=1 THEN jsonb_build_array(
          stage55.sauce55_drop(c,t),stage55.sauce55_stir(c,t)) ELSE '[]'::jsonb END,
       'rejected',CASE WHEN id=1 THEN stage55.sauce55_reject(c,t) ELSE '[]'::jsonb END)
FROM measured ORDER BY id;
ROLLBACK;
"""
    inputs = ','.join(f'({i},{c},{t})' for i, (c, t) in enumerate(SEEDS, 1))
    sql = sql.replace('__SEEDS__', inputs)
    query(db, 'sauce-events', sql, save='sauce-events.jsonl')


def save(x):
    return x % M or M


def independent(c, t):
    # நாட்களை அடித்தளத்தின் இருபுறமும் முறையே இரட்டை, ஒற்றை எண்களாக எண்ணுக.
    def day(x):
        return 2*(F-x) if x < F else 2*(x-F)+1

    a, b = day(c), day(t)
    d, w, r = abs(c-t)+1, a+b, 2+(t > c)-(c > t)
    bowls = [save((a+b*j+d+w+r+p*p)**2+j)
             for j, p in enumerate((17, 19, 23, 29, 31, 37), 1)]
    stones = [[17, 29, 43, 71, 101]]
    for i in range(2, 47):
        u, v, h, z, e = stones[-1]
        stones.append([save(u*u+3*v+i), save(v*v+5*h+u), save(h*h+7*z+v),
                       save(z*z+11*e+h), save(e*e+13*u+z)])

    # மறைத் துளிகளை அவற்றின் இயல்பான குறியீட்டில் உருவாக்குகிறோம்.
    drops = {}
    for i, row in enumerate(stones[:7], 1):
        x = save(a+(2*i+1)*b+(3*i+1)*d+(4*i+2)*w+4*(i+1)*r+sum(row))
        for j in range(7):
            x = save(x**2+3*x+row[j % 5]+j+1)
        drops[1-i] = x

    # பழைய ஆறு கிண்ணங்களின் எண்களிலிருந்து மட்டும் அடுத்த ஆறையும் உருவாக்குக.
    events = []
    latch = None
    for step in range(1, 59):
        i, stir = min(step, 46), max(0, step-46)
        if not stir:
            row = stones[i-1]
            last = [drops[i-k] for k in (1, 3, 7)]
            x = save(sum(p*q for p, q in zip(row, (a, b, d, w, r))) +
                     last[0]+3*last[1]+5*last[2]+i)
            for j in range(11):
                x = save(x*x+row[j % 5]+sum(p*q for p, q in
                         zip(WEIGHTS[j:j+4], [x]+last)))
            drops[i] = x
        else:
            x = save(sum(bowls)+149*stir)
        order = list(ORDERS[(x-1) % 720])
        arranged = [bowls[k-1] for k in order]
        fresh = [0]*6
        if not stir:
            pours = [save(x*x+row[j]*arranged[j]+(3+2*j)*i) for j in range(3)]+[0]*3
        else:
            pours = None
        for j, k in enumerate(order):
            before, after = arranged[j-1], arranged[(j+1) % 6]
            if stir:
                mix = arranged[j]+3*before+5*after+x+stir+(j+1)**2
                fresh[k-1] = save(mix*mix+7*before*after)
            else:
                mix = arranged[j]+2*before+3*after+pours[j]+x+row[j % 5]
                fresh[k-1] = save(mix*mix+5*before*after+i*(j+1))
        events.append([i, stir, x, order, bowls, fresh, pours, latch])
        if step == 46:
            latch = order
        bowls = fresh
    return dict(stones=stones, hidden=[drops[i] for i in range(-6, 1)],
                drops=[drops[i] for i in range(1, 47)], events=events,
                repairs=[], depth=0, final=dict(bowls=bowls, order_at_drop_46=latch))


def unique(items):
    obj = dict(items)
    if len(obj) != len(items):
        raise ValueError('நகல் புலம்')
    return obj


def invalid(token):
    raise ValueError(f'முழு எண் தேவை {token}')


def compare(actual, want, path):
    if type(actual) is not type(want):
        raise ValueError(f'தவறான வகை {path}')
    if type(want) is dict:
        if actual.keys() != want.keys():
            raise ValueError(f'புலங்கள் மாறின {path}')
        for key, val in want.items():
            compare(actual[key], val, f'{path}.{key}')
    elif type(want) is list:
        if len(actual) != len(want):
            raise ValueError(f'எண்ணிக்கை மாறியது {path}')
        for i, val in enumerate(want, 1):
            compare(actual[i-1], val, f'{path}[{i}]')
    elif actual != want:
        raise ValueError(f'வேறுபாடு {path} கிடைத்தது {actual} எதிர்பார்த்தது {want}')


def verify(read):
    lines = read('sauce-events.jsonl').splitlines()
    if len(lines) != len(SEEDS):
        raise ValueError('ஐந்து நாள் இணைகள் தேவை')
    for i, (c, t) in enumerate(SEEDS, 1):
        actual = json.loads(lines[i-1], object_pairs_hook=unique,
                            parse_float=invalid, parse_constant=invalid)
        trace = independent(c, t)
        expected = dict(id=i, c=c, t=t, actual=trace['final'], trace=trace,
                        replay=[], rejected=[])
        if i == 1:
            for event in (trace['events'][0], trace['events'][-1]):
                drop, stir = event[:2]
                expected['replay'].append(dict(trace, depth=1, repairs=[[drop, stir, event[5]]]))
                expected['rejected'].append(
                    f'மீட்ட கிண்ணங்கள் முதன்மை மீள்கணக்கீட்டுடன் பொருந்தவில்லை. துளி {drop}, கலக்கம் {stir}')
        compare(actual, expected, f'இணை {i}')
        compare(actual['trace']['final'], actual['actual'], f'முதன்மை முடிவு {i}')
    return dict(seeds=len(lines), stones=46*len(lines), hidden=7*len(lines),
                drops=46*len(lines), orders=46*len(lines), bowls=46*len(lines),
                stirs=12*len(lines), finals=len(lines), recovered=2, rejected=2)
