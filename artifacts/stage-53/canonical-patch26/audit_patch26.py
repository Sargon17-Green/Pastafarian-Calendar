#!/usr/bin/env python3
"""கட்டம் 53 — தொடக்க ஆண்டைச் சாராத தேடல், திறப்பைத் தவிர்த்து மூடலைச் சேர்த்தல்."""
import hashlib
import json
import sys
from bisect import bisect_left
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'stage-52/canonical-discovery26'))
import audit26 as old
from audit26 import check, integer, parse

PREVIOUS = '1a50176bfd08eb8c2410cee61b26cf38ba7b003c4b233efca42160e2bb09f3af'
FIELDS = old.FIELDS + ['patched']


def csv_rows(raw):
    lines = raw.splitlines(keepends=True)
    check(len(lines) == 63312 and lines[0] == b'label,anchor,t,legacy,correct,patched\n',
          'CSV தலைப்பு அல்லது அளவு')
    prior = hashlib.sha256(b'label,anchor,t,legacy,correct\n')
    for line in lines[1:]:
        check(line.endswith(b'\n') and line.count(b',') == 5, 'CSV புல எண்ணிக்கை')
        prior.update(line.rsplit(b',', 1)[0]+b'\n')
        label, *numbers = line[:-1].decode().split(',')
        yield dict(zip(FIELDS, [label, *map(integer, numbers)]))
    check(prior.hexdigest() == PREVIOUS, 'கட்டம் 52 பதிவுகளின் பைட்டுகள் மாறின')


def audit(groups, rows, probes=False):
    closes = {label: [k for _, _, k in years] for label, years in groups.items()}
    fixed = {label: 0 for label in groups}
    same = {label: 0 for label in groups}

    def checked():
        for row in rows:
            check(type(row) is dict and row.keys() == set(FIELDS) and type(row['label']) is str
                  and all(type(row[key]) is int for key in FIELDS[1:]), 'பதிவின் புலம் அல்லது வகை')
            label, t = row['label'], row['t']
            check(label in groups, ('அறியாத தொகுதி', label))
            # இலக்கு நாளுக்குச் சமமான அல்லது அதற்குப் பிந்தைய முதல் மூடல் நாளைக் கண்டறிக.
            i = bisect_left(closes[label], t)
            check(i < len(groups[label]), ('கடைசி மூடலுக்கு அப்பால்', row))
            yr, opening, closing = groups[label][i]
            check(opening < t <= closing and row['patched'] == row['correct'] == yr,
                  ('திருத்தப்பட்ட ஆண்டு அல்லது எல்லை முரண்பாடு', row))
            if row['legacy'] != yr:
                check(t == closing and i+1 < len(groups[label]), ('பகிராத எல்லை மாறியது', row))
                fixed[label] += 1
            else:
                same[label] += 1
            yield {name: row[name] for name in old.FIELDS}

    # முந்தைய தனிக் கணக்கு ஒவ்வொரு (தொகுதி, தொடக்கம், இலக்கு) விசையையும்
    # சரியாக ஒரு முறை பார்க்கிறது. பழைய நடை முடிவும் அப்படியே இருக்க வேண்டும்.
    prior = old.audit(groups, checked(), probes)
    expected = {'real': 1, 'synthetic': 2} if probes else {'real': 3, 'synthetic': 10}
    check(fixed == expected and sum(fixed.values()) == prior['differences'], 'திருத்த எண்ணிக்கை')
    check(sum(same.values())+sum(fixed.values()) == prior['rows'], 'மொத்த எண்ணிக்கை')
    return dict(rows=prior['rows'], corrected=sum(fixed.values()), unchanged=sum(same.values()),
                corrected_by_group=fixed, unchanged_by_group=same, patched_differences=0)


def main():
    check(len(sys.argv) == 4, 'பயன்பாடு python3 audit_patch26.py fixtures.json ranks.csv actual.jsonl')
    # இக்கட்டத்தின் ஒரே உள்ளீடு கட்டம் 37 இல் உறையவைத்த ஆண்டு எல்லைகள்.
    groups = old.years()
    rank = audit(groups, csv_rows(Path(sys.argv[2]).read_bytes()))
    with open(sys.argv[3], encoding='utf-8') as stream:
        selection = audit(groups, map(parse, stream), probes=True)
    print(json.dumps(dict(rank=rank, selection=selection, previous_csv_sha256=PREVIOUS,
                          years_sha256=old.SHA256), ensure_ascii=False, sort_keys=True))


if __name__ == '__main__':
    main()
