"""இறுதித் தணிக்கை 4–17. ஒவ்வொரு தேர்வுக்கும் முழு எண் கணக்கே ஒப்பீட்டு அடிப்படை."""
from itertools import permutations
import json


M = 2**127 - 1
SAVES = (1, M-1, M, M+1, 2*M, 0, -1, 1-M, -M, -M-1, -2*M, 1-2*M, 2*M+1)
POSITIONS = (0, 1, 2, 3, 31, M-1, M, M+1, 2*M+1)
SIZES = (1, M, 922, M+1, M*M, M*M+1, (M+1)//2, (M*M+1)//2)


def _inputs():
    # கட்டம் 42 இன் உறைந்த அடித்தள வழக்கு. SQL இதைக் கணக்கிட்டே பெறும்.
    yield dict(id=0, b=1, seal=1, sizes=SIZES, ord=[4, 5, 2, 3, 6, 1], bowls=[
        65286679584284972964194865805379907599, 127720283375330263615328810127751035299,
        54364069496183805843611594721403108554, 93072329024469476118876155742008280619,
        54867842942953573450868747713087920246, 111207247632761530752404582123499651367])

    # வினா 4, முத்திரை 32, வரிசையின் கடைசிக் கிண்ணம் 4, அடுத்தது 2.
    # முதல் விடை x வருமாறு 179 இன் பெருக்கல் நேர்மாற்றால் கிண்ணம் 2 ஐ அமைக்கிறோம்.
    edge = M - M % 922
    key = 0
    for x in (1, 2, edge-1, edge, edge+1, M-177, M-1, M):
        second = ((x - 214**2 - 32) * pow(179, -1, M)) % M or M
        for sign in (1, -1):
            sixth = next(v for v in (1, 2, 3)
                         if (((x+226)**2 + 193*x + 197*v) % M or M) % 2 == (sign == 1))
            sizes = SIZES
            if x == M-177:
                # இரண்டு இலக்கச் சீட்டு T. N=T எனில் கடைசி ஏற்பு,
                # N=T−1 எனில் முதல் மறுப்பு. இரண்டிலும் ஒரே முழுத் தொகுதி.
                t = x + M*(x-1+sign)
                sizes += (t+1, t, t-1)
            key += 1
            yield dict(id=key, b=4, seal=32, sizes=sizes, ord=[2, 6, 1, 5, 3, 4],
                       bowls=[7, second, 9, 1, 11, sixth])


def run(query, db):
    seeds = list(_inputs())
    del seeds[0]['bowls'], seeds[0]['ord']
    sql = rf"""
BEGIN;
SET LOCAL search_path = pg_catalog, pastafari_sql_tamil;
-- திரும்பும் இடத்தை மட்டும் மாற்றிய தனிப் பிரதியில் உள்ளக அடிகளைக் காண்கிறோம்.
-- ஒவ்வொரு தரவரிசையையும் மாறாத முதன்மைச் செயலிலும் நேரடியாகக் கணக்கிடுகிறோம்.
DO $guard$
DECLARE body text;
BEGIN
 SELECT prosrc INTO STRICT body FROM pg_proc WHERE oid=
   'stage54.pick(pastafari_sql_tamil.sauce_result,integer,integer,numeric)'::regprocedure;
 IF regexp_count(body,'RETURN trunc\(selected\);')<>1 THEN RAISE EXCEPTION 'தேர்வு மூலம் மாறியது'; END IF;
 body := replace(body,'RETURN trunc(selected);',
   'RETURN ARRAY[trunc(selected),step,ticket,space,lastOk,advances,chosen];');
 EXECUTE 'CREATE FUNCTION stage55.choice_probe(s pastafari_sql_tamil.sauce_result,b integer,seal integer,n numeric)
          RETURNS numeric[] LANGUAGE plpgsql VOLATILE STRICT AS '||quote_literal(body);
END
$guard$;

SELECT jsonb_build_array('save',x,stage54.scarSave(x),save_patch(x),save_value(x),
                         regular_mod(x,save_modulus()))
FROM unnest(ARRAY{list(SAVES)}::numeric[]) WITH ORDINALITY v(x,i) ORDER BY i;

SELECT jsonb_build_array('order',i,bowl_order_from_number(i),bowl_order_from_drop(i),
                         bowl_order_from_drop(720+i))
FROM generate_series(1,720) p(i) ORDER BY i;

WITH sauces AS MATERIALIZED (
 SELECT id,b,seal,sizes,
        CASE WHEN id=0 THEN stage54.sauceWithScars(-15055671,-15055671)
             ELSE ROW(bowls,ord)::pastafari_sql_tamil.sauce_result END AS s
 FROM jsonb_to_recordset('{json.dumps(seeds)}'::jsonb)
      p(id integer,b integer,seal integer,sizes numeric[],bowls numeric[],ord integer[])
), streams AS MATERIALIZED (
 SELECT *,ask_bowl(s,b,seal) AS a FROM sauces
)
SELECT jsonb_build_array('stream',id,(s).bowls,(s).order_at_drop_46,b,seal,
         next_bowl_in_drop46_order(s,b),(a).first_value,(a).direction_step,
         ARRAY(SELECT answer_at(a,k)
               FROM unnest(ARRAY{list(POSITIONS)}::numeric[]) WITH ORDINALITY z(k,i) ORDER BY i),
         ARRAY(SELECT jsonb_build_array(n,stage54.pick(s,b,seal,n),
                 trim_scale(choose_rank(a,n)),stage55.choice_probe(s,b,seal,n))
               FROM unnest(sizes) WITH ORDINALITY z(n,i) ORDER BY i))
FROM streams ORDER BY id;
ROLLBACK;
"""
    query(db, 'choices', sql, save='choices.jsonl')


def _rank(first, direction, n):
    # பூச்சிய அடிமானத்தில் அதிக இடமதிப்பிலிருந்து இலக்கங்களை இணைக்கிறோம்.
    places = 1 if n <= M else 2 if n <= M*M else 3
    space = M**places
    index = 0
    for pos in reversed(range(places)):
        index = M*index + (first-1+direction*pos) % M
    end = space - space % n
    # சிறிய வாலை உண்மையில் ஒவ்வோர் அடியாகக் கடக்கிறோம். பெரிதெனில்
    # வளையத்தில் அடுத்த ஏற்பு எல்லை வரையிலான திசைத் தொலைவைக் கணக்கிடுகிறோம்.
    accepted = index
    steps = 0
    if space-end <= 1024:
        while accepted >= end:
            accepted = (accepted+direction) % space
            steps += 1
    elif index >= end:
        accepted = 0 if direction > 0 else end-1
        steps = (direction*(accepted-index)) % space
    if not (0 <= accepted < end and (index+direction*steps) % space == accepted
            and (not steps or (accepted-direction) % space >= end)):
        raise ValueError('வளைய நடை முரண்பாடு')
    rank = accepted % n + 1
    return [n, rank, rank, [rank, direction, index+1, space, end, steps, accepted+1]]


def _expected():
    for x in SAVES:
        r = x % M
        yield ['save', x, r or M, r or M, r or M, r]
    for i, perm in enumerate(permutations(range(1, 7)), 1):
        yield ['order', i, perm, perm, perm]
    for src in _inputs():
        bowls, order, b, seal = (src[key] for key in ('bowls', 'ord', 'b', 'seal'))
        if order[-1] != b:
            raise ValueError('கடைசிக் கிண்ணம் தேவை')
        nxt = order[0]
        first = ((bowls[b-1]+seal+181)**2 + 179*bowls[nxt-1] + seal) % M or M
        decision = ((first+seal+194)**2 + 193*first + 197*bowls[-1]) % M or M
        direction = 1 if decision % 2 else -1
        answers = [(first+direction*k) % M or M for k in POSITIONS]
        choices = [_rank(first, direction, n) for n in src['sizes']]
        yield ['stream', src['id'], bowls, order, b, seal, nxt, first, direction, answers, choices]


def verify(read):
    lines = read('choices.jsonl').splitlines()
    counts = {'save': 0, 'order': 0, 'stream': 0, 'choices': 0, 'rejected': 0}
    boundaries = set()
    for line, expected in zip(lines, _expected(), strict=True):
        row = json.loads(line)
        # மெய்ம்மை மதிப்பும் தசமமும் சம எண்களாகக் கருதப்படுவதைத் தடுக்கிறோம்.
        if json.dumps(row) != json.dumps(expected):
            raise ValueError(('தேர்வு வேறுபாடு', expected[:2]))
        counts[row[0]] += 1
        if row[0] == 'stream':
            for n, _, _, probe in row[-1]:
                _, sign, ticket, space, limit, steps, _ = probe
                counts['choices'] += 1
                counts['rejected'] += int(steps > 0)
                if n == 922 or space == M*M and n > space//2:
                    boundaries.add((space, sign, ticket-limit))
    if not all((space, sign, offset) in boundaries for space in (M, M*M)
               for sign in (1, -1) for offset in (-1, 0, 1)):
        raise ValueError('இருதிசை ஏற்பு, மறுப்பு எல்லைகளில் சான்று விடுபட்டது')
    return dict(**counts, answers=counts['stream']*len(POSITIONS), boundaries=12)
