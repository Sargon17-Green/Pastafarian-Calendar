#!/usr/bin/env python3
"""கட்டம் 39 — கணக்கீட்டு நாளும் இரு வாயில் நாட்களும் ஒத்தால் மட்டும் வாசிக்கலாம்."""
import hashlib
import io
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'stage-38/year-cache'))
import audit19 as old
from audit19 import check, parse

PREVIOUS = '891cb6b3091c9bbd118c8cf1bcc034c4601e3ba857109fa4467d4b9dd9ce9a27'


def ranks(raw, masks):
    # இறுதிப் புலத்தை மட்டும் அகற்றி முந்தைய வரிசைகளின் அசல் பைட்டுகளை ஒப்பிடுக.
    rows = raw.splitlines(keepends=True)
    check(len(rows) == 65 and rows[0] == b'seed,yr,mask,hit,stale,guarded\n', 'CSV தலைப்பு அல்லது அளவு')
    prior = bytearray(b'seed,yr,mask,hit,stale\n')
    kept = prevented = misses = 0
    for line in rows[1:]:
        prefix, sep, answer = line.rpartition(b',')
        check(sep and answer in (b't\n', b'f\n'), 'வாசிப்பு முடிவின் வகை')
        prior.extend(prefix + b'\n')
        seed, year, mask, hit, stale = prefix.decode().split(',')
        check((seed, year, mask) in masks, ('கூடுதல் வரிசை', seed, year, mask))
        check((answer == b't\n') == (mask == '0'), ('பாதுகாப்பு முரண்பாடு', seed, year, mask))
        kept += answer == b't\n'
        prevented += stale == 't' and answer == b'f\n'
        misses += hit == 'f' and answer == b'f\n'
    check(hashlib.sha256(prior).hexdigest() == PREVIOUS, 'முந்தைய வரிசைகளின் பைட்டுகள் மாறின')
    previous = old.ranks(io.StringIO(prior.decode(), newline=''), masks)
    check((kept, prevented, misses) == (4, 28, 32), 'பொருத்தங்களின் எண்ணிக்கை')
    return dict(legacy=previous, csv_sha256=PREVIOUS, guarded_hits=kept,
                stale_prevented=prevented, other_year_misses=misses)


def actual(stream, results):
    prior = io.StringIO()
    seen = set()
    for line in stream:
        row = parse(line)
        check(type(row) is dict and row.keys() == {
            'seed', 'yr', 'first', 'second', 'old', 'other', 'guarded', 'current'
        }, 'விடுபட்ட அல்லது கூடுதல் தேர்வுப் புலங்கள்')
        check(type(row['seed']) is str and type(row['yr']) is int, 'தேர்வின் அடையாள வகை')
        key = row['seed'], row['yr']
        check(key in results and key not in seen, ('நகல் அல்லது கூடுதல் தேர்வு', key))
        seen.add(key)
        check(row.pop('guarded') is None, ('முந்தைய நாள் வாசிப்பு நிராகரிக்கப்படவில்லை', key))
        # புதிய நாளுக்குரிய முழு மதிப்பையும் தனியாகக் கணக்கிட்ட பதிவுடன் ஒப்பிடுக.
        correct = results[key]['second'][str(row['yr'])]['value']
        check(json.dumps(row.pop('current'), sort_keys=True) == json.dumps(correct, sort_keys=True),
              ('நடப்பு நாளின் மதிப்பு பொருந்தவில்லை', key))
        print(json.dumps(row), file=prior)
    check(seen == results.keys(), 'விடுபட்ட நேரடித் தேர்வு')
    prior.seek(0)
    return dict(legacy=old.actual(prior, results), old_day_misses=len(seen), current_hits=len(seen))


def main():
    check(len(sys.argv) == 4, 'பயன்பாடு python3 audit_patch19.py fixtures.json ranks.csv actual.jsonl')
    fixture, csv_path, jsonl_path = map(Path, sys.argv[1:])
    raw = fixture.read_bytes()
    check(hashlib.sha256(raw).hexdigest() == old.FIXTURES, 'உறைந்த உள்ளீடுகள் மாறின')
    masks, results = old.expected(parse(raw))
    rank = ranks(csv_path.read_bytes(), masks)
    with jsonl_path.open(encoding='utf-8') as stream:
        selection = actual(stream, results)
    print(json.dumps(dict(rank=rank, selection=selection), sort_keys=True, ensure_ascii=False))


if __name__ == '__main__':
    main()
