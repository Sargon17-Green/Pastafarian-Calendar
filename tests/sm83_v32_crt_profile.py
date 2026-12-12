# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ምምላሰ N ወዋጋ ዘምርጫ ለነፍስ ወከፍ p።"""
from collections import defaultdict
from hashlib import sha256
from itertools import accumulate
from math import factorial, prod
from pathlib import Path
import json
import sys

from sm83_v32_crt_sweep import FIELDS, PROJECT, cases, check, powers


LIMIT = 8426880000
GRID = 256
DEN = 1024


def width(n):
    return (n.bit_length()+7)//8


def seal(n):
    return sha256(format(n, 'x').encode('ascii')).hexdigest()


def geometry(s, lengths, mirror):
    v = [a-1 for a in (lengths[::-1] if mirror else lengths)]
    y = list(accumulate(v, initial=0 if mirror else s))
    # ለተጸምዱ ዘእኩል k አሐዱ ሠንጠረዥ ይበቅዕ።
    rebuilt = [j for j in range(len(v)) if j+1 == len(v) or v[j+1] != v[j]]
    fill = y[-1]+1+sum(y[j]+1 for j in rebuilt)
    adv = (y[-1] if mirror and s else 0) + sum(y[j] for j in rebuilt if v[j] != 1)
    return dict(cells=sum(y[:-1])+len(v), rows=len(rebuilt), fill=fill,
                advances=adv, span=y[-1]+1, y=y, k=[r-1 for r in v])


def row(fields, geo, p, e, q):
    a = dict(zip(FIELDS, map(int, fields.split()), strict=True))
    check(all(x >= 0 for x in a.values()) and a['r'] < q, 'E_FIELDS')
    check(all(a[k] == geo[k] for k in ('cells', 'rows', 'advances')), 'E_SPAN')
    check(a['nonzero']+a['annihilated'] == a['unit']+a['products']
          == a['cells']-a['empty']-a['zeros'], 'E_PARTS')
    check(a['products'] <= a['pairs'] <= 4*a['products'], 'E_PAIRS')
    if e == 1:
        check(a['annihilated'] == a['restores'] == 0, 'E_FIELD')
    if p >= 257:
        visits = 0
        for y, k in zip(geo['y'][1:-2], geo['k'][1:-1], strict=True):
            visits += y-1-(y//p*k+max(0, y%p+k-p))
        check(visits == a['interior'], 'E_INTERIOR')
    # ዋጋ ዘሠንጠረዥ ባሕቲቱ። ዜሮ ዘc ይኀድግ ንባበ R።
    b = width(q-1)
    traffic = b*(3*a['cells']-a['zeros']+geo['fill'])
    adds = 4*b*a['nonzero']
    credit = 4*b*len(geo['k'])
    a.update(p=p, e=e, q=q, b=b, w=(q**GRID-1).bit_length(), ioBytes=traffic,
             ioT=8*traffic, addT=adds, freeMulT=8*traffic+max(0, adds-credit),
             denseT=8*traffic+adds+4*a['pairs'])
    return a


def bound(B, table, key):
    # ለM>B፡ Σw ≥ GRID·⌊log₂ B⌋+1። ኅረይ አሐደ ተራ ወአሐደ ኃይለ በበp ወይ አልቦ።
    goal = (B.bit_length()-1)*GRID+1
    groups = defaultdict(list)
    for x, y in zip(table['direct'], table['mirror'], strict=True):
        groups[x['p']].append((x['w'], DEN*min(x[key], y[key])))

    def price(num):
        discount = used = 0
        for group in groups.values():
            best = weight = 0
            for w, t in group:
                delta = num*w-t
                if delta > best or (delta == best and w > weight):
                    best, weight = delta, w
            discount += best
            used += weight
        return used, discount

    lo, hi = 0, 1
    while price(hi)[0] < goal:
        hi *= 2
    while hi-lo > 1:
        mid = (lo+hi)//2
        if price(mid)[0] >= goal:
            hi = mid
        else:
            lo = mid
    du = []
    for num in (lo, hi):
        used, discount = price(num)
        du.append(((num*goal-discount+DEN-1)//DEN, num, discount, used))
    check(du[0][-1] < goal <= du[1][-1], 'E_SEARCH')
    lower, num, disc, used = max(du)
    return dict(need=goal, numerator=num, denominator=DEN, discount=disc,
                support=used, lowerT=lower)


def crt_floor(B):
    # b_i ≤ b_(i−1)+2። አንብብ X,M ክልኤ ጊዜ ወጸሐፍ ክልኤቶሙ በሐዲስ ስፍሐት።
    last = width(B+1)
    cost = sum(4*max(1, b-2)+2*b for b in range(last, 1, -2))
    return dict(finalBytes=last, minTrafficBytes=cost, lowerT=8*cost)


def choose(floor, table):
    # ምስክር ዘV ውሑድ። ቀዳሚ ለነፍስ ወከፍ p≤255 ዘይዓቢ ኃይል።
    rev = {x['p']: x for x in table['mirror']}
    selected = sorted(p for p in rev if p < 257)
    q = floor['q']
    selected += sorted((p for p in rev if p > q), reverse=True)
    selected.append(floor['cases']['mirror']['replaceQBy'])
    check(len(selected) == len(set(selected)) == 54+floor['n'], 'E_SET')
    chosen = [rev[p] for p in selected]
    check(sum(a['interior'] for a in chosen if a['p'] >= 257)
          == floor['cases']['mirror']['witnessV'], 'E_WITNESS')
    return chosen


def reconstruct(B, chosen, ref):
    # X ← X+uM፡ M ← qM። ክልኤቱ በስፍሐተ M።
    x, m, traffic, scanned, pairs = 0, 1, 0, 0, 0
    trace = sha256()
    for a in chosen:
        p, e, q, r = (a[k] for k in ('p', 'e', 'q', 'r'))
        b = width(m)
        u = ((r-x % q)*pow(m, -1, q)) % q
        x += u*m
        m *= q
        check(0 <= x < m and x % q == r and width(m) <= b+2, 'E_CRT')
        scanned += b
        traffic += 4*b+2*width(m)
        pairs += b*(width(q)+width(u))
        trace.update(f'{p} {e} {q} {r} {u} {b} {width(m)}\n'.encode('ascii'))
    check(0 < x <= B < m and seal(x) == ref['countSHA256']
          and x.bit_length() == ref['Nbits'], 'E_COUNT')
    return x, dict(Nbits=x.bit_length(), countSHA256=seal(x), Mbits=m.bit_length(),
                   modulusSHA256=seal(m), traceSHA256=trace.hexdigest(), scanned=scanned,
                   trafficBytes=traffic, trafficT=8*traffic, scalarPairs=pairs,
                   buffersBytes=2*width(m))


def profile(tag, case, floor, pp, lines):
    s, lengths = case['S'], case['L']
    check(len(lengths) == 47 and s == floor['S'] and s+sum(lengths) <= 5778, 'E_CASE')
    total = s+sum(lengths)
    B, rem = divmod(factorial(total), factorial(s)*prod(map(factorial, lengths)))
    check(not rem and B.bit_length() == floor['Bbits'], 'E_BOUND')
    table, modes = {}, {}
    for name in ('mirror', 'direct'):
        geo = geometry(s, lengths, name == 'mirror')
        arr = [row(next(lines), geo, *item) for item in pp]
        table[name] = arr
        modes[name] = dict(cells=geo['cells'], fill=geo['fill'], rows=geo['rows'],
                           advances=geo['advances'], span=geo['span'],
                           evaluatedCells=sum(a['cells'] for a in arr))
    chosen = choose(floor, table)
    x, crt = reconstruct(B, chosen, case)
    for name, arr in table.items():
        check(all(x % a['q'] == a['r'] for a in arr), 'E_ALL_RESIDUES')
        modes[name]['matched'] = len(arr)
    sums = {k: sum(a[k] for a in chosen) for k in FIELDS[1:]+[
        'ioBytes', 'ioT', 'addT', 'freeMulT', 'denseT']}
    sums['baseTables'] = 3*(total-len(lengths))*len(chosen)
    sums['scalarProducts'] = sums['baseTables']+sums['products']+2*sums['advances']+sums['restores']
    floors = {k: bound(B, table, k) for k in ('ioT', 'freeMulT', 'denseT')}
    for k, v in floors.items():
        check(v['lowerT'] <= sums[k], 'E_DUAL')
    cf = crt_floor(B)
    check(cf['lowerT'] <= crt['trafficT'], 'E_CRT_TRAFFIC')
    # ለጥማረ ቍጽራት በ2 B ዝክረ ተለዋዋጢ ሠንጠረዥ።
    top = total-len(lengths)
    live = dict(unitInverseValuation=5*(top+1), powers=2*max(a['e'] for a in chosen),
                coefficientAndR=4*modes['mirror']['span'], crt=crt['buffersBytes'],
                vAndY=4*len(lengths)+2)
    return dict(tag=tag, S=s, Bbits=B.bit_length(), boundSHA256=seal(B),
                modes=modes, residues=2*len(pp), powerCount=len(chosen),
                primePowers=sum(a['e'] > 1 for a in chosen),
                primesWithinInput=sum(a['p'] <= total for a in chosen),
                lastPrime=chosen[-1]['p'], sums=sums, crt=crt, arrays=live,
                arrayBytes=sum(live.values()), costFloors=floors, crtFloor=cf,
                lowerWithFreeMulT=cf['lowerT']+floors['freeMulT']['lowerT'],
                lowerWithDenseT=cf['lowerT']+floors['denseT']['lowerT'])


def main():
    base, skew, floor_path, transcript, output = map(Path, sys.argv[1:])
    floor = json.loads(floor_path.read_bytes())
    check(floor['projectID'] == PROJECT and floor['schema'] == 'sm83-v32-crt-floor-v1'
          and floor['result'] == 'PASS', 'E_INPUT')
    raw = transcript.read_bytes()
    pp = powers()
    check(len(raw.splitlines()) == 4*len(pp), 'E_LENGTH')
    lines = iter(raw.splitlines())
    rows = [profile(tag, c, next(a for a in floor['rows'] if a['S'] == c['S']), pp, lines)
            for tag, c in cases(base, skew)]
    report = dict(projectID=PROJECT, schema='sm83-v32-crt-profile-v1', result='PASS',
                  powers=len(pp), grid=GRID, fields=FIELDS, budgetT=LIMIT, budgetB=98134,
                  transcriptSHA256=sha256(raw).hexdigest(), rows=rows,
                  targetNativeExecuted=False, fullStageAccepted=False)
    output.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    for r in rows:
        print(r['tag'], r['crt']['countSHA256'], r['lowerWithFreeMulT'], r['lowerWithDenseT'])


if __name__ == '__main__':
    main()
