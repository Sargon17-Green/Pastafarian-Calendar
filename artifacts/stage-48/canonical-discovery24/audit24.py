#!/usr/bin/env python3
"""கட்டம் 48 — நிழல் வரிசையும் மீதி நிலைகளின் சுயாதீனத் தரவரிசையும்."""
import csv
import hashlib
import json
import re
import sys
from collections import Counter
from functools import cache, lru_cache
from pathlib import Path

M = 2**127 - 1
FIXTURES = 'de621f0fb52ef3436d4d9b30f6c084a2b011c8e20fe45a687b3c720fa73c0e05'
SMALL = ((2, 2), (2, 3), (3, 2), (2, 2, 2), (4, 4), (4, 4, 4))
REAL = ((6, 123, 123), (123, 123, 6), (4, 4, 121, 123))


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def distinct(items):
    result = dict(items)
    check(len(result) == len(items), 'நகல் JSON விசை')
    return result


def reject(value):
    raise ValueError(('முழு எண் தேவை', value))


def parse(text):
    return json.loads(text, object_pairs_hook=distinct, parse_float=reject, parse_constant=reject)


def stream_for(seed):
    order, bowls = seed['order'], seed['bowls']
    successor = order[(order.index(4)+1) % len(order)]
    first = ((bowls[3]+32+181)**2 + 179*bowls[successor-1] + 32) % M or M
    d = ((first+32+194)**2 + 193*first + 197*bowls[5]) % M or M
    return first, 1 if d % 2 else -1


def draw(first, step, count):
    # அடிமானம் M இல் முதல் பதில் குறைந்த இடமதிப்பில் உள்ளது.
    space, ticket, i = 1, 0, 0
    while space < count:
        ticket += ((first-1+i*step) % M)*space
        space *= M
        i += 1
    limit = space-space % count
    skipped = 0 if ticket < limit else (space-ticket if step > 0 else ticket-limit+1)
    accepted = (ticket+skipped*step) % space
    check(accepted < limit, 'தேர்வு வளையம்')
    return accepted % count + 1, skipped


def shadow(lengths, first, step):
    remaining = list(lengths)
    m = len(lengths)
    seq = []
    for p in range(sum(lengths)):
        start = ((first-1+p*step) % M) % m
        index = min((j for j, v in enumerate(remaining) if v), key=lambda j: (j-start) % m)
        remaining[index] -= 1
        seq.append(index+1)
    return seq


@lru_cache(maxsize=9)
def model(lengths):
    # மாதம் முதல் முறையாகத் தோன்றுவதற்கு முன்னர் அதற்கு முந்தியவை
    # திறந்திருக்க வேண்டும். கடைசியாகத் தோன்றும்போது அவை முடிந்திருக்க வேண்டும்.
    def branches(rem):
        for i, value in enumerate(rem):
            if not value:
                continue
            if value == lengths[i] and i and rem[i-1] == lengths[i-1]:
                continue
            if value == 1 and i and rem[i-1]:
                continue
            yield i+1, rem[:i]+(value-1,)+rem[i+1:]

    @cache
    def ways(rem):
        if not any(rem):
            return 1
        return sum(ways(next_rem) for _, next_rem in branches(rem))

    def rerank(word):
        q, rem = 1, lengths
        for x in word:
            for symbol, after in branches(rem):
                if symbol == x:
                    rem = after
                    break
                if symbol > x:
                    return None
                q += ways(after)
            else:
                return None
        return q if not any(rem) else None

    return ways(lengths), rerank


def verify(lengths, first_value, step, ghost, prod):
    lengths = tuple(lengths)
    check(all(type(v) is int for v in lengths) and lengths in SMALL+REAL, 'மாத நீளங்கள்')
    check(type(first_value) is int and 1 <= first_value <= M
          and type(step) is int and step in (-1, 1), 'பதில் தொடர்')
    counts = dict(enumerate(lengths, 1))
    for word in (ghost, prod):
        check(type(word) is list and len(word) == sum(lengths)
              and all(type(v) is int for v in word) and Counter(word) == counts,
              'மாத அடையாளம், எண்ணிக்கை அல்லது வகை தவறு')
    check(ghost == shadow(lengths, first_value, step), 'நிழல் வரிசை பொருந்தவில்லை')
    count, rerank = model(lengths)
    rank, skips = draw(first_value, step, count)
    check(rerank(prod) == rank, 'உற்பத்தித் தரவரிசை பொருந்தவில்லை')
    first_ok = list(dict.fromkeys(ghost)) == list(counts)
    last_ok = list(dict.fromkeys(reversed(ghost))) == list(reversed(counts))
    ghost_rank = rerank(ghost)
    check((ghost_rank is not None) == (first_ok and last_ok), 'தோற்ற வரிசை முரண்பாடு')
    check((ghost_rank == rank) == (ghost == prod), 'தரவரிசை முரண்பாடு')
    status = 'illegal' if ghost_rank is None else ('match' if ghost == prod else 'wrong_rank')
    return dict(count=count, rank=rank, ghost_rank=ghost_rank, rejected_steps=skips,
                status=status, first_ok=first_ok, last_ok=last_ok)


def summarize(records):
    totals = Counter(x['status'] for x in records)
    return dict(rows=len(records), illegal=totals['illegal'], wrong_rank=totals['wrong_rank'],
                match=totals['match'], differences=len(records)-totals['match'],
                first_failures=sum(not x['first_ok'] for x in records),
                last_failures=sum(not x['last_ok'] for x in records),
                rejected_steps=sum(x['rejected_steps'] for x in records))


def integer(token):
    check(re.fullmatch(r'-?[1-9][0-9]*', token), ('முழு எண் பிழை', token))
    return int(token)


def ranks(stream):
    reader = csv.reader(stream, strict=True)
    check(next(reader, None) == ['id', 'first_value', 'step', 'ghost', 'prod'], 'CSV தலைப்பு')
    keys = {(i, first, step) for i in range(1, len(SMALL)+1)
            for first in (*range(1, 65), M-2, M-1, M) for step in (-1, 1)}
    records = []
    for row in reader:
        check(len(row) == 5, ('CSV புல எண்ணிக்கை', reader.line_num))
        key = i, first, step = tuple(map(integer, row[:3]))
        check(key in keys, ('நகல் அல்லது கூடுதல் வரிசை', key))
        keys.remove(key)
        ghost, prod = [list(map(integer, v.split(':'))) for v in row[3:]]
        records.append(verify(SMALL[i-1], first, step, ghost, prod))
    check(not keys and len(records) == 804, ('விடுபட்ட வரிசை', len(keys)))
    return summarize(records)


def actual(raw, stream):
    check(hashlib.sha256(raw).hexdigest() == FIXTURES, 'உறைந்த உள்ளீடு மாறியது')
    expected = {(s['id'], lengths): stream_for(s) for s in parse(raw)['sauces'] for lengths in REAL}
    records = []
    for text in stream:
        row = parse(text)
        check(type(row) is dict and row.keys() == {'seed', 'lengths', 'first_value', 'step', 'ghost', 'prod'},
              'தேர்வுப் புலங்கள்')
        check(type(row['seed']) is str and type(row['lengths']) is list
              and all(type(v) is int for v in row['lengths']), 'தேர்வின் வகை')
        key = seed, lengths = row['seed'], tuple(row['lengths'])
        check(key in expected, ('நகல் அல்லது கூடுதல் தேர்வு', key))
        first, step = row['first_value'], row['step']
        check((first, step) == expected.pop(key), ('கிண்ணம் 4 முத்திரை 32', key))
        rec = verify(lengths, first, step, row['ghost'], row['prod'])
        records.append(dict(seed=seed, lengths=lengths, **rec))
    check(not expected and len(records) == 6, 'விடுபட்ட தேர்வு')
    result = summarize(records)
    check(result['differences'] > 0, 'நேரடித் தேர்வுகளில் எதிர்சான்று இல்லை')
    return dict(**result, cases=sorted(records, key=lambda x: (x['seed'], x['lengths'])))


def main():
    check(len(sys.argv) == 4, 'பயன்பாடு python3 audit24.py fixtures.json ranks.csv actual.jsonl')
    fixture, csv_path, jsonl_path = map(Path, sys.argv[1:])
    with csv_path.open(encoding='utf-8', newline='') as stream:
        rank = ranks(stream)
    with jsonl_path.open(encoding='utf-8') as stream:
        selection = actual(fixture.read_bytes(), stream)
    print(json.dumps(dict(rank=rank, selection=selection), ensure_ascii=False, sort_keys=True))


if __name__ == '__main__':
    main()
