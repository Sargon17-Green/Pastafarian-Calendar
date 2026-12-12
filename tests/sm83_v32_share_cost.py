# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ዕቀተ c ወመጠነ ምግዓዘ ድምራት በክፍለ 3 ወ4።"""
from collections import defaultdict
from hashlib import sha256
from itertools import accumulate
from math import factorial, prod
from pathlib import Path
import json
import sys

from sm83_v32_crt_sweep import PROJECT, cases, check, powers
from sm83_v32_crt_dual import GRID, LIMIT, dual, goal, suffix
from sm83_v32_crt_profile import reconstruct
from sm83_v32_share_sweep import FIELDS


def shape(case, mirror, size):
    k = [a-2 for a in case['L']]
    if mirror:
        k.reverse()
    m, s = len(k), case['S']
    y = list(accumulate([t+1 for t in k], initial=0 if mirror else s))
    top = s+sum(case['L'])-m
    volume = y[m]+1
    advances = y[m] if mirror else 0
    reads = writes = distinct = peak = slots = together = live = 0
    spills = [0]*(size+1)
    carry = {}
    for r in range(m-1, -1, -size):
        l = max(0, r-size+1)
        reads += y[r]+1
        writes += y[l]+1
        groups = defaultdict(list)
        for j in range(r, l-1, -1):
            groups[k[j]].append(j)
        bank, capacity = {}, 0
        events = []
        for key, indices in groups.items():
            needed = y[indices[0]]+1
            distinct += needed
            if indices[0] == r and key in carry:
                bank[key] = carry[key]
            else:
                bank[key] = needed
                volume += needed
                advances += (needed-1)*int(key != 0)
            for a, b in zip(indices, indices[1:]):
                gap = y[a]-y[b]
                capacity += min(gap+1, y[b]+1)
                # ደቂቀ ጊዜ በd↓ ወj↓። በአሐዱ ሕዋስ ይቅደም ንባብ ጽሕፈተ።
                for x in range(y[b]+1):
                    events.append(((y[r]-y[a]+x)*size+r-a, 1))
                    events.append(((y[r]-y[b]+x)*size+r-b, -1))
        carry = {k[l]: bank[k[l]]}
        acc = 0
        for _, amount in sorted(events):
            acc += amount
            live = max(live, acc)
        check(acc == 0, 'E_LIVE')
        peak = max(peak, sum(bank.values()))
        slots = max(slots, capacity)
        together = max(together, sum(bank.values())+capacity)
        for a in range(size+1):
            # ዕቀብ ዘይዐቢ y፡ ኵሎ ዘተርፈ ጸሐፍ ወአንብብ በበወሰነ d።
            spills[a] += 2*sum(y[j] for j in range(l, r-a+1))
    facts = dict(cells=sum(y[:-1])+m, distinct=distinct, fill=volume, writes=writes,
                 peakC=peak, slots=slots, peakLive=live, peakTogether=together)
    return dict(block=size, mode='mirror' if mirror else 'direct', span=y[m]+1, top=top,
                maxReads=reads, spills=spills, m=m, advances=advances, **facts)


def price(fields, geo, p, e, q, weight):
    a = dict(zip(FIELDS, map(int, fields.split()), strict=True))
    check(all(geo[k] == val for k, val in a.items() if k in geo), 'E_GEOMETRY')
    check(geo['maxReads']-a['zero'] <= a['reads'] <= geo['maxReads']
          and a['cells'] == a['distinct']+a['saved'] and 0 <= a['r'] < q, 'E_READS')
    b = 1 if q <= 256 else 2
    size = geo['block']
    # ዋጋ ዘf,g ጽሕፈት በኵሉ፡ ንባብ ለp>5778 ወx,k>0 ባሕቲቱ።
    fgwrite = 2*(geo['top']+1)
    fgread = 2*geo['advances'] if p > 5778 else 0
    words = a['distinct']+a['fill']+a['reads']+a['writes']+fgwrite
    debit = 4*b*a['adds']+4*a['pairs']
    credit = 4*b*min(a['adds'], geo['m'])
    free = 8*b*words+debit
    full = free+8*b*a['saved']
    fifo = full+8*b*a['saved']
    move = 8*b*geo['spills'][min(3, size)]
    setup = 8*b*fgread
    return dict(p=p, e=e, q=q, w=weight, r=a['r'], mode=geo['mode'], block=size,
                credit=credit, fgWriteT=8*b*fgwrite, fgReadT=setup, spillT=move,
                savedReadsT=8*b*a['saved'], queueTransfersT=16*b*a['saved'],
                free=free, reload=full, fifo=fifo, reload3=full+move,
                table3=full+move+setup, queue3=fifo+move+setup)


def pick(options, metric, proof, B, case, geom):
    num, den = proof['numerator'], proof['denominator']

    def merit(a):
        return num*a['w']-den*(a[metric]-a['credit']), a['q']

    selected, M = [], 1
    best = [max(g, key=merit) for g in options]
    for item in sorted(best, key=merit, reverse=True):
        selected.append(item)
        M *= item['q']
        if M > B:
            break
    selected.sort(key=lambda x: x['q'])
    _, crt = reconstruct(B, selected, case)
    keys = ('fgWriteT', 'fgReadT', 'spillT', 'savedReadsT', 'queueTransfersT',
            'free', 'reload', 'fifo', 'reload3', 'table3', 'queue3')
    costs = {k: sum(a[k] for a in selected) for k in keys}
    peak = 0
    for a in selected:
        t = geom[a['mode'], a['block']]
        # f,g,val ወR፡ ሰሌዳት ዘc ወዕቀቶሙ ወድምር ወk,y ወኃይላት።
        ram = 6*(t['top']+1)+2*(t['span']+t['peakTogether']+t['block']+2*t['m']+1+15)
        peak = max(peak, ram)
    total = costs[metric]+crt['trafficT']
    return dict(moduli=len(selected), mirror=sum(x['mode'] == 'mirror' for x in selected),
                powers=sum(x['e'] > 1 for x in selected), arrayBytes=peak+crt['buffersBytes'],
                costs=costs, crt=crt, totalT=total)


def process(tag, case, rows, pp, weights):
    s, L = case['S'], case['L']
    B = factorial(s+sum(L))//(factorial(s)*prod(map(factorial, L)))
    crt = suffix(B, list({p: q for p, e, q in pp}.values()))
    shapes, groups = {}, {size: defaultdict(list) for size in (3, 4)}
    for rev in (True, False):
        for size in (3, 4):
            g = shape(case, rev, size)
            shapes[g['mode'], size] = g
            for (p, e, q), w in zip(pp, weights, strict=True):
                groups[size][p].append(price(next(rows), g, p, e, q, w))
    reports = []
    for size, table in groups.items():
        choices = list(table.values())
        floors, witnesses = {}, {}
        for metric in ('free', 'reload', 'fifo', 'reload3', 'table3', 'queue3'):
            values = [[(a['w'], a[metric]-a['credit']) for a in opts] for opts in choices]
            d = dual(goal(B), values)
            d['withCRT'] = d['lowerT']+crt['lowerT']
            floors[metric] = d
            if metric in ('reload', 'table3'):
                w = pick(choices, metric, d, B, case, shapes)
                check(d['withCRT'] <= w['totalT'], 'E_CERT')
                witnesses[metric] = w
        reports.append(dict(block=size, floors=floors, witnesses=witnesses))
        print(tag, size, [x['withCRT'] for x in floors.values()],
              [x['totalT'] for x in witnesses.values()])
    return dict(tag=tag, geometry=list(shapes.values()), crt=crt, costs=reports)


def main():
    base, skew, transcript, out = map(Path, sys.argv[1:])
    raw = transcript.read_bytes()
    digest = sha256(raw).hexdigest()
    check(digest == 'a16c7eed5f6853ad17a6500729baa41a8b1fab8c1a6e4178ac898b36b2fa43ec',
          'E_SWEEP')
    pp = powers()
    weights = [(q**GRID-1).bit_length() for p, e, q in pp]
    rows = iter(raw.splitlines())
    reports = [process(tag, case, rows, pp, weights) for tag, case in cases(base, skew)]
    check(next(rows, None) is None, 'E_LENGTH')
    report = dict(projectID=PROJECT, schema='sm83-v32-share-cost-v1', result='PASS',
                  grid=GRID, budgetT=LIMIT, budgetB=98134, fields=FIELDS, checks=8*len(pp),
                  transcriptSHA256=digest, rows=reports,
                  targetNativeExecuted=False, fullStageAccepted=False)
    out.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
