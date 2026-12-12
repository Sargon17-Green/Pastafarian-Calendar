# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ንባበ c(k,x) በተራ ዘd ወበኵሉ ተራ ዘይሕሉ ቅደም ወተከተለ R።"""
from collections import deque
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import json
import sys


PROJECT = 'PC-BRANCH-SM83-ASSEMBLY-GEEZ'
BASE = '40f284f669928e0da9497762a1a97f6d7d4fa823daa3b3362b711abb9b039a94'
PAIR = '8b9e4ce5b25a09a4e491ca897a873c65909dced1339884251ad32697caa3cc4e'
LIMIT = 8426880000


def check(ok, code):
    if not ok:
        raise ValueError(code)


def read(path, digest):
    raw = path.read_bytes()
    check(sha256(raw).hexdigest() == digest, 'E_SOURCE')
    data = json.loads(raw)
    check(data['projectID'] == PROJECT, 'E_PROJECT')
    return data


def sweep(y):
    for d in range(y[-2], -1, -1):
        for j in range(len(y)-2, -1, -1):
            if d > y[j]:
                break
            yield j, y[j]-d


def intervals(v, y, events):
    # ቦታ ዘተዐቀበ እምንባብ እስከ ቀጣሊ ንባብ ዘአሐዱ (k,x)።
    last, spans = {}, []
    progress = [0]*len(v)
    for t, (j, x) in enumerate(events):
        check(x == progress[j] <= y[j], 'E_HORIZONTAL')
        check(j+1 == len(v) or progress[j+1] > x+v[j], 'E_VERTICAL')
        progress[j] += 1
        key = v[j]-1, x
        if key in last:
            start, before = last[key]
            check(before == j+1 and t-start >= v[j]+1, 'E_DISTANCE')
            spans.append((start, t))
        last[key] = t, j
    check(progress == [a+1 for a in y[:-1]], 'E_COMPLETE')
    check(sum(progress) == len(last)+len(spans), 'E_COUNT')
    return spans


def greedy(spans, slots):
    # በተራ ዘd ኵሉ ዕቀት ዘአሐዱ ርኅቀት በd። ዘቀደመ ይፍጸም ቅድሚያ።
    held = deque()
    n = high = 0
    for start, end in spans:
        while held and held[0] <= start:
            held.popleft()
        if len(held) < slots:
            held.append(end)
            n += 1
            high = max(high, len(held))
    return n, high


def projection(v, y, slots):
    # እስከ ፍጻሜ ዘ(j+1,x+v_j) ገና ይደሉ ዕቀተ ዘ(j+1,x) ለ(j,x)።
    # ለኵሉ v_j+1 ተከታታይ መነሻት አሐዱ ጊዜ ዘይሳተፉ።
    count = 0
    for j in range(len(v)-1):
        if v[j] == v[j+1]:
            turns, rest = divmod(y[j]+1, v[j]+1)
            count += turns*min(slots, v[j]+1) + min(slots, rest)
    return count


def orders(v, y):
    # ለንኡሳን ኵሉ ሕጋዊ ተራ።
    used = [0]*len(v)
    order = []

    def visit():
        if len(order) == sum(y[:-1])+len(v):
            yield tuple(order)
            return
        for j, x in enumerate(used):
            if x <= y[j] and (j+1 == len(v) or used[j+1] > x+v[j]):
                order.append((j, x))
                used[j] += 1
                yield from visit()
                used[j] -= 1
                order.pop()

    yield from visit()


def tiny():
    small = [((2, 2, 2), 0), ((2, 2, 2), 1), ((3, 3, 3), 0),
             ((3, 2, 2), 0), ((2, 2, 3), 0), ((2, 2, 2, 2), 0)]
    tests = plans = subsets = sweeps = 0
    for v, s in small:
        y = list(accumulate(v, initial=s))
        diag = tuple(sweep(y))
        for events in orders(v, y):
            plans += 1
            edges = intervals(v, y, events)
            best = [0]*(len(edges)+1)
            for mask in range(1 << len(edges)):
                delta = [0]*len(events)
                for i, (start, end) in enumerate(edges):
                    if mask >> i & 1:
                        delta[start] += 1
                        delta[end] -= 1
                peak = max(accumulate(delta))
                best[peak] = max(best[peak], mask.bit_count())
                subsets += 1
            sweeps += events == diag
            for k, actual in enumerate(accumulate(best, max)):
                check(actual <= projection(v, y, k), 'E_PROJECTED')
                if events == diag:
                    check(greedy(edges, k)[0] == actual, 'E_GREEDY')
                tests += 1
    check(sweeps == len(small), 'E_SWEEP')
    return dict(cases=len(small), orders=plans, subsets=subsets, checks=tests)


def profile(lengths, reverse):
    v = [a-1 for a in (lengths[::-1] if reverse else lengths)]
    y = list(accumulate(v, initial=0))
    spans = intervals(v, y, sweep(y))
    check(all(a[0] < b[0] and a[1] < b[1] for a, b in zip(spans, spans[1:])), 'E_FIFO')
    check(len(spans) == projection(v, y, 123), 'E_ALL')
    n, high = greedy(spans, len(spans))
    check(n == len(spans) and greedy(spans, high-1)[0] < n, 'E_PEAK')
    cells = sum(y[:-1])+len(v)
    fill = y[-1]+1+sum(y[j]+1 for j in range(len(v))
                       if j+1 == len(v) or v[j] != v[j+1])
    digest = sha256(''.join(f'{s} {t}\n' for s, t in spans).encode('ascii')).hexdigest()
    return dict(mode='mirror' if reverse else 'direct', cells=cells, fill=fill,
                distinct=cells-n, possibleHits=n, peakSlots=high,
                peakTwoBytePayload=2*high, spanSHA256=digest), spans, v, y


def main():
    base, pair, out = map(Path, sys.argv[1:])
    full, = [r for r in read(base, BASE)['full'] if r['tag'] == 'L5778']
    old = read(pair, PAIR)
    check(full['S'] == 0 and full['L'] == [123]*46+[120], 'E_DOMAIN')
    check(old['budgetT'] == LIMIT and old['result'] == 'PASS', 'E_PRIOR')
    prior, = [r for r in old['rows'] if r['tag'] == 'L5778']
    lower = prior['floors']['noR']['lowerT']
    crt = prior['crtLowerT']
    check(lower+crt == prior['noRwithCRT'] == 10999204791, 'E_PRICE')
    reports = [profile(full['L'], rev) for rev in (False, True)]
    max_slots = max(data['peakSlots'] for data, *_ in reports)
    rows = {}

    def compute(k):
        if k in rows:
            return rows[k]
        exact, upper = [], []
        for data, spans, v, y in reports:
            exact.append(greedy(spans, k)[0])
            upper.append(projection(v, y, k))
            check(exact[-1] <= upper[-1] <= len(spans), 'E_BOUNDS')

        def scaled(counts):
            # T_q ≥ 8b(cells+fill)። ትርፍ ≤ 8b·s ለበበq።
            ratio = max(Fraction(s, data['cells']+data['fill'])
                        for s, (data, *_) in zip(counts, reports))
            return lower+crt-int(lower*ratio)

        result = dict(slots=k, sweepHits=exact, anyOrderMaxHits=upper,
                      sweepLowerT=scaled(exact), anyOrderLowerT=scaled(upper))
        rows[k] = result
        return result

    for k in [0, 1, 2, 3, 4, 8, 16, 32, 64, 122, 123, 128, 256, 512, 1024,
              2048, 4096, max_slots]:
        compute(k)
    last = {}
    for metric in ('sweepLowerT', 'anyOrderLowerT'):
        lo, hi = 0, max_slots
        while hi-lo > 1:
            mid = (hi+lo)//2
            if compute(mid)[metric] > LIMIT:
                lo = mid
            else:
                hi = mid
        check(compute(lo)[metric] > LIMIT >= compute(hi)[metric], 'E_THRESHOLD')
        last[metric] = lo
    report = dict(projectID=PROJECT, schema='sm83-v32-share-window-v1', result='PASS',
                  sourceSHA256=[BASE, PAIR], budgetT=LIMIT, noR=lower, crtLowerT=crt,
                  tiny=tiny(), modes=[d for d, *_ in reports], lastExcludedSlots=last,
                  samples=[rows[k] for k in sorted(rows)], targetNativeExecuted=False,
                  fullStageAccepted=False)
    out.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(json.dumps([report['tiny'], report['modes'], last, rows[64]]))


if __name__ == '__main__':
    main()
