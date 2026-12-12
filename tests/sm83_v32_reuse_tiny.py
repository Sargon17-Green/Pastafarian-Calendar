# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ፍትነተ ዕቀት በኵሉ ምርጫ ዘዝክር ወብዜተ ክልኤ ወገን በቀጥታ።"""
import json
import sys
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import accumulate
from math import comb, factorial
from pathlib import Path

from sm83_v32_crt_sweep import PROJECT, check
from sm83_v32_hierarchy_tiny import event_count
from sm83_v32_join_plan import schedule
from sm83_v32_reuse_flow import savings
from sm83_v32_share_tiny import cases


JOIN_TINY = 'd616286e43059d6b52489d307786b68f57259056d927307b8b86c1d529b8e44c'
SLOTS = range(5)


def side(s, lengths, p):
    y = list(accumulate((a-1 for a in lengths), initial=s))
    sums = [0]*len(lengths)
    row, events = [], []
    zeros = 0
    for d in range(y[-2]+1):
        value = 0
        for j, length in enumerate(lengths):
            if d > y[j]:
                continue
            before = sums[j]
            sums[j] = (before+value) % p if j else 1
            k, x = length-2, y[j]-d
            c = comb(x+k, k) % p
            key = (k, x) if c > 1 and sums[j] > 1 else None
            # ዘይሐልፍ ድምር ለተከታታይ ግብራት በአሐዱ j ባሕቲቱ።
            take = j if j and 0 < d <= y[j-1] and before else 0
            keep = j if j and d < y[j-1] and sums[j] else 0
            zeros += bool(j and d < y[j-1] and not sums[j])
            events.append((key, take, keep))
            value = sums[j]*c % p
        row.append(value*pow(factorial(y[-1]-d), -1, p) % p)
    check(len(events) == sum(y[:-1])+len(lengths), 'E_VISITS')
    return y[-1], row, tuple(events), zeros


def exhaustive(events, capacity):
    # ለነፍስ ወከፍ ምልክት አሐዱ ቢት። ኢይጠቀም በክፍላተ ጊዜ።
    remaining = Counter(key for key, _, _ in events if key)
    bits = {key: 1 << i for i, key in enumerate(remaining)}
    offset = len(bits)
    scores = {0: 0}
    for key, take, keep in events:
        c = bits.get(key, 0)
        incoming = (1 << (offset+take)) if take else 0
        outgoing = (1 << (offset+keep)) if keep else 0
        if c:
            remaining[key] -= 1
            if remaining[key]:
                outgoing |= c
        after = {}
        for held, score in scores.items():
            value = score+16*bool(held & c)+32*bool(held & incoming)
            # እምዘተዐቀበ ወእምዘተረክበ ሕረይ ኵሎ ክፍለ እስከ ወሰን።
            available = (held & ~(incoming | c)) | outgoing
            mask = available
            while True:
                if mask.bit_count() <= capacity and value > after.get(mask, -1):
                    after[mask] = value
                if not mask:
                    break
                mask = (mask-1) & available
        scores = after
    check(len(scores) == 1 and 0 in scores, 'E_RELEASE')
    return scores[0]


@lru_cache(None)
def audit(events):
    last, sums, intervals = {}, {}, []
    reads = 0
    for i, (key, take, keep) in enumerate(events):
        if key:
            reads += 1
            if key in last:
                intervals.append((last[key], i, 16))
            last[key] = i
        if take:
            intervals.append((sums.pop(take), i, 32))
        if keep:
            check(keep not in sums, 'E_DOUBLE')
            sums[keep] = i
    check(not sums, 'E_PREFIX')
    intervals.sort()
    links = sum(w == 32 for _, _, w in intervals)
    possible = sum(w for _, _, w in intervals)
    optimum = tuple(exhaustive(events, r) for r in SLOTS)
    check(0 == optimum[0] <= optimum[-1] <= possible
          and tuple(sorted(optimum)) == optimum, 'E_ORDER')
    for r, saved in enumerate(optimum):
        check(saved == savings(len(events), intervals, r), ('E_FLOW', r, saved, events))
    return reads, links, possible, optimum


def join(s, lengths, u, p, expected, trace):
    y, a, left, z1 = side(s, lengths[:u], p)
    z, b, right, z2 = side(0, lengths[u:][::-1], p)
    coefficients = [0]*(len(a)+len(b)-1)
    for i, x in enumerate(a):
        for j, t in enumerate(b):
            coefficients[i+j] += x*t
    residue = sum(t*factorial(y+z-i) for i, t in enumerate(coefficients)) % p
    check(residue == expected % p, 'E_EVENT_COUNT')
    if trace is not None:
        # ማኅተም በሥርዓተ JOIN ዘ2 B ወ6 B።
        raw = b''.join(t.to_bytes(2, 'little') for t in a+b)
        raw += b''.join(t.to_bytes(6, 'little') for t in coefficients)
        words, spare, *_ = schedule(len(a), len(b))
        cells = len(left)+len(right)
        fields = [p, u, len(a), len(b), cells, cells-len(a)-len(b), words, spare, residue, residue]
        trace.update((str(fields)+' '+sha256(raw).hexdigest()+'\n').encode('ascii'))
    return left, right, z1+z2


def main():
    output, = map(Path, sys.argv[1:])
    trace, profiles = sha256(), sha256()
    inputs = checks = sides = zeros = cells = reads = links = possible = 0
    totals = [0]*len(SLOTS)
    samples = [(s, lengths, range(1, len(lengths)), (5779, 65521), True)
               for s, lengths in cases() if len(lengths) >= 2]
    samples += [(3, (2, 2, 5, 4, 3, 2), (5,), (47051,), False),
                (2, (3, 3, 3, 3, 3, 2), (5,), (5779,), False)]
    for s, lengths, cuts, primes, prior in samples:
        expected = event_count(s, lengths, s+sum(lengths))
        inputs += 1
        for u in cuts:
            for p in primes:
                left, right, skipped = join(s, lengths, u, p, expected, trace if prior else None)
                zeros += skipped
                checks += 1
                for events in (left, right):
                    count, carried, upper, saved = audit(events)
                    reads += count
                    links += carried
                    possible += upper
                    sides += 1
                    cells += len(events)
                    for r, score in enumerate(saved):
                        totals[r] += score
                    profiles.update(f'{s} {lengths} {u} {p} {events} {saved}\n'.encode('ascii'))
    check(trace.hexdigest() == JOIN_TINY, 'E_JOIN_TINY')
    check(zeros and possible > 32*links and all(x < y for x, y in zip(totals, totals[1:])),
          'E_COVERAGE')
    base = 16*reads+32*links
    rows = [dict(words=r, savedT=value, remainingT=base-value) for r, value in enumerate(totals)]
    unique = audit.cache_info().currsize
    report = dict(projectID=PROJECT, schema='sm83-v32-reuse-tiny-v1', result='PASS',
                  inputs=inputs, cutPrimePairs=checks, sides=sides, cells=cells,
                  joinTinySHA256=trace.hexdigest(), profilesSHA256=profiles.hexdigest(),
                  uniqueSchedules=unique, comparisons=unique*len(SLOTS),
                  sideCapacityPairs=sides*len(SLOTS),
                  activeReads=reads, prefixLinks=links, zeroLinksSkipped=zeros,
                  unlimitedSavedT=possible, profiles=rows,
                  targetNativeExecuted=False, fullStageAccepted=False)
    output.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(inputs, checks, sides, zeros, totals)


if __name__ == '__main__':
    main()
