#!/usr/bin/env python3
"""கட்டம் 43 — உறையவைத்த பழைய வரிசை, பிரிப்பான்கள், உண்மைத் தேர்வுகள் ஆகியவற்றின் தணிக்கை."""
import csv
import hashlib
import io
import json
import math
import re
import sys
import zipfile
from collections import defaultdict
from itertools import accumulate, combinations, pairwise
from pathlib import Path

SHA256 = '60dc67c68711848df8c2d1a5f6b3219d20e3d07d75842e4ce60aa63d04449bd9'
M = 2**127 - 1


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def distinct(pairs):
    data = dict(pairs)
    check(len(data) == len(pairs), 'நகல் JSON விசை')
    return data


def reject(value):
    raise ValueError(('முழு எண் தேவை', value))


def parse(text):
    return json.loads(text, object_pairs_hook=distinct, parse_float=reject, parse_constant=reject)


def equal(got, want, label):
    # JSON இல் true மற்றும் 1 ஒன்றாகக் கருதப்படக்கூடாது.
    check(json.dumps(got, sort_keys=True) == json.dumps(want, sort_keys=True),
          ('பொருத்தமற்ற பதிவு', label, got, want))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def archive(path):
    path = Path(path)
    check(path.stat().st_size == 175651, 'கட்டம் 42 அளவு மாறியுள்ளது')
    raw = path.read_bytes()
    check(digest(raw) == SHA256, 'கட்டம் 42 SHA256 பொருந்தவில்லை')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        check(len(z.namelist()) == len(set(z.namelist())) == 31, 'தவறான காப்பகப் பெயர்கள்')
        check(z.testzip() is None, 'கட்டம் 42 CRC பிழை')
        data = {name: z.read(name) for name in z.namelist()}
    manifest = {}
    for line in data.pop('artifact-sha256.txt').decode().splitlines():
        m = re.fullmatch(r'([0-9a-f]{64})  \./([^/]+)', line)
        check(m and m[2] not in manifest, 'கட்டம் 42 உள் பட்டியல் பிழை')
        manifest[m[2]] = m[1]
    check(manifest == {name: digest(buf) for name, buf in data.items()}, 'உள் SHA256 பொருந்தவில்லை')
    check(data['versions.txt'].decode().splitlines()[:5] == [
        'PROJECT_ID=PC-BRANCH-SQL-TAMIL', 'BRANCH=SQL+தமிழ்',
        'TESTED_SHA=26c4322f1de8ce67842b7957147bfc5d1524f4ae', 'RUN_ID=48988266947',
        'ATTEMPT=1'], 'கட்டம் 42 அடையாளம்')
    check(data['summary.txt'].strip() == b'STAGE42_SQL_AUDIT=PASS', 'முந்தைய தணிக்கை')
    return data


def number(token):
    check(re.fullmatch(r'0|[1-9][0-9]*', token), ('தவறான முழு எண்', token))
    return int(token)


def read_ranks(stream, legacy):
    reader = csv.reader(stream, strict=True)
    header = ['g', 'k', 'r'] + (['family_rank'] if legacy else ['q', 'family_size']) + ['parts']
    check(next(reader, None) == header, 'தவறான CSV தலைப்பு')
    groups = defaultdict(list)
    for fields in reader:
        check(len(fields) == len(header), ('புல எண்ணிக்கை', reader.line_num))
        g, k, r, q = fields[:4]
        key = number(g), number(k), None if not r else number(r)
        family = groups[key]
        check(number(q) == len(family)+1, ('தரவரிசை நகல் அல்லது இடைவெளி', key, q))
        parts = tuple(number(v) for v in fields[-1].split(':'))
        check(len(parts) == key[1] and min(parts, default=0) > 0 and sum(parts) == key[0],
              ('பகிர்வு அமைப்புப் பிழை', key, q))
        if not legacy:
            check(6 <= key[1] <= key[0] <= 12 and (key[2] is None or 0 <= key[2] <= key[0]),
                  ('கூடுதல் குடும்பம்', key))
            offset = 1 if key[2] in (None, 0, key[0]) else 2
            check(number(fields[4]) == math.comb(key[0]-offset, key[1]-offset),
                  ('குடும்ப அளவுப் பிழை', key, q))
        family.append(parts)
    return groups


def ranks(data, stream):
    old = read_ranks(io.StringIO(data['rank.csv'].decode(), newline=''), True)
    new = read_ranks(stream, False)
    equal(parse(data['counterexample.json']),
          dict(g='7', k='6', r='1', family_rank='6', parts='2:1:1:1:1:1'), 'எதிர்சான்று')
    wrong = (2, 1, 1, 1, 1, 1)
    key = (7, 6, 1)
    check(old[key][5] == wrong and len(new.get(key, ())) == 5 and wrong not in new[key],
          'முதல் எதிர்சான்று நீங்கவில்லை')
    cases = {(g, k, r) for g in range(6, 13) for k in range(6, g+1) for r in (*range(g+1), None)}
    check(cases == old.keys() == new.keys(), 'கூடுதல் அல்லது விடுபட்ட குடும்பம்')
    kept = removed = controls = 0
    for g in range(6, 13):
        for k in range(6, g+1):
            # பிரிப்பான்களைத் தேர்ந்து அருகருகே உள்ளவற்றின் வேறுபாட்டால் பகிர்வை உருவாக்குக.
            direct = [(cuts, tuple(b-a for a, b in pairwise((0, *cuts, g))))
                      for cuts in combinations(range(1, g), k-1)]
            complete = [p for _, p in direct]
            check(len(complete) == math.comb(g-1, k-1), (g, k))
            for r in (*range(g+1), None):
                key = (g, k, r)
                check(old[key] == complete, ('முந்தைய வரிசை', key))
                if r in (None, 0, g):
                    filtered = old[key]
                    controls += len(filtered)
                else:
                    # முந்தைய SQL தரவரிசையைக் கலைக்காமல், முன்னொட்டுக் கூட்டுத்தொகையால் வடிகட்டுக.
                    filtered = [p for p in old[key] if r in accumulate(p[:-1])]
                    check(filtered == [p for cuts, p in direct if r in cuts], ('பிரிப்பான் முரண்பாடு', key))
                    check(len(filtered) == math.comb(g-2, k-2), ('வடிகட்டிய அளவு', key))
                    kept += len(filtered)
                    removed += len(complete)-len(filtered)
                check(new[key] == filtered, ('புதிய SQL வரிசை வேறுபாடு', key))
    check((kept, removed, controls) == (15322, 10702, 7530), 'எண்ணிக்கை முரண்பாடு')
    return new, dict(internal_cases=252, control_cases=84, legacy_rows=kept+removed+controls,
                     internal_rows=kept, removed=removed, control_rows=controls,
                     rows=kept+controls, counterexample_removed=True)


def draw(seed, seal, size):
    # அடுத்த கிண்ணத்தையும் தேர்வின் ஒவ்வொரு நிராகரிப்பையும் நேரடியாகக் கணக்கிடுக.
    bowls = seed['bowls']
    ring = seed['order']
    successor = ring[(ring.index(2)+1) % 6]
    first = ((bowls[1]+seal+181)**2 + 179*bowls[successor-1] + seal) % M or M
    bit = ((first+seal+194)**2 + 193*first + 197*bowls[5]) % M or M
    step = 1 if bit % 2 else -1
    for skipped in range(M % size + 1):
        ticket = (first+skipped*step) % M or M
        if ticket <= (M//size)*size:
            return 1+(ticket-1) % size, skipped
    raise ValueError('தேர்வு வரம்பு மீறப்பட்டது')


def choices(data, groups, stream):
    fx, days = parse(data['fixtures.json']), parse(data['measured-days.json'])
    expected = {}
    rejected = 0
    for seed in fx['sauces']:
        for y in fx['years']:
            g, origin = y['g'], y['open_gate_index']
            gates = [days[str(origin+i)] for i in range(g+1)]
            equal(gates, y['gate_days'], 'வாயில் நாள்')
            other = next(a+1 for a, b in pairwise(gates) if b > a+1)
            for label, r in [('open', 0), ('r1', 1), ('rmid', g//2), ('rlast', g-1),
                             ('close', g), ('nongate', None)]:
                key = (seed['id'], g, label)
                day = other if r is None else gates[r]
                q, x = draw(seed, 20, g-5)
                k = q+5
                family = groups[g, k, r]
                rank, z = draw(seed, 21, len(family))
                rejected += x+z
                expected[key] = dict(seed=key[0], g=g, case=label, day=day, k=k,
                                     family_size=len(family), chosen_rank=rank, parts=list(family[rank-1]))
    check(len(expected) == 24, 'எதிர்பார்க்கப்பட்ட வழக்குகளின் எண்ணிக்கை')
    changed = []
    seen = set()
    for line in data['selection.jsonl'].decode().splitlines():
        row = parse(line)
        key = row['seed'], row['g'], row['case']
        check(key in expected and key not in seen, ('முந்தைய தேர்வு', key))
        seen.add(key)
        production = {name: row[name] for name in ('seed', 'g', 'case', 'day', 'k')}
        production.update(family_size=row['corrected_count'], chosen_rank=row['corrected_rank'],
                          parts=row['production_parts'])
        equal(production, expected[key], key)
        if row['legacy_parts'] != production['parts']:
            changed.append(key)
    check(seen == expected.keys(), 'முந்தைய தேர்வு விடுபட்டுள்ளது')
    check(sorted(changed) == [('foundation', 7, 'r1'), ('foundation', 7, 'rmid')], 'முந்தைய வேறுபாடுகள்')
    for line in stream:
        row = parse(line)
        check(type(row) is dict, 'தேர்வுப் பதிவு தேவை')
        key = row.get('seed'), row.get('g'), row.get('case')
        check(key in expected, ('நகல் அல்லது கூடுதல் தேர்வு', key))
        equal(row, expected.pop(key), key)
    check(not expected, ('விடுபட்ட தேர்வுகள்', list(expected)))
    return dict(cases=24, production_matches=24, legacy_differences=len(changed),
                missing_boundary=0, rejected_steps=rejected)


def main():
    check(len(sys.argv) == 4, 'பயன்பாடு python3 audit_patch21.py stage42.zip rank43.csv choices43.jsonl')
    data = archive(sys.argv[1])
    with open(sys.argv[2], encoding='utf-8', newline='') as stream:
        groups, counts = ranks(data, stream)
    with open(sys.argv[3], encoding='utf-8') as stream:
        result = choices(data, groups, stream)
    print(json.dumps(dict(stage42_sha256=SHA256, crc=31, manifest=30, rank=counts, selection=result),
                     ensure_ascii=False, sort_keys=True))


if __name__ == '__main__':
    main()
