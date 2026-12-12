#!/usr/bin/env python3
"""கட்டம் 44 — பெயர்த் தேர்வின் பழைய வழியையும் உற்பத்தி வழியையும் தனியே சரிபார்."""
import csv
import hashlib
import json
import re
import sys
from itertools import permutations
from math import perm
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


def reject(token):
    raise ValueError(('முழு எண் தேவை', token))


def parse(text):
    return json.loads(text, object_pairs_hook=distinct, parse_float=reject, parse_constant=reject)


def number(token):
    check(re.fullmatch(r'[1-9][0-9]*', token), ('நேர்ம முழு எண் பிழை', token))
    return int(token)


def rerank(values, n):
    # இடமிருந்து வலமாக, முன் பயன்படுத்தாத சிறிய பெயர்களின் எண்ணிக்கையை
    # அடுத்த அடிமானத்துடன் இணைக்கிறோம். எந்தத் தேர்வையும் உருவாக்குவதில்லை.
    used = set()
    offset = 0
    for value in values:
        check(value not in used, ('உற்பத்தியில் மறுபெயர்', values))
        smaller = sum(x not in used for x in range(1, value))
        offset = offset * (n-len(used)) + smaller
        used.add(value)
    return offset + 1


def counts():
    return dict(rows=0, differences=0, legacy_repeated_rows=0,
                legacy_extra_occurrences=0, prod_repeated_rows=0)


def verify(n, k, q, legacy, prod, totals, direct=None):
    for values in (legacy, prod):
        check(type(values) is list and len(values) == k
              and all(type(x) is int and 1 <= x <= n for x in values),
              ('பெயர்ப் பட்டியல் பிழை', n, k, q, values))
    # பழைய இலக்கங்களை மீண்டும் ஒரே எண்ணாக இணைத்தால் q−1 வர வேண்டும்.
    # n=1, k=1 இல் ஒரே அனுமதிக்கப்பட்ட பெயர் 1.
    offset = 0
    # முதல் பெயர்தான் குறைந்த இலக்கம். மீள்கணக்கீடு கடைசியிலிருந்து தொடங்கும்.
    for v in reversed(legacy):
        offset = offset*n + v-1
    check(offset == q-1, ('பழைய தரவரிசை', n, k, q, legacy))
    if direct is not None:
        check(tuple(prod) == direct, ('அகரவரிசை', n, k, q, prod, direct))
    else:
        check(rerank(prod, n) == q, ('உற்பத்தித் தரவரிசை', n, k, q, prod))
    extra = k - len(set(legacy))
    totals['rows'] += 1
    totals['differences'] += int(legacy != prod)
    totals['legacy_repeated_rows'] += int(extra > 0)
    totals['legacy_extra_occurrences'] += extra
    totals['prod_repeated_rows'] += int(len(set(prod)) != k)


def ranks(stream):
    expected = {}
    for n in range(1, 8):
        for k in range(1, n+1):
            for q, names in enumerate(permutations(range(1, n+1), k), 1):
                expected[n, k, q] = names
    check(len(expected) == 16064, 'சிறு குடும்ப எண்ணிக்கை')
    for k in range(6, 18):
        total = perm(17, k)
        for q in (1, 2, 17, 18, total//2, total-1, total):
            expected[17, k, q] = None
    result = {'small': counts(), 'n17': counts()}
    reader = csv.reader(stream, strict=True)
    check(next(reader, None) == ['n', 'k', 'q', 'legacy', 'prod'], 'CSV தலைப்பு')
    for row in reader:
        check(len(row) == 5, ('CSV புல எண்ணிக்கை', reader.line_num))
        key = n, k, q = tuple(map(number, row[:3]))
        check(key in expected, ('நகல் அல்லது கூடுதல் வரிசை', key))
        legacy, prod = [list(map(number, field.split(':'))) for field in row[3:]]
        verify(n, k, q, legacy, prod, result['n17' if n == 17 else 'small'], expected.pop(key))
        if key == (17, 6, 1):
            check(legacy == [1]*6 and prod == list(range(1, 7)), 'எதிர்சான்று மாறியது')
            result['counterexample'] = dict(n=n, k=k, q=q, legacy=legacy, prod=prod)
    check(not expected, ('விடுபட்ட வரிசைகள்', len(expected), next(iter(expected), None)))
    check(result['small']['rows'] == 16064 and result['n17']['rows'] == 84, 'தரவரிசை எண்ணிக்கை')
    result['all'] = {field: result['small'][field]+result['n17'][field] for field in counts()}
    return result


def ticket(seed, size):
    # ஐந்தாம் கிண்ணத்தின் அடுத்த கிண்ணம் துளி 46 வரிசையில் தீர்மானிக்கப்படுகிறது.
    # முத்திரை 22. திசை வளையத்தில் ஒவ்வொரு நிராகரிப்பையும் நேரடியாக எண்ணுக.
    b, order = seed['bowls'], seed['order']
    successor = order[(order.index(5)+1) % 6] - 1
    first = ((b[4]+22+181)**2 + 179*b[successor]+22) % M or M
    d = ((first+22+194)**2 + 193*first + 197*b[5]) % M or M
    step = 1 if d % 2 else -1
    limit = M - M % size
    for skips in range(M % size + 1):
        x = (first + skips*step) % M or M
        if x <= limit:
            return ((x-1) % size)+1, skips
    raise ValueError('தேர்வு வளையத்தில் செல்லுபடியான தரவரிசை இல்லை')


def choices(fixture, stream):
    check(digest(fixture) == FIXTURES, 'கட்டம் 42 உறையவைத்த உள்ளீடுகள் மாறின')
    seeds = parse(fixture)['sauces']
    expected = {(s['id'], k): s for s in seeds for k in range(6, 18)}
    check(len(expected) == 24, 'தேர்வு எண்ணிக்கை')
    totals = counts()
    totals['rejected_steps'] = 0
    differences, repeats = [], []
    fields = {'seed', 'k', 'total_count', 'chosen_rank', 'legacy', 'prod'}
    for text in stream:
        row = parse(text)
        check(type(row) is dict and row.keys() == fields, 'தேர்வுப் புலங்கள்')
        check(type(row['seed']) is str and all(type(row[x]) is int for x in
              ('k', 'total_count', 'chosen_rank')), 'தேர்வுப் புல வகை')
        k = row['k']
        key = row['seed'], k
        check(key in expected, ('நகல் அல்லது கூடுதல் தேர்வு', key))
        size = perm(17, k)
        rank, skips = ticket(expected.pop(key), size)
        check(row['total_count'] == size and row['chosen_rank'] == rank, ('தேர்வு பொருந்தவில்லை', key))
        verify(17, k, rank, row['legacy'], row['prod'], totals)
        totals['rejected_steps'] += skips
        if row['legacy'] != row['prod']:
            differences.append(key)
        if len(set(row['legacy'])) != k:
            repeats.append(key)
    check(not expected, ('விடுபட்ட தேர்வுகள்', list(expected)))
    return dict(**totals, changed_cases=sorted(differences), repeated_cases=sorted(repeats))


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    check(len(sys.argv) == 4, 'பயன்பாடு python3 audit22.py fixtures.json ranks.csv actual.jsonl')
    fixture, csv_path, jsonl_path = map(Path, sys.argv[1:])
    with csv_path.open(encoding='utf-8', newline='') as stream:
        rank = ranks(stream)
    with jsonl_path.open(encoding='utf-8') as stream:
        selection = choices(fixture.read_bytes(), stream)
    print(json.dumps(dict(rank=rank, selection=selection), ensure_ascii=False, sort_keys=True))


if __name__ == '__main__':
    main()
