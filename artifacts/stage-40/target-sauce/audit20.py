#!/usr/bin/env python3
"""கட்டம் 40 — கேட்ட நாள் மற்றும் ஆண்டின் முதல் நாளால் உருவான கிண்ணங்களை ஒப்பிடுக."""
import csv
import hashlib
import json
import sys
from functools import cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'stage-42/canonical-discovery21'))
from derive_inputs import M, sauce

FIXTURES = 'de621f0fb52ef3436d4d9b30f6c084a2b011c8e20fe45a687b3c720fa73c0e05'


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def distinct(items):
    result = dict(items)
    check(len(result) == len(items), 'நகல் JSON விசை')
    return result


def reject(value):
    raise ValueError(('முழு எண் தேவை', value))


def parse(text):
    return json.loads(text, object_pairs_hook=distinct, parse_float=reject, parse_constant=reject)


def fixtures(path):
    raw = Path(path).read_bytes()
    check(hashlib.sha256(raw).hexdigest() == FIXTURES, 'உறைந்த உள்ளீடு மாறியது')
    return parse(raw)


@cache
def mixture(c, t):
    bowls, order = sauce(c, t)
    return dict(bowls=bowls, order=order)


def months(s, days):
    order, b = s['order'], s['bowls']
    successor = order[(order.index(3)+1) % 6]
    first = ((b[2]+181+30)**2 + 179*b[successor-1] + 30) % M or M
    direction = ((first+194+30)**2 + 193*first + 197*b[5]) % M or M
    step = 1 if direction % 2 else -1
    options = [k for k in range(1, 48) if 4*k <= days <= 123*k]
    n = len(options)
    for i in range(M % n + 1):
        ticket = (first-1 + step*i) % M
        if ticket < M-M % n:
            return options[ticket % n]
    raise ValueError('மாதத் தேர்வு வரம்பு மீறப்பட்டது')


def expected(fx):
    # ஆண்டு எல்லைகள் உறைந்த உள்ளீடுகள். ஆண்டு தேடல் இங்கு தணிக்கப்படவில்லை.
    choices, records = {}, {}
    for s in fx['sauces']:
        c = s['calculation_day']
        for y in fx['years']:
            gates = y['gate_days']
            first = gates[0]+1
            days = gates[-1]-gates[0]
            correct = mixture(c, first)
            for t in (first, first+1, gates[1], gates[-1]):
                seed, yr = s['id'], y['year_number']
                key = seed, yr, t
                legacy = mixture(c, t)
                choices[key] = (months(legacy, days), months(correct, days))
                records[key] = dict(seed=seed, yr=yr, t=t, legacy=legacy, correct=correct)
    check(len(records) == 16, '16 தனித்த வழக்குகள் தேவை')
    return choices, records


def ranks(stream, choices):
    reader = csv.reader(stream, strict=True)
    check(next(reader, None) == ['seed', 'yr', 't', 'legacy', 'correct'], 'CSV தலைப்பு')
    pending = {tuple(map(str, key)): pair for key, pair in choices.items()}
    changed = []
    for row in reader:
        check(len(row) == 5, ('புல எண்ணிக்கை', reader.line_num))
        key = tuple(row[:3])
        check(key in pending, ('நகல் அல்லது கூடுதல் வரிசை', key))
        legacy, correct = pending.pop(key)
        check(row[3:] == [str(legacy), str(correct)], ('மாத எண்ணிக்கை', key))
        if legacy != correct:
            changed.append(dict(seed=key[0], yr=int(key[1]), t=int(key[2]),
                                legacy=legacy, correct=correct))
    check(not pending, ('விடுபட்ட வரிசை', list(pending)))
    check(changed, 'மாத எண்ணிக்கை மாறும் எதிர்சான்று இல்லை')
    return dict(rows=len(choices), month_differences=len(changed),
                counterexamples=sorted(changed, key=lambda x: (x['seed'], x['yr'], x['t'])))


def actual(stream, records):
    pending = records.copy()
    starts = {}
    for name, yr, t in records:
        starts[name, yr] = min(t, starts.get((name, yr), t))
    controls = bowls = orders = changed = 0
    for text in stream:
        row = parse(text)
        check(type(row) is dict and type(row.get('seed')) is str
              and type(row.get('yr')) is int and type(row.get('t')) is int,
              'தேர்வு அடையாளம் அல்லது வகை')
        key = name, yr, t = row['seed'], row['yr'], row['t']
        check(key in pending, ('நகல் அல்லது கூடுதல் தேர்வு', key))
        # வரிசை உட்பட முழுப் புலங்களும் துல்லிய வகையில் இருக்க வேண்டும்.
        # எண் 1 க்குப் பதிலாக true ஏற்கப்படாது.
        check(json.dumps(row, sort_keys=True) == json.dumps(pending.pop(key), sort_keys=True),
              ('கிண்ணம், வரிசை அல்லது புலம் பொருந்தவில்லை', key))
        a, b = row['legacy'], row['correct']
        if t == starts[name, yr]:
            check(a == b, ('முதல் நாள் கட்டுப்பாடு', key))
            controls += 1
        else:
            bowls += a['bowls'] != b['bowls']
            orders += a['order'] != b['order']
            changed += a != b
    check(not pending and controls == 4 and changed > 0, ('தேர்வுகள் முழுமையில்லை', list(pending)))
    return dict(rows=len(records), controls=controls, noncontrols=len(records)-controls,
                bowl_differences=bowls, order_differences=orders, differences=changed)


def main():
    check(len(sys.argv) == 4, 'பயன்பாடு python3 audit20.py fixtures.json ranks.csv actual.jsonl')
    choices, records = expected(fixtures(sys.argv[1]))
    with open(sys.argv[2], encoding='utf-8', newline='') as stream:
        rank = ranks(stream, choices)
    with open(sys.argv[3], encoding='utf-8') as stream:
        selection = actual(stream, records)
    print(json.dumps(dict(rank=rank, selection=selection), ensure_ascii=False, sort_keys=True))


if __name__ == '__main__':
    main()
