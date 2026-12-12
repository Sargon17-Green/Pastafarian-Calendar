#!/usr/bin/env python3
"""கட்டம் 38 — ஆண்டெண் மட்டுமே விசையாகும் பழைய நினைவகத்தின் தனித் தணிக்கை."""
import csv
import hashlib
import json
import sys
from pathlib import Path

M = 2**127 - 1
FIXTURES = 'de621f0fb52ef3436d4d9b30f6c084a2b011c8e20fe45a687b3c720fa73c0e05'


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def distinct(items):
    obj = dict(items)
    check(len(obj) == len(items), 'நகல் JSON விசை')
    return obj


def reject(value):
    raise ValueError(('முழு எண் தேவை', value))


def parse(text):
    return json.loads(text, object_pairs_hook=distinct, parse_float=reject, parse_constant=reject)


def months(seed, year):
    # கிண்ணம் 3, முத்திரை 30. ஒவ்வொரு நிராகரிப்புக்கும் அதே திசையில் ஓரடி.
    b, order = seed['bowls'], seed['order']
    successor = order[(order.index(3)+1) % 6]
    first = ((b[2]+211)**2 + 179*b[successor-1] + 30) % M or M
    direction = ((first+224)**2 + 193*first + 197*b[5]) % M or M
    step = 1 if direction % 2 else -1
    d = year['gate_days'][-1] - year['gate_days'][0]
    options = [k for k in range(1, 48) if 4*k <= d <= 123*k]
    n = len(options)
    for i in range(M % n + 1):
        q = (first-1+i*step) % M
        if q < M-M % n:
            return options[q % n]
    raise ValueError('மாதத் தேர்வு வரம்பை மீறியது')


def entry(seed, y):
    return dict(calculationDayFingerprint=seed['calculation_day'],
                openGate=y['gate_days'][0], closeGate=y['gate_days'][-1],
                value=dict(seed=seed['id'], months=months(seed, y)))


def expected(fx):
    masks, results = {}, {}
    for s, other in (fx['sauces'], fx['sauces'][::-1]):
        for y in fx['years']:
            yr = y['year_number']
            name = s['id']
            before, after = entry(s, y), entry(other, y)
            first, second = {str(yr): before}, {str(yr): after}
            results[name, yr] = dict(seed=name, yr=yr, first=first, second=second,
                                     old=after['value'], other=None)
            # முதல் வரைபடத்தில் தேடும் ஆண்டெண் மட்டுமே பொருந்த வேண்டிய பழைய வழி.
            for mask in range(16):
                read_year = yr + int(bool(mask & 8))
                request = (s['calculation_day'] + int(bool(mask & 1)),
                           y['gate_days'][0] - int(bool(mask & 2)),
                           y['gate_days'][-1] + int(bool(mask & 4)))
                saved = first.get(str(read_year))
                hit = saved is not None
                stale = hit and request != (saved['calculationDayFingerprint'],
                                             saved['openGate'], saved['closeGate'])
                masks[name, str(yr), str(mask)] = ('t' if hit else 'f', 't' if stale else 'f')
    check(len(masks) == 64 and len(results) == 4, 'உள்ளீட்டு எண்ணிக்கை')
    return masks, results


def ranks(stream, masks):
    reader = csv.reader(stream, strict=True)
    check(next(reader, None) == ['seed', 'yr', 'mask', 'hit', 'stale'], 'CSV தலைப்பு')
    hits = stale = 0
    pending = masks.copy()
    for row in reader:
        check(len(row) == 5, ('CSV புல எண்ணிக்கை', reader.line_num))
        key = tuple(row[:3])
        check(key in pending, ('நகல் அல்லது கூடுதல் வரிசை', key))
        check(tuple(row[3:]) == pending.pop(key), ('தேடல் முரண்பாடு', key, row[3:]))
        hits += row[3] == 't'
        stale += row[4] == 't'
    check(not pending and (hits, stale) == (32, 28), ('விடுபாடு அல்லது எண்ணிக்கை', len(pending)))
    return dict(rows=64, hits=hits, stale=stale, misses=64-hits, valid_hits=hits-stale)


def actual(stream, results):
    pending = results.copy()
    different = 0
    for line in stream:
        row = parse(line)
        check(type(row) is dict and type(row.get('seed')) is str and type(row.get('yr')) is int,
              'தேர்வு அடையாளம் அல்லது வகை')
        key = row['seed'], row['yr']
        check(key in pending, ('நகல் அல்லது கூடுதல் தேர்வு', key))
        # உள்புலங்கள் உட்பட அனைத்து வகைகளும் பொருந்த வேண்டும். true என்பது 1 ஆகாது.
        check(json.dumps(row, sort_keys=True) == json.dumps(pending.pop(key), sort_keys=True),
              ('வரைபடம் அல்லது தேடல் முடிவு பொருந்தவில்லை', key))
        before = row['first'][str(row['yr'])]['value']
        different += before['months'] != row['old']['months']
    check(not pending, ('விடுபட்ட தேர்வுகள்', list(pending)))
    check(different > 0, 'மாத எண்ணிக்கை வேறுபாட்டிற்கு எதிர்சான்று இல்லை')
    return dict(rows=len(results), stale_payloads=len(results), changed_months=different,
                other_year_misses=len(results))


def main():
    check(len(sys.argv) == 4, 'பயன்பாடு python3 audit19.py fixtures.json ranks.csv actual.jsonl')
    fixture, csv_path, jsonl_path = map(Path, sys.argv[1:])
    raw = fixture.read_bytes()
    check(hashlib.sha256(raw).hexdigest() == FIXTURES, 'உறைந்த உள்ளீடுகள் மாறின')
    masks, results = expected(parse(raw))
    with csv_path.open(encoding='utf-8', newline='') as stream:
        rank = ranks(stream, masks)
    with jsonl_path.open(encoding='utf-8') as stream:
        selections = actual(stream, results)
    print(json.dumps(dict(rank=rank, selection=selections), sort_keys=True, ensure_ascii=False))


if __name__ == '__main__':
    main()
