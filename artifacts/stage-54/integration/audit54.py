#!/usr/bin/env python3
"""ஒருங்கிணைப்பின் இரு தேர்வு வழிகளையும் ஐந்து புல விடைகளையும் மறுதணிக்கை செய்."""
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / 'sql/test/151_stage25_calendar_date_locked_goldens_44701320191.jsonl'
GOLDENS = '2570522f5f94cc490bc70a0b49ca5eaa0d55b8989eac0bf06e2f0b1ad480036f'
FIXTURES = 'de621f0fb52ef3436d4d9b30f6c084a2b011c8e20fe45a687b3c720fa73c0e05'
MODES = ('cold', 'warm', 'retry1', 'retry2')
FIELDS = {'year_number': int, 'cutlet_name': str, 'day_in_cutlet': int,
          'month_name': str, 'day_in_month': int}
M = 2**127-1


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def locked(path, digest):
    data = Path(path).read_bytes()
    check(hashlib.sha256(data).hexdigest() == digest, ('மூலப் பூட்டு மாறியது', str(path)))
    return data.decode('utf-8')


def unique(pairs):
    result = dict(pairs)
    check(len(result) == len(pairs), 'நகல் புலம்')
    return result


def invalid(token):
    raise ValueError(('முழு எண்ணல்ல', token))


def parse(line):
    return json.loads(line, object_pairs_hook=unique, parse_constant=invalid, parse_float=invalid)


def positive(token):
    check(re.fullmatch('[1-9][0-9]*', token), ('நேர்ம முழு எண் தேவை', token))
    return int(token)


def pick(sauce, bowl, seal, n):
    # பூஜ்யத்திலிருந்து தொடங்கும் இலக்கங்களாகச் சேமித்து, அதிக இடமதிப்பிலிருந்து
    # ஒன்றிணைக்கிறோம். நிராகரிப்புக்குப் பின் புதிய இலக்கங்களைப் பெறுவதில்லை.
    b, perm = sauce['bowls'], sauce['order']
    nxt = dict(zip(perm, perm[1:]+perm[:1]))[bowl]
    zero = ((b[bowl-1]+seal+181)**2 + 179*b[nxt-1] + seal-1) % M
    decision = ((zero+1+seal+194)**2 + 193*(zero+1) + 197*b[-1]-1) % M + 1
    delta = 1 if decision % 2 else -1
    space, places = M, 1
    while space < n:
        space *= M
        places += 1
    index = 0
    for k in reversed(range(places)):
        index = index*M + ((zero+delta*k) % M)
    end = space - space % n
    jumps = 0 if index < end else (space-index if delta > 0 else index-end+1)
    accepted = (index+delta*jumps) % space
    check(0 <= accepted < end, 'திசை வளைய வரம்பு')
    return 1 + accepted % n


def ranks(fixture, stream):
    seeds = parse(locked(fixture, FIXTURES))['sauces']
    pending = {s['id']: s for s in seeds}
    check(len(seeds) == len(pending) == 2, 'கிண்ணத் தொகுதிகள்')
    reader = csv.reader(stream, strict=True)
    check(next(reader, None) == ['seed', 'bowls', 'ord', 'small', 'wide'], 'CSV தலைப்பு')
    selections = {}
    for row in reader:
        check(len(row) == 5, ('CSV புல எண்ணிக்கை', reader.line_num))
        name, b, latched, small, wide = row
        check(name in pending, ('நகல் அல்லது அயல் தொகுதி', name))
        s = pending.pop(name)
        check(list(map(positive, b.split(':'))) == s['bowls'], ('கிண்ணங்கள்', name))
        check(list(map(positive, latched.split(':'))) == s['order'], ('துளி 46 வரிசை', name))
        check(positive(small) == pick(s, 1, 1, 922), ('குறுகிய தரவரிசை', name))
        check(positive(wide) == pick(s, 4, 32, M*M+1), ('விரிந்த தரவரிசை', name))
        selections[name] = dict(small=int(small), wide=int(wide))
    check(not pending, ('விடுபட்ட கிண்ணத் தொகுதி', sorted(pending)))
    return dict(rows=len(selections), small_matches=2, wide_matches=2, selections=selections)


def expected():
    cases = [parse(line) for line in locked(SOURCE, GOLDENS).splitlines()]
    records = {case['case_id']: case for case in cases}
    check(len(records) == len(cases) == 29 and not set(MODES) & records.keys(), 'மூல வழக்குகள்')
    records.update(dict.fromkeys(MODES, cases[0]))
    return records


def answers(stream):
    pending = expected()
    replies = {}
    for line in stream:
        row = parse(line)
        check(type(row) is dict and row.keys() == {'case_id', 'calculation_day', 'target_day', 'answer'},
              'முடிவுப் புலங்கள்')
        name = row['case_id']
        check(type(name) is str and name in pending, ('நகல் அல்லது அயல் வழக்கு', name))
        want = pending.pop(name)
        for field in ('calculation_day', 'target_day'):
            check(type(row[field]) is int and row[field] == want[field], ('உள்ளீட்டு நாள்', name, field))
        answer = row['answer']
        check(type(answer) is dict and answer.keys() == FIELDS.keys(), ('ஐந்து புலங்கள் தேவை', name))
        for field, kind in FIELDS.items():
            check(type(answer[field]) is kind and answer[field] == want['expected'][field],
                  ('விடை வேறுபாடு', name, field, answer[field], want['expected'][field]))
        replies[name] = answer
    check(not pending, ('விடுபட்ட வழக்குகள்', sorted(pending)))
    check(all(replies[m] == replies['cold'] for m in MODES), 'மீள்பயன்பாடு அல்லது மீட்பில் வேறுபாடு')
    return dict(rows=len(replies), primary=29, controls=4, fields_checked=5*len(replies),
                years=sorted({a['year_number'] for a in replies.values()}), differences=0)


def main():
    check(len(sys.argv) == 4, 'பயன்பாடு python3 audit54.py fixtures.json ranks.csv actual.jsonl')
    with open(sys.argv[2], encoding='utf-8', newline='') as table:
        rank = ranks(sys.argv[1], table)
    with open(sys.argv[3], encoding='utf-8') as lines:
        results = answers(lines)
    print(json.dumps(dict(rank=rank, answers=results, golden_sha256=GOLDENS,
                          fixtures_sha256=FIXTURES), sort_keys=True, ensure_ascii=False))


if __name__ == '__main__':
    main()
