#!/usr/bin/env python3
"""கட்டம் 51 — பழைய அளவீடுகளையும் ஒவ்வொரு நாளின் புதிய மாத நாளையும் சரிபார்."""
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'stage-50/canonical-discovery25'))
import audit25 as old
from audit25 import check, integer, parse

PREVIOUS = '74590309c01750ae3d81d2e8a359db1c98a9bf5711e797797cac315597f13c33'
FIELDS = old.FIELDS + ['patched']


def csv_rows(raw):
    lines = raw.splitlines(keepends=True)
    check(len(lines) == 5361 and lines[0] == b'i,p,m,guess,expected,patched\n', 'CSV தலைப்பு அல்லது அளவு')
    # புதிய இறுதிப் புலத்தை மட்டும் அகற்றி முந்தைய பதிவுகளின் பைட்டுகளை ஒப்பிடுக.
    prior = bytearray(b'i,p,m,guess,expected\n')
    for line in lines[1:]:
        check(line.count(b',') == 5 and line.endswith(b'\n'), 'CSV புல எண்ணிக்கை அல்லது வரி முடிவு')
        prior.extend(line.rsplit(b',', 1)[0]+b'\n')
        yield dict(zip(FIELDS, map(integer, line[:-1].decode().split(','))))
    check(hashlib.sha256(prior).hexdigest() == PREVIOUS, 'முந்தைய CSV பைட்டுகள் மாறின')


def audit(inputs, rows, total):
    # ஒவ்வொரு இலக்கிற்கும் உறையவைத்த தொடக்கப் பகுதியை நேரடியாக எண்ணுக.
    # கட்டம் 50 தணிக்கை இதே விளைவை மாதவாரியான இடப் பட்டியலிலிருந்து உறுதிசெய்கிறது.
    pending = {(i, p) for i, (word, _, _) in enumerate(inputs, 1) for p in range(1, len(word)+1)}
    prior = []
    first = last = gaps = 0
    for row in rows:
        check(type(row) is dict and row.keys() == set(FIELDS)
              and all(type(v) is int for v in row.values()), 'பதிவின் புலம் அல்லது வகை')
        key = i, p = row['i'], row['p']
        check(key in pending, ('நகல் அல்லது கூடுதல் நாள்', key))
        pending.remove(key)
        word, lengths, _ = inputs[i-1]
        m = word[p-1]
        day = word[:p].count(m)
        check(m == row['m'] and day == row['patched'] == row['expected'],
              ('மாதம் அல்லது மாத நாள் முரண்பாடு', row, m, day))
        if p == 1:
            check(day == 1, ('முதல் நாள்', i))
            first += 1
        if p == len(word):
            check(day == lengths[m-1], ('இறுதி நாள்', i))
            last += 1
        if day > 1 and word[p-2] != m:
            check(row['guess'] != day, ('இடைவெளிக்குப் பின் மறுதோற்றம்', key))
            gaps += 1
        prior.append({name: row[name] for name in old.FIELDS})
    check(not pending and first == last == len(inputs), ('விடுபட்ட நாட்கள்', len(pending)))
    legacy = old.audit(inputs, prior, total)
    check(gaps == legacy['after_gap'] > 0, 'இடைவெளிக்குப் பின் மறுதோற்ற எண்ணிக்கை')
    return dict(rows=len(prior), first=first, last=last, after_gap=gaps,
                corrected=legacy['differences'], unchanged=legacy['matches'],
                patched_differences=0, legacy=legacy)


def main():
    check(len(sys.argv) == 4, 'பயன்பாடு python3 audit_patch25.py fixtures.json ranks.csv actual.jsonl')
    small, full = old.sources(sys.argv[1])
    rank = audit(small, csv_rows(Path(sys.argv[2]).read_bytes()), 5360)
    with open(sys.argv[3], encoding='utf-8') as stream:
        selection = audit(full, map(parse, stream), 1512)
    print(json.dumps(dict(rank=rank, selection=selection, previous_csv_sha256=PREVIOUS),
                     sort_keys=True, ensure_ascii=False))


if __name__ == '__main__':
    main()
