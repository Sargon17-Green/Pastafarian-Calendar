#!/usr/bin/env python3
"""கட்டம் 46 — மாதக் குடும்ப அளவுகளும் பழைய வரிசைகளும் தேர்வுகளும்."""
import csv
import hashlib
import json
import sys
from itertools import accumulate
from pathlib import Path

DAYS = (252, 368, 369, 370, 488, 2984, 3163, 4244, 5778)
LISTS = ((252, 3), (368, 3), (369, 3), (488, 4), (5778, 47))
LIMIT = 20000
BYTES = 2**31
M = 2**127 - 1
FIXTURES = 'de621f0fb52ef3436d4d9b30f6c084a2b011c8e20fe45a687b3c720fa73c0e05'


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def distinct(items):
    obj = dict(items)
    check(len(obj) == len(items), 'நகல் JSON விசை')
    return obj


def reject(token):
    raise ValueError(('முழு எண் தேவை', token))


def parse(text):
    return json.loads(text, object_pairs_hook=distinct, parse_float=reject, parse_constant=reject)


def counts():
    # ஒவ்வொரு நீளத்திலும் 4 ஐக் கழிக்கிறோம். எஞ்சிய இலக்கங்கள் 0..119.
    # முந்தைய வரிசையின் முன்னொட்டுக் கூட்டல்களிலிருந்து சாளரத் தொகையைப் பெறுக.
    result = {}
    row = [1]
    for k in range(1, 48):
        prefix = list(accumulate(row, initial=0))
        row = [prefix[min(t+1, len(row))] - prefix[max(0, t-119)]
               for t in range(119*k+1)]
        check(sum(row) == 120**k and row == row[::-1], ('சாளரத் தொகை', k))
        for d in DAYS:
            if 4*k <= d <= 123*k:
                result[d, k] = row[d-4*k]
    check(len(result) == sum(48-(d+122)//123 for d in DAYS), 'குடும்ப எண்ணிக்கை')
    return result


def family(d, k):
    if k == 1:
        if 4 <= d <= 123:
            yield (d,)
        return
    for first in range(max(4, d-123*(k-1)), min(123, d-4*(k-1))+1):
        for rest in family(d-first, k-1):
            yield (first, *rest)


def ranks(stream, sizes):
    reader = csv.reader(stream, strict=True)
    check(next(reader, None) == ['d', 'k', 'q', 'parts'], 'CSV தலைப்பு')
    summary = []
    for d, k in LISTS:
        check(0 < sizes[d, k] <= LIMIT, ('பட்டியல் வரம்பு', d, k))
        count = 0
        for q, parts in enumerate(family(d, k), 1):
            got = next(reader, None)
            want = [str(d), str(k), str(q), ':'.join(map(str, parts))]
            check(got == want, ('விடுபாடு, நகல் அல்லது வரிசைப் பிழை', d, k, q, got))
            count += 1
        check(count == sizes[d, k], ('முழுப் பட்டியல் அளவு', d, k))
        summary.append(dict(d=d, k=k, rows=count))
    check(next(reader, None) is None, 'கூடுதல் CSV வரிசை')
    return summary


def select_months(s, d):
    # துளி 46 வரிசையில் கிண்ணம் 3 இன் அடுத்த கிண்ணம். முத்திரை 30.
    order, b = s['order'], s['bowls']
    successor = order[(order.index(3)+1) % 6]
    first = ((b[2]+30+181)**2 + 179*b[successor-1]+30) % M or M
    direction = ((first+30+194)**2 + 193*first + 197*b[5]) % M or M
    step = 1 if direction % 2 else -1
    choices = [k for k in range(1, 48) if 4*k <= d <= 123*k]
    n = len(choices)
    for skips in range(M % n + 1):
        ticket = (first + skips*step) % M or M
        if ticket <= M-M % n:
            rank = (ticket-1) % n + 1
            return choices[rank-1], rank, skips
    raise ValueError('தேர்வு வளையம் முடிவடையவில்லை')


def actual(raw, stream, sizes):
    check(hashlib.sha256(raw).hexdigest() == FIXTURES, 'கட்டம் 42 உள்ளீடு மாறியுள்ளது')
    fx = parse(raw)
    target = (2984, 47)
    expected = {}
    for (d, k), count in sizes.items():
        blocked = (count > LIMIT) if (d, k) == target else None
        expected[d, k, None] = dict(d=d, k=k, seed=None, rank=None, count=count, blocked=blocked)
    rejected = 0
    for s in fx['sauces']:
        for y in fx['years']:
            d = y['gate_days'][-1] - y['gate_days'][0]
            k, rank, skips = select_months(s, d)
            rejected += skips
            count = sizes[d, k]
            expected[d, k, s['id']] = dict(d=d, k=k, seed=s['id'], rank=rank,
                                            count=count, blocked=count > LIMIT)
    check(len(expected) == len(sizes)+4, 'தேர்வுகள் நான்கு தேவை')
    selected = []
    for text in stream:
        row = parse(text)
        check(type(row) is dict and row.keys() == {'d', 'k', 'seed', 'rank', 'count', 'blocked'},
              'தவறான பதிவு அல்லது புலங்கள்')
        check(all(type(row[f]) is int for f in ('d', 'k', 'count'))
              and type(row['seed']) in (str, type(None))
              and type(row['rank']) in (int, type(None))
              and type(row['blocked']) in (bool, type(None)), 'பதிவின் வகை தவறு')
        key = row['d'], row['k'], row['seed']
        check(key in expected, ('நகல் அல்லது கூடுதல் பதிவு', key))
        check(row == expected.pop(key), ('குடும்ப அளவு, தரவரிசை அல்லது தடுப்பு முரண்பாடு', row))
        if row['seed'] is not None:
            selected.append(row)
    check(not expected, ('விடுபட்ட பதிவு', len(expected), next(iter(expected), None)))
    exceeded = sum(r['count'] > BYTES and r['blocked'] for r in selected)
    check(sizes[target] > BYTES and exceeded >= 1, '2 GiB மீறும் எதிர்சான்று இல்லை')
    return dict(families=len(sizes), selections=sorted(selected, key=lambda r: (r['seed'], r['d'])),
                rejected_steps=rejected, selections_over_2gib=exceeded,
                counterexample=dict(d=2984, k=47, count=sizes[target], blocked=True))


def main():
    check(len(sys.argv) == 4, 'பயன்பாடு python3 audit23.py fixtures.json ranks.csv actual.jsonl')
    fixture, csv_path, jsonl_path = map(Path, sys.argv[1:])
    sizes = counts()
    with csv_path.open(encoding='utf-8', newline='') as stream:
        lists = ranks(stream, sizes)
    with jsonl_path.open(encoding='utf-8') as stream:
        result = actual(fixture.read_bytes(), stream, sizes)
    result.update(lists=lists, rows=sum(r['rows'] for r in lists))
    print(json.dumps(result, sort_keys=True, ensure_ascii=False))


if __name__ == '__main__':
    main()
