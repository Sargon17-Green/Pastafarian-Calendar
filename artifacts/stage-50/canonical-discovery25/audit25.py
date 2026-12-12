#!/usr/bin/env python3
"""கட்டம் 50 — ஒவ்வொரு மாத அடையாளத்தின் நிகழ்வெண்ணையும் தனியாகச் சரிபார்."""
import csv
import hashlib
import io
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SMALL = '380f7205bc041558ba6d4f100ae0cdac3292f0c5c8ead77bc1a1308c617afd4b'
FULL = 'c24ed5a49c533e9a5049b30d6762bff163c4022adf82f0c3bdd40d7c2e8c72ac'
FIXTURES = 'de621f0fb52ef3436d4d9b30f6c084a2b011c8e20fe45a687b3c720fa73c0e05'
M = 2**127 - 1
FIELDS = ['i', 'p', 'm', 'guess', 'expected']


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


def integer(token):
    check(re.fullmatch(r'-?[1-9][0-9]*', token), ('முழு எண் பிழை', token))
    return int(token)


def locked(path, expected):
    raw = Path(path).read_bytes()
    check(hashlib.sha256(raw).hexdigest() == expected, ('மாறிய உள்ளீடு', str(path)))
    return raw.decode()


def stream_for(seed):
    b, order = seed['bowls'], seed['order']
    nxt = order[(order.index(4)+1) % 6]
    first = ((b[3]+213)**2 + 179*b[nxt-1] + 32) % M or M
    bit = ((first+226)**2 + 193*first + 197*b[5]) % M or M
    return first, 1 if bit % 2 else -1


def sources(fixture):
    small, full = [], []
    lengths = ((2, 2), (2, 3), (3, 2), (2, 2, 2), (4, 4), (4, 4, 4))
    keys = {(i, x, step) for i in range(1, 7) for x in (*range(1, 65), M-2, M-1, M)
            for step in (-1, 1)}
    for r in csv.DictReader(io.StringIO(locked(HERE/'small49.csv', SMALL)), strict=True):
        key = tuple(integer(r[x]) for x in ('id', 'first_value', 'step'))
        check(key in keys and r['patched'] == r['prod'], 'முந்தைய சிறு தேர்வு')
        keys.remove(key)
        small.append((list(map(integer, r['patched'].split(':'))), lengths[key[0]-1], key))
    check(not keys and len(small) == 804, 'சிறு உள்ளீட்டு எண்ணிக்கை')
    fx = parse(locked(fixture, FIXTURES))
    keys = {(s['id'], ls): stream_for(s) for s in fx['sauces']
            for ls in ((6, 123, 123), (123, 123, 6), (4, 4, 121, 123))}
    for line in locked(HERE/'full49.jsonl', FULL).splitlines():
        r = parse(line)
        key = r['seed'], tuple(r['lengths'])
        check(key in keys and (r['first_value'], r['step']) == keys.pop(key)
              and r['patched'] == r['prod'], 'முந்தைய முழு ஆண்டு தேர்வு')
        full.append((r['patched'], key[1], (key[0], r['first_value'], r['step'])))
    check(not keys and len(full) == 6, 'முழு ஆண்டு எண்ணிக்கை')
    return small, full


def expected(inputs):
    # ஒவ்வொரு மாதத்திற்குமான இடங்களை முதலில் தொகுக்கிறோம். அந்தப் பட்டியலில்
    # ஓரிடத்தின் எண், அதுவரை மாதம் தோன்றிய தடவைகளின் எண்ணிக்கையே ஆகும்.
    rows, gaps = {}, {}
    for i, (word, lengths, _) in enumerate(inputs, 1):
        check(Counter(word) == dict(enumerate(lengths, 1)), ('மாத அடையாளங்கள்', i))
        for m in range(1, len(lengths)+1):
            positions = [p for p, symbol in enumerate(word, 1) if symbol == m]
            for ordinal, p in enumerate(positions, 1):
                rows[i, p] = dict(i=i, p=p, m=m, guess=p, expected=ordinal)
                if ordinal > 1 and p > positions[ordinal-2]+1:
                    gaps[i, p] = positions[ordinal-2]
    return rows, gaps


def csv_rows(stream):
    reader = csv.reader(stream, strict=True)
    check(next(reader, None) == FIELDS, 'CSV தலைப்பு')
    for row in reader:
        check(len(row) == len(FIELDS), ('CSV புல எண்ணிக்கை', reader.line_num))
        yield dict(zip(FIELDS, map(integer, row)))


def audit(inputs, observed, total):
    pending, gaps = expected(inputs)
    check(len(pending) == total, 'எதிர்பார்த்த நாள் எண்ணிக்கை')
    changed = []
    controls = 0
    for row in observed:
        check(type(row) is dict and row.keys() == set(FIELDS)
              and all(type(v) is int for v in row.values()), 'பதிவின் புலம் அல்லது வகை')
        key = row['i'], row['p']
        check(key in pending, ('நகல் அல்லது கூடுதல் நாள்', key))
        check(row == pending.pop(key), ('நாள் அல்லது நிகழ்வெண் வேறுபாடு', row))
        if row['p'] == 1:
            check(row['guess'] == row['expected'] == 1, ('முதல்நாள் கட்டுப்பாடு', key))
            controls += 1
        if row['guess'] != row['expected']:
            changed.append(key)
    check(not pending and controls == len(inputs), ('விடுபட்ட நாட்கள்', len(pending)))
    returned = sorted(gaps.keys() & set(changed))
    check(returned, 'இடைவெளிக்குப் பின் மறுதோற்ற எதிர்சான்று இல்லை')
    i, p = returned[0]
    word, lengths, source = inputs[i-1]
    previous = gaps[i, p]
    m = word[p-1]
    example = dict(i=i, p=p, m=m, guess=p, expected=word[:p].count(m),
                   previous=previous, segment=word[previous-1:p], lengths=lengths,
                   source=source[0], first_value=source[1], step=source[2])
    return dict(sequences=len(inputs), rows=total, controls=controls,
                differences=len(changed), matches=total-len(changed),
                after_gap=len(returned), counterexample=example)


def main():
    check(len(sys.argv) == 4, 'பயன்பாடு python3 audit25.py fixtures.json ranks.csv actual.jsonl')
    small, full = sources(sys.argv[1])
    with open(sys.argv[2], encoding='utf-8', newline='') as stream:
        rank = audit(small, csv_rows(stream), 5360)
    with open(sys.argv[3], encoding='utf-8') as stream:
        selection = audit(full, map(parse, stream), 1512)
    print(json.dumps(dict(rank=rank, selection=selection, small49_sha256=SMALL, full49_sha256=FULL),
                     sort_keys=True, ensure_ascii=False))


if __name__ == '__main__':
    main()
