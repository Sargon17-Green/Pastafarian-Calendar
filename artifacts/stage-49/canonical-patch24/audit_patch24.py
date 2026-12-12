#!/usr/bin/env python3
"""கட்டம் 49 — ஒவ்வொரு நிழலையும் சரியான முழு வரிசையையும் மீதி நிலைகளால் தணிக்கவும்."""
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'stage-48/canonical-discovery24'))
import audit24 as old
from audit24 import check, integer, parse

PREVIOUS = 'bec00a3065526f030f80dc5ccbd4090d51ae843145cd571d8189004026ae5f27'


def verify(lengths, first, step, ghost, prod, cnt, q, patched, reused):
    # கிண்ணத் தொடர், பழைய நிழல், உற்பத்தியின் மீள்தரவரிசை ஆகியவற்றைத் தனியே சரிபார்.
    ref = old.verify(lengths, first, step, ghost, prod)
    check(type(cnt) is int and type(q) is int and (cnt, q) == (ref['count'], ref['rank']),
          ('அளவு அல்லது தரவரிசை மாறியது', lengths, first, step))
    check(type(patched) is list and all(type(v) is int for v in patched) and patched == prod,
          ('முழு வரிசை மாறியது', lengths, first, step))
    # முழு வரிசையும் சட்டப்படி இருந்து, தேர்ந்த தரவரிசைக்கே உரியதாக இருக்க வேண்டும்.
    _, rerank = old.model(tuple(lengths))
    check(rerank(patched) == q, 'திருத்தப்பட்ட வரிசையின் தரவரிசை')
    check(type(reused) is bool and reused == (ghost == patched) == (ref['status'] == 'match'),
          ('மீள்பயன்பாட்டுப் பிழை', lengths, first, step))
    return dict(**ref, reused=reused)


def summary(records, expected):
    result = old.summarize(records)
    check((result['illegal'], result['wrong_rank'], result['match']) == expected,
          ('கட்டம் 48 வகைகள் மாறின', result))
    reused = sum(r['reused'] for r in records)
    return dict(legacy=result, rows=len(records), reused=reused, replaced=len(records)-reused,
                count_matches=len(records), rank_matches=len(records), patched_differences=0)


def ranks(raw):
    lines = raw.splitlines(keepends=True)
    check(len(lines) == 805 and lines[0] == b'id,first_value,step,ghost,prod,cnt,q,patched,reused\n',
          'CSV தலைப்பு அல்லது அளவு மாறியது')
    prior = bytearray(b'id,first_value,step,ghost,prod\n')
    pending = {(i, first, step) for i in range(1, 7)
               for first in (*range(1, 65), old.M-2, old.M-1, old.M) for step in (-1, 1)}
    records = []
    for line in lines[1:]:
        check(line.count(b',') == 8 and line.endswith(b'\n'), 'CSV புல எண்ணிக்கை அல்லது வரி முடிவு')
        prior.extend(line.rsplit(b',', 4)[0]+b'\n')
        i, first, step, ghost, prod, cnt, q, patched, reused = line[:-1].decode().split(',')
        key = i, first, step = integer(i), integer(first), integer(step)
        check(key in pending, ('நகல் அல்லது கூடுதல் வரிசை', key))
        pending.remove(key)
        check(reused in ('t', 'f'), ('மீள்பயன்பாட்டு வகை', key))
        ghost, prod, patched = [list(map(integer, text.split(':'))) for text in (ghost, prod, patched)]
        records.append(verify(old.SMALL[i-1], first, step, ghost, prod, integer(cnt), integer(q),
                              patched, reused == 't'))
    check(not pending, ('விடுபட்ட வரிசை', len(pending)))
    check(hashlib.sha256(prior).hexdigest() == PREVIOUS, 'முந்தைய CSV பைட்டுகள் மாறின')
    return dict(previous_sha256=PREVIOUS, **summary(records, (550, 216, 38)))


def actual(raw, stream):
    check(hashlib.sha256(raw).hexdigest() == old.FIXTURES, 'உறைந்த உள்ளீடு மாறியது')
    pending = {(s['id'], lengths): old.stream_for(s) for s in parse(raw)['sauces']
               for lengths in old.REAL}
    records = []
    for line in stream:
        row = parse(line)
        check(type(row) is dict and row.keys() == {'seed', 'lengths', 'first_value', 'step',
              'ghost', 'prod', 'cnt', 'q', 'patched', 'reused'}, 'தேர்வுப் புலங்கள்')
        check(type(row['seed']) is str and type(row['lengths']) is list
              and all(type(v) is int for v in row['lengths']), 'தேர்வின் அடையாள வகை')
        key = seed, lengths = row['seed'], tuple(row['lengths'])
        check(key in pending, ('நகல் அல்லது கூடுதல் தேர்வு', key))
        first, step = row['first_value'], row['step']
        check((first, step) == pending.pop(key), ('கிண்ணம் 4 முத்திரை 32', key))
        rec = verify(lengths, first, step, row['ghost'], row['prod'], row['cnt'], row['q'],
                     row['patched'], row['reused'])
        records.append(dict(seed=seed, lengths=lengths, **rec))
    check(not pending and len(records) == 6, 'விடுபட்ட தேர்வு')
    return dict(**summary(records, (6, 0, 0)),
                cases=sorted(records, key=lambda x: (x['seed'], x['lengths'])))


def main():
    check(len(sys.argv) == 4, 'பயன்பாடு python3 audit_patch24.py fixtures.json ranks.csv actual.jsonl')
    fixture, csv_path, jsonl_path = map(Path, sys.argv[1:])
    rank = ranks(csv_path.read_bytes())
    with jsonl_path.open(encoding='utf-8') as stream:
        selection = actual(fixture.read_bytes(), stream)
    print(json.dumps(dict(rank=rank, selection=selection), ensure_ascii=False, sort_keys=True))


if __name__ == '__main__':
    main()
