#!/usr/bin/env python3
"""கட்டம் 42: உறையவைத்த உள்ளீடுகளிலிருந்து தனித்த தேர்வு தணிக்கை."""
import itertools
import json
import sys
from pathlib import Path

M = (1 << 127) - 1


def check(condition, detail):
    if not condition:
        raise ValueError(detail)


def integer(x):
    check(type(x) is int, 'முழு எண் தேவை')
    return x


def save(x):
    return 1 + (x - 1) % M


def ask(b, order, seal):
    # கிண்ணம் 2; வரிசையில் அதற்குப் பின் வரும் கிண்ணம்.
    successor = order[(order.index(2) + 1) % 6]
    x = save((b[1] + seal + 181)**2 + 179*b[successor-1] + seal)
    d = save((x + seal + 194)**2 + 193*x + 197*b[5])
    return x, 1 if d % 2 else -1


def rank(stream, n):
    check(1 <= n <= M, 'குறுகிய குடும்ப அளவு தவறு')
    x, direction = stream
    limit = M // n * n
    ticket = x if x <= limit else (1 if direction == 1 else limit)
    return (ticket - 1) % n + 1


def family(g, k, r=None):
    # DP அல்ல: பிரிப்பான்களின் சேர்க்கை மற்றும் நேரடி அகரவரிசை.
    return sorted(tuple(v-u for u, v in zip((0,)+cuts, cuts+(g,)))
                  for cuts in itertools.combinations(range(1, g), k-1)
                  if r is None or r in cuts)


def expected(fixture):
    sauces, years = fixture['sauces'], fixture['years']
    check(len(sauces) == 2 and len({s['id'] for s in sauces}) == 2,
          'இரண்டு தனித்த சாறு விதைகள் தேவை')
    check(len(years) == 2 and {integer(y['g']) for y in years} == {7, 8},
          'G=7,8 தேவை')
    out = {}
    for s in sauces:
        b = tuple(map(integer, s['bowls']))
        order = tuple(map(integer, s['order']))
        check(len(b) == 6 and all(1 <= x <= M for x in b), 'கிண்ண மதிப்புகள் தவறு')
        check(sorted(order) == list(range(1, 7)), 'கிண்ண வரிசை தவறு')
        a20, a21 = ask(b, order, 20), ask(b, order, 21)
        for y in years:
            g = integer(y['g'])
            integer(y['year_number'])
            oi = integer(y['open_gate_index'])
            days = tuple(map(integer, y['gate_days']))
            check(len(days) == g+1 and all(v > u for u,v in zip(days,days[1:])),
                  'வாயில் நாட்கள் தவறு')
            non = next((u+1 for u,v in zip(days,days[1:]) if v-u > 1), None)
            check(non is not None, 'வாயில் அல்லாத நாள் தேவை')
            k = 5 + rank(a20, min(17,g)-5)
            for label, day, r, gate in [
                ('r1',days[1],1,oi+1), ('rmid',days[g//2],g//2,oi+g//2),
                ('rlast',days[-2],g-1,oi+g-1), ('open',days[0],None,oi),
                ('close',days[-1],None,oi+g), ('nongate',non,None,None)]:
                legacy, corrected = family(g,k), family(g,k,r)
                lq, cq = rank(a21,len(legacy)), rank(a21,len(corrected))
                key = (s['id'],g,label)
                out[key] = dict(seed=s['id'],g=g,case=label,day=day,gate=gate,
                    k=k, legacy_k=k, legacy_count=len(legacy), legacy_rank=lq,
                    legacy_parts=list(legacy[lq-1]), corrected_count=len(corrected),
                    corrected_rank=cq, production_parts=list(corrected[cq-1]))
    check(len(out)==24, '24 வழக்குகள் தேவை')
    return out


def audit(fixture, rows):
    want = expected(fixture)
    seen = set()
    differences = invalid = 0
    for row in rows:
        key = (row['seed'], row['g'], row['case'])
        check(key in want and key not in seen, ('அறியாத அல்லது நகல் வழக்கு',key))
        seen.add(key)
        for field,value in want[key].items():
            check(field in row and type(row[field]) is type(value) and row[field]==value,
                  ('பொருத்தமற்ற புலம்',key,field,value,row.get(field)))
            if isinstance(value,list):
                check(all(type(v) is int for v in row[field]), ('முழு எண் பகிர்வு',key))
        if row['legacy_parts'] != row['production_parts']:
            differences += 1
        if key[2] in ('r1','rmid','rlast'):
            r = {'r1':1,'rmid':key[1]//2,'rlast':key[1]-1}[key[2]]
            if r not in list(itertools.accumulate(row['legacy_parts']))[:-1]:
                invalid += 1
        else:
            check(row['legacy_parts']==row['production_parts'], ('கட்டுப்பாட்டு வேறுபாடு',key))
    check(seen==set(want), 'விடுபட்ட வழக்கு')
    return {'cases':len(seen),'differences':differences,'missing_boundary':invalid}


def main():
    check(len(sys.argv)==3, 'பயன்பாடு: audit_selection.py fixtures.json observed.jsonl')
    fixture=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    rows=[json.loads(line) for line in Path(sys.argv[2]).read_text(encoding='utf-8').splitlines()]
    print(json.dumps(audit(fixture,rows),ensure_ascii=False,sort_keys=True))


if __name__ == '__main__':
    main()
