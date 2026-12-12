#!/usr/bin/env python3
"""கட்டம் 47 — பட்டியலின் பைட்டுகள், சேர்த்தல்–விலக்கல் மீள்தரவரிசை, திசை வளையம்."""
import hashlib
import io
import json
import sys
from math import comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'stage-46/canonical-discovery23'))
from audit23 import FIXTURES, M, check, counts, parse, ranks, select_months

CSV = '3a40387503cfb471c62d7c9258bd6964979c511cc77bacc4fe65d6bd0e8e3412'


def cumulative(t, slots):
    # 0..119 வரம்பிலுள்ள இலக்கங்களின் கூட்டுத்தொகை t ஐத் தாண்டாத
    # வரிசைகளின் எண்ணிக்கை. ஒரு கட்டுப்பாடற்ற மீதி இலக்கம் சேர்க்கப்படுகிறது.
    if t < 0:
        return 0
    if t >= 119*slots:
        return 120**slots
    return sum((-1)**j * comb(slots, j) * comb(t-120*j+slots, slots)
               for j in range(1+t//120))


def rerank(d, k, parts):
    check(type(parts) is list and len(parts) == k
          and all(type(x) is int and 4 <= x <= 123 for x in parts)
          and sum(parts) == d, ('மாத நீளங்கள் தவறு', d, k))
    rest = d-4*k
    q = 1
    for slots, length in zip(range(k-1, -1, -1), parts):
        # தற்போதைய இலக்கத்தைவிடச் சிறியவற்றுக்கான பின்னொட்டுகள் அனைத்தும்.
        new = rest-(length-4)
        q += cumulative(rest, slots)-cumulative(new, slots)
        rest = new
    return q


def draw(seed, seal, n):
    b = seed['bowls']
    order = seed['order']
    successor = dict(zip(order, order[1:]+order[:1]))[3]
    first = ((b[2]+181+seal)**2 + 179*b[successor-1]+seal-1) % M
    direction = ((first+1+194+seal)**2 + 193*(first+1) + 197*b[5]-1) % M + 1
    step = 1 if direction % 2 else -1
    # பூஜ்யத்திலிருந்து எண்ணிய முதல் சீட்டு குறைந்த இடமதிப்பில் உள்ளது.
    width, space = 1, M
    while space < n:
        width += 1
        space *= M
    ticket = 0
    for i in reversed(range(width)):
        ticket = ticket*M + ((first+i*step) % M)
    # திசைப்படி வளையத்தில் முதல் செல்லுபடியான சீட்டுக்கான துல்லியத் தொலைவு.
    last = space-space % n-1
    skipped = 0 if ticket <= last else (space-ticket if step == 1 else ticket-last)
    accepted = (ticket+step*skipped) % space
    check(accepted <= last, 'தேர்வு வரம்பு')
    return 1+accepted % n, skipped, width


def expected(fx, sizes):
    keys = {(d, k, None, None) for d, k in sizes}
    total = sizes[2984, 47]
    keys.update((2984, 47, None, q) for q in (1, 2, total//2, total-1, total))
    selections = []
    for s in fx['sauces']:
        for year in fx['years']:
            d = year['gate_days'][-1] - year['gate_days'][0]
            lo = (d+122)//123
            rank, a, _ = draw(s, 30, 48-lo)
            k = lo+rank-1
            check((k, rank, a) == select_months(s, d), 'முத்திரை 30 முரண்பாடு')
            q, b, width = draw(s, 31, sizes[d, k])
            keys.add((d, k, s['id'], q))
            selections.append(dict(seed=s['id'], d=d, k=k, month_rank=rank, q=q,
                                   width=width, rejected30=a, rejected31=b))
    check(len(sizes) == 282 and len(keys) == 291, 'குடும்ப அல்லது தேர்வு எண்ணிக்கை')
    return keys, selections


def actual(fx, stream, sizes):
    keys, selections = expected(fx, sizes)
    for text in stream:
        row = parse(text)
        check(type(row) is dict and row.keys() == {'d', 'k', 'count', 'seed', 'q', 'parts', 'prod'},
              'தேர்வுப் புலங்கள்')
        check(all(type(row[f]) is int for f in ('d', 'k', 'count'))
              and type(row['seed']) in (str, type(None)) and type(row['q']) in (int, type(None)),
              'தேர்வுப் புல வகை')
        key = d, k, seed, q = row['d'], row['k'], row['seed'], row['q']
        check(key in keys, ('நகல், கூடுதல் அல்லது தவறான தேர்வு', key))
        keys.remove(key)
        check(row['count'] == sizes[d, k], ('குடும்ப அளவு', key))
        parts, prod = row['parts'], row['prod']
        if q is None:
            check(parts is None and prod is None, ('எண்ணிக்கையில் தேவையற்ற பட்டியல்', key))
        else:
            check(1 <= q <= sizes[d, k] and rerank(d, k, parts) == q
                  and rerank(d, k, prod) == q and parts == prod, ('மீள்தரவரிசை முரண்பாடு', key))
    check(not keys, ('விடுபட்ட பதிவு', len(keys), next(iter(keys), None)))
    return dict(families=len(sizes), probes=5, selections=selections, reranked=9, production_matches=9)


def main():
    check(len(sys.argv) == 4, 'பயன்பாடு python3 audit_patch23.py fixtures.json ranks.csv actual.jsonl')
    fixture, csv_path, jsonl_path = map(Path, sys.argv[1:])
    raw = fixture.read_bytes()
    check(hashlib.sha256(raw).hexdigest() == FIXTURES, 'உறையவைத்த உள்ளீடு மாறியது')
    data = csv_path.read_bytes()
    check(hashlib.sha256(data).hexdigest() == CSV, 'முந்தைய பட்டியலின் பைட்டுகள் மாறின')
    sizes = counts()
    lists = ranks(io.StringIO(data.decode(), newline=''), sizes)
    with jsonl_path.open(encoding='utf-8') as stream:
        result = actual(parse(raw), stream, sizes)
    result.update(lists=lists, rows=sum(r['rows'] for r in lists), csv_sha256=CSV)
    print(json.dumps(result, sort_keys=True, ensure_ascii=False))


if __name__ == '__main__':
    main()
