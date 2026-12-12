# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ቍጽረ ንባብ ወጽሕፈት ወስፍሐተ ዝክር ለምግዓዘ ሚዛን።"""
from functools import lru_cache
from hashlib import sha256
import json
from math import prod
from pathlib import Path
import sys

from sm83_v32_crt_sweep import PROJECT, cases, check, powers
from sm83_v32_join_plan import CAP, geometry, selection


CUTS = tuple(1 << i for i in range(13))
FIELDS = 'reads writes peakWords leaves terms weightDiffs inputAdds combineAdds'.split()


@lru_cache(None)
def plan(x, y, k):
    check(min(x, y, k) > 0, 'E_LENGTH')
    if x < y:
        return plan(y, x, k)
    if y <= k:
        return 2*y+(2*x-1)*((y+3)//4), 0, 2*min(y, 4), 1, x*y, 0, 0, 0
    h = (x+1)//2
    if y <= h:
        a, b = plan(h, y, k), plan(x-h, y, k)
        return (a[0]+b[0], a[1]+b[1], max(a[2], b[2]), a[3]+b[3], a[4]+b[4],
                a[5]+b[5], a[6]+b[6], a[7]+b[7]+1)
    # ሥሉስ ክፍል። ውስጣዊ ዝክር ለአሐዱ ክፍል ባሕቲቱ በበጊዜው።
    a, b = plan(h, h, k), plan(x-h, y-h, k)
    values = [2*u+v for u, v in zip(a, b, strict=True)]
    low = 2*h-1
    high = x+y-2*h-1
    values[0] += 2*(low+high)+x+y
    values[1] += low+high+2*h
    values[2] = max(low+a[2], high+b[2], 2*h+a[2])
    values[5] += low+high
    values[6] += x+y-2*h
    values[7] += 2
    return tuple(values)


def trace(a, b, w, k, p):
    # ለንኡሳን ቈጽር ነፍስ ወከፍ ግብር፡ ወአጽንዕ ክፍለ ሚዛን በነፍስ ወከፍ ደረጃ።
    c = [0]*8

    def visit(left, right, weights, held):
        if len(left) < len(right):
            left, right = right, left
        check(len(weights) == len(left)+len(right)-1, 'E_VIEW')
        if len(right) <= k:
            c[3] += 1
            total = 0
            for start in range(0, len(right), 4):
                window = []
                acc = [0]*min(4, len(right)-start)
                for i, v in enumerate(left):
                    c[0] += 1
                    if i:
                        window.pop(0)
                    while len(window) < len(acc):
                        window.append(weights[i+start+len(window)])
                        c[0] += 1
                    c[2] = max(c[2], held+len(acc)+len(window))
                    for j, u in enumerate(window):
                        acc[j] += v*u
                        c[4] += 1
                for j, z in enumerate(acc):
                    total += right[start+j]*z
                    c[0] += 1
            return total % p
        h = len(left)-len(left)//2
        lo, hi = left[:h], left[h:]
        if len(right) <= h:
            c[7] += 1
            return (visit(lo, right, weights[:len(lo)+len(right)-1], held)
                    +visit(hi, right, weights[h:], held)) % p

        def delta(u, v, shift):
            out = []
            for i in range(len(u)+len(v)-1):
                out.append((weights[i+shift]-weights[i+h]) % p)
                c[0] += 2
                c[1] += 1
                c[5] += 1
            return visit(u, v, out, held+len(out))

        def merged(u):
            out = list(u[:h])
            c[0] += len(out)
            for i, item in enumerate(u[h:]):
                out[i] = (out[i]+item) % p
                c[0] += 1
                c[6] += 1
            c[1] += len(out)
            return out

        first = delta(lo, right[:h], 0)
        second = delta(hi, right[h:], h+h)
        u, v = merged(left), merged(right)
        n = len(u)+len(v)
        middle = visit(u, v, weights[h:h+n-1], held+n)
        c[7] += 2
        return (first+second+middle) % p

    return visit(a, b, w, 0), tuple(c)


def tiny():
    digest, count, p = sha256(), 0, 65521
    for x in range(1, 34):
        for y in range(1, 34):
            a = [(i*i+7*i+3*y) % p for i in range(x)]
            b = [(j**3+5*j+x) % p for j in range(y)]
            w = [(i**3+11*i*i+3*i+7) % p for i in range(x+y-1)]
            ref = sum(aa*bb*w[i+j] for i, aa in enumerate(a) for j, bb in enumerate(b)) % p
            for k in CUTS:
                result, seen = trace(a, b, w, k, p)
                check(ref == result and seen == plan(x, y, k), 'E_TRACE')
                digest.update((' '.join(map(str, (x, y, k, result, *seen)))+'\n').encode('ascii'))
                count += 1
    return dict(through=33, checked=count, traceSHA256=digest.hexdigest())


def levels(x, y, k):
    # በበደረጃ አስተጋብእ እለ እኩላን በስፍሐት። ለዝክር ዕቀብ ዘይዐቢ።
    states = {(x, y): (1, 0)}
    leaves = terms = diffs = adds = reads = writes = peak = 0
    while states:
        lower = {}

        def put(u, v, copies, scratch):
            key = max(u, v), min(u, v)
            old, high = lower.get(key, (0, 0))
            lower[key] = old+copies, max(scratch, high)

        for (a, b), (copies, held) in states.items():
            if b <= k:
                leaves += copies
                terms += a*b*copies
                batches = len(range(0, b, 4))
                reads += (a*batches+b+(a-1)*batches+b)*copies
                peak = max(peak, held+min(8, 2*b))
                continue
            tail = a//2
            head = a-tail
            if b <= head:
                put(head, b, copies, held)
                put(tail, b, copies, held)
                continue
            # ሚዛነ ቀዳሚ ክፍል ይነእስ በአሐዱ ቃል እምድምረ ክልኤ ወገን።
            put(head, head, 2*copies, held+head+head)
            put(tail, b-head, copies, held+tail+b-head-1)
            diffs += (a+b-2)*copies
            adds += (tail+b-head)*copies
            reads += (3*(a+b)-4)*copies
            writes += (a+b-2+2*head)*copies
        states = lower
    return reads, writes, peak, leaves, terms, diffs, adds, leaves-1


def measure(tag, case, pp, any_crt):
    _, modulus, small, large = selection(case, pp)
    crt = 2*((modulus.bit_length()+7)//8)
    s, lengths = case['S'], case['L']
    top = s+sum(lengths)-len(lengths)
    check(len(lengths) == 47 and top == 5731 and len(small) == 757, 'E_CASE')
    rows = []
    profiles = []
    for k in CUTS:
        digest = sha256()
        peak = join_peak = temp = 0
        costs = []
        for u in range(1, len(lengths)):
            _, a, b = geometry(case, u)
            x, y = max(a, b), min(a, b)
            check(top+2-x-y == lengths[u-1]+lengths[u]-2, 'E_TOP')
            counts = plan(a, b, k)
            check(counts == levels(x, y, k) and 0 < counts[4] <= x*y, 'E_LEVELS')
            keep = crt+2*(top+1+x+y)
            front = keep+2*(top+1+x)
            join = keep+2*counts[2]
            peak = max(peak, front, join)
            join_peak = max(join_peak, join)
            temp = max(temp, counts[2])
            costs.append(16*(counts[0]+counts[1]))
            if k == 4:
                rows.append(dict(cut=u, a=a, b=b, counts=counts, frontB=front,
                                 joinB=join, anyCRTJoinB=join+any_crt-crt))
            values = (u, a, b, *counts, front, join)
            digest.update((' '.join(map(str, values))+'\n').encode('ascii'))
        check(peak+any_crt-crt <= CAP, 'E_MEMORY')
        profiles.append(dict(k=k, cuts=len(costs), minIoT=min(costs), maxIoT=max(costs),
                             maxScratchWords=temp, peakJoinB=join_peak, peakB=peak,
                             peakAnyCRTJoinB=join_peak+any_crt-crt, peakAnyCRT_B=peak+any_crt-crt,
                             rowsSHA256=digest.hexdigest()))
    check(len(rows) == 46 and len(profiles) == 13, 'E_REPORT')
    best = max(t['peakAnyCRT_B'] for t in profiles)
    print(tag, len(rows), len(profiles), crt, profiles[2]['peakJoinB'], profiles[2]['peakB'], best)
    return dict(tag=tag, largePrimes=len(large), crtB=crt, top=top, profiles=profiles, rowsK4=rows)


def main():
    base, skew, output = map(Path, sys.argv[1:])
    pp = powers()
    maxima = {p: q for p, e, q in pp}
    any_crt = 2*((prod(maxima.values()).bit_length()+7)//8)
    test = tiny()
    inputs = [measure(tag, case, pp, any_crt) for tag, case in cases(base, skew)]
    data = dict(projectID=PROJECT, schema='sm83-v32-tx-plan-v1', result='PASS', budgetB=CAP,
                wordT=16, block=4, thresholds=CUTS, fields=FIELDS, anyCRT_B=any_crt,
                includesControlReturnAndMulScratch=False, tiny=test, inputs=inputs,
                targetNativeExecuted=False, fullStageAccepted=False)
    output.write_text(json.dumps(data, separators=(',', ':'))+'\n', encoding='utf-8')
    print(test['checked'], test['traceSHA256'], any_crt)


if __name__ == '__main__':
    main()
