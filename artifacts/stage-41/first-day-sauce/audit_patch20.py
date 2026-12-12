#!/usr/bin/env python3
"""கட்டம் 41 — கேட்ட நாள் மாறினாலும் ஆண்டுக்கான கலவை மாறாமையைச் சரிபார்."""
import hashlib
import io
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'stage-40/target-sauce'))
import audit20 as old
from audit20 import check, parse

PREVIOUS = '71d6510b1302194e3c4654f08a0b5154a4526c5247357aecf141e6b6bca64c03'


def ranks(raw, choices, starts):
    lines = raw.splitlines(keepends=True)
    check(len(lines) == 17 and lines[0] == b'seed,yr,t,legacy,correct,patched,reused\n',
          'CSV தலைப்பு அல்லது வரிசைகளின் எண்ணிக்கை')
    prior = bytearray(b'seed,yr,t,legacy,correct\n')
    pending = {tuple(map(str, key)): key for key in choices}
    observed = {}
    for line in lines[1:]:
        check(line.count(b',') == 6, 'CSV புல எண்ணிக்கை')
        # கடைசி இரு புலங்களை மட்டும் நீக்கி முந்தைய பைட்டுகளை மீட்கவும்.
        prefix, patched, reused = line.rsplit(b',', 2)
        prior.extend(prefix+b'\n')
        fields = tuple(prefix.decode().split(',')[:3])
        check(fields in pending, ('நகல் அல்லது கூடுதல் வரி', fields))
        key = _, yr, t = pending.pop(fields)
        check(patched == str(choices[key][1]).encode(), ('மாத எண்ணிக்கை', key))
        check(reused == (b't\n' if t == starts[yr] else b'f\n'), ('மீள்பயன்பாடு', key))
        observed[key] = reused == b't\n'
    check(not pending and sum(observed.values()) == 4, 'மீள்பயன்பாட்டு எண்ணிக்கை')
    check(hashlib.sha256(prior).hexdigest() == PREVIOUS, 'முந்தைய CSV பைட்டுகள் மாறின')
    legacy = old.ranks(io.StringIO(prior.decode(), newline=''), choices)
    return observed, dict(rows=len(observed), previous_sha256=PREVIOUS,
                          legacy_differences=legacy['month_differences'], patched_differences=0)


def actual(stream, records, observed):
    prior = io.StringIO()
    pending = records.copy()
    groups = {}
    for text in stream:
        row = parse(text)
        check(type(row) is dict and row.keys() == {'seed', 'yr', 't', 'legacy', 'correct', 'patched', 'reused'},
              'தேர்வுப் புலங்கள்')
        check(type(row['seed']) is str and type(row['yr']) is int and type(row['t']) is int,
              'தேர்வு அடையாள வகை')
        key = row['seed'], row['yr'], row['t']
        check(key in pending, ('நகல் அல்லது கூடுதல் தேர்வு', key))
        check(row.pop('reused') is observed[key], ('மீள்பயன்பாடு அல்லது வகை முரண்பாடு', key))
        # பெயரிடப்பட்ட புலங்கள், கிண்ணங்கள், வரிசை, முழு எண் வகைகள் அனைத்தும் ஒத்திருக்க வேண்டும்.
        value = json.dumps(row.pop('patched'), sort_keys=True)
        check(value == json.dumps(pending.pop(key)['correct'], sort_keys=True), ('முதல் நாள் கலவை', key))
        groups.setdefault(key[:2], []).append(value)
        print(json.dumps(row), file=prior)
    check(not pending and len(groups) == 4
          and all(len(items) == 4 and len(set(items)) == 1 for items in groups.values()),
          'ஒவ்வொரு ஆண்டு இணைக்கும் நான்கு ஒரே மாதிரியான முடிவுகள் தேவை')
    prior.seek(0)
    legacy = old.actual(prior, records)
    reused = sum(observed.values())
    return dict(rows=len(records), legacy=legacy, reused=reused, recomputed=len(records)-reused,
                stable_groups=len(groups), patched_differences=0)


def main():
    check(len(sys.argv) == 4, 'பயன்பாடு python3 audit_patch20.py fixtures.json ranks.csv actual.jsonl')
    fx = old.fixtures(sys.argv[1])
    choices, records = old.expected(fx)
    starts = {y['year_number']: y['gate_days'][0]+1 for y in fx['years']}
    observed, rank = ranks(Path(sys.argv[2]).read_bytes(), choices, starts)
    with open(sys.argv[3], encoding='utf-8') as stream:
        selection = actual(stream, records, observed)
    print(json.dumps(dict(rank=rank, selection=selection), sort_keys=True, ensure_ascii=False))


if __name__ == '__main__':
    main()
