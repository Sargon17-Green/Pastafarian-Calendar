#!/usr/bin/env python3
"""கட்டம் 52 — ஒவ்வொரு இலக்கிற்கும் பொருந்தும் ஆண்டுகளை நேரடியாகக் கணக்கிடுக."""
import csv
import hashlib
import io
import json
import re
import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[2] / 'stage-37/canonical-patch18/discovery18_years.csv'
SHA256 = '0447c2e163d0bc3172f3c8704b18b337c4e7e0218c05aded14f6111bf42b8eba'
FIELDS = ['label', 'anchor', 't', 'legacy', 'correct']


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
    check(re.fullmatch(r'0|-?[1-9][0-9]*', token), ('முழு எண் பிழை', token))
    return int(token)


def years():
    raw = SOURCE.read_bytes()
    check(hashlib.sha256(raw).hexdigest() == SHA256, 'கட்டம் 37 ஆண்டு எல்லைகள் மாறின')
    reader = csv.reader(io.StringIO(raw.decode(), newline=''), strict=True)
    check(next(reader) == ['label', 'yr', 'o', 'k'], 'ஆண்டுகளின் CSV தலைப்பு')
    groups = {'real': [], 'synthetic': []}
    for label, yr, opening, closing in reader:
        values = groups[label]
        yr, opening, closing = map(integer, (yr, opening, closing))
        check(opening < closing and (not values or (values[-1][0]+1, values[-1][2]) == (yr, opening)),
              ('ஆண்டு தொடர்ச்சி பிழை', label, yr))
        values.append((yr, opening, closing))
    for label, count, days in [('real', 3, 13937), ('synthetic', 5, 4300)]:
        y = groups[label]
        check(len(y) == count and y[-1][2]-y[0][1] == days, ('ஆண்டு அளவு', label))
    return groups


def expected(groups, probes=False):
    result = {}
    for label, years_in_group in groups.items():
        first, last = years_in_group[0][1]+1, years_in_group[-1][2]
        shared = {o for _, o, _ in years_in_group[1:]}
        if probes:
            targets = {first, last} | {day+j for day in shared for j in (-1, 0, 1)}
            anchors = (5000,)
        else:
            targets = range(first, last+1)
            anchors = [yr for yr, _, _ in years_in_group]
        for t in targets:
            # நடைச் சுழற்சியைப் பின்பற்றாமல் பொருந்தும் இடைவெளிகளைப் பட்டியலிடுக.
            # மூடிய இரு இடைவெளிகளும் பொருந்தினால் தொடக்கத்திற்கு அருகிலுள்ளது முதலில் கிடைக்கும்.
            correct, = [yr for yr, o, k in years_in_group if o < t <= k]
            candidates = [yr for yr, o, k in years_in_group if o <= t <= k]
            check(len(candidates) == 1+(t in shared), ('பகிரப்பட்ட வாயில்', label, t))
            for anchor in anchors:
                legacy = min(candidates, key=lambda yr: abs(yr-anchor))
                check(legacy == correct + int(t in shared and anchor > correct), ('வேறுபாடு', label, t))
                result[label, anchor, t] = (legacy, correct)
    check(len(result) == (22 if probes else 63311), 'தேர்வுகளின் எண்ணிக்கை')
    return result


def csv_rows(stream):
    reader = csv.reader(stream, strict=True)
    check(next(reader, None) == FIELDS, 'CSV தலைப்பு')
    for row in reader:
        check(len(row) == len(FIELDS), ('CSV புல எண்ணிக்கை', reader.line_num))
        yield dict(zip(FIELDS, [row[0], *map(integer, row[1:])]))


def audit(groups, observed, probes=False):
    pending = expected(groups, probes)
    counts = {label: 0 for label in groups}
    errors = {label: [] for label in groups}
    for row in observed:
        check(type(row) is dict and row.keys() == set(FIELDS) and type(row['label']) is str
              and all(type(row[f]) is int for f in FIELDS[1:]), 'பதிவின் புலம் அல்லது வகை')
        key = label, anchor, t = row['label'], row['anchor'], row['t']
        check(key in pending, ('நகல் அல்லது கூடுதல் தேர்வு', key))
        check((row['legacy'], row['correct']) == pending.pop(key), ('ஆண்டு முரண்பாடு', row))
        counts[label] += 1
        if row['legacy'] != row['correct']:
            errors[label].append(row)
    check(not pending, ('விடுபட்ட தேர்வு', len(pending), next(iter(pending), None)))
    result = {}
    for label in groups:
        diff = sorted(errors[label], key=lambda r: (r['anchor'], r['t']))
        check(diff, ('எதிர்சான்று இல்லை', label))
        result[label] = dict(rows=counts[label], differences=len(diff),
                             matches=counts[label]-len(diff), counterexamples=diff)
    return dict(rows=sum(counts.values()), differences=sum(map(len, errors.values())), **result)


def main():
    check(len(sys.argv) == 4, 'பயன்பாடு python3 audit26.py fixtures.json ranks.csv actual.jsonl')
    # கணக்கீட்டுக்கு ஏற்கப்பட்ட ஆண்டு எல்லைகள் மட்டுமே தேவை.
    groups = years()
    with open(sys.argv[2], encoding='utf-8', newline='') as stream:
        rank = audit(groups, csv_rows(stream))
    with open(sys.argv[3], encoding='utf-8') as stream:
        selection = audit(groups, map(parse, stream), probes=True)
    print(json.dumps(dict(rank=rank, selection=selection, years_sha256=SHA256),
                     sort_keys=True, ensure_ascii=False))


if __name__ == '__main__':
    main()
