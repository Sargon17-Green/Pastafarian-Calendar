# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ወሰን ለጽምደ መስመራት በነፍስ ወከፍ p።"""
from hashlib import sha256
from itertools import accumulate
from math import factorial, prod
from pathlib import Path
import json
import sys

from sm83_v32_crt_sweep import PROJECT, cases, check, powers
from sm83_v32_crt_dual import GRID, LIMIT, dual, goal, suffix
from sm83_v32_crt_profile import reconstruct


def outline(case, rev):
    s, L = case['S'], case['L']
    v = [l-1 for l in L]
    if rev:
        v.reverse()
    y = list(accumulate(v, initial=0 if rev else s))
    orders = list(range(len(v)-1, -1, -2))
    read = sum(y[j]+1 for j in orders)
    write = sum(y[max(0, j-1)]+1 for j in orders)
    fill = y[-1]+1+sum(y[j]+1 for j in range(len(v))
                       if j+1 == len(v) or v[j] != v[j+1])
    return read, write, fill, sum(y[:-1])+len(v), y[-1]+1


def scores(p, e, q, w, line, info, m, fact, mode):
    r, cells, z, empty, unit, mult, pairs, adds, fill, reads, writes = map(int, line.split())
    top, stores, built, length, span = info
    check(cells == length and z+empty+unit+mult == cells and adds <= mult+unit
          and mult <= pairs <= 4*mult and stores == writes and top-z <= reads <= top
          and fill == built and 0 <= r < q, 'E_DATA')
    b = 1 if q <= 256 else 2
    io = (cells+reads+writes+fill)*b
    discount = 4*b*min(m, adds)
    dense = 8*io+4*b*adds+4*pairs
    # እምኵሉ ምሕባር ይተርፍ ንባበ c ባሕቲቱ ወዘምሥራዕ።
    fused = dense-discount-8*b*(reads+writes)
    return dict(p=p, e=e, q=q, w=w, mode=mode, r=r, io=io, dense=dense,
                pairT=dense-discount, withFG=dense-discount+8*2*b*fact,
                noR=fused, span=span)


def candidate(groups, lower, B, ref):
    # ምርጫ ዘይበቅዕ ለምርመራ። በቀዳሚ ዋጋ ኅረይ ተራ ዘይንእስ።
    u, v = lower['numerator'], lower['denominator']
    def margin(r):
        return u*r['w']-v*r['pairT']
    options = [max(g, key=lambda x: (margin(x), x['q'])) for g in groups.values()]
    ordered = sorted(options, key=lambda x: (-margin(x), -x['q']))
    selected, modulus = [], 1
    for a in ordered:
        selected.append(a)
        modulus *= a['q']
        if modulus > B:
            break
    check(modulus > B, 'E_PRODUCT')
    selected.sort(key=lambda x: x['q'])
    _, crt = reconstruct(B, selected, ref)
    io = sum(a['io'] for a in selected)
    dense = sum(a['dense'] for a in selected)
    mem = sum(ref['L'])+ref['S']-len(ref['L'])+1
    # f,g,v፡ 3 ሠንጠረዥ በ2 B ወR,C₁,C₂ በ2 B ወ15 ኃይላት።
    arrays = 6*mem+6*max(a['span'] for a in selected)+30+4*len(ref['L'])+2+crt['buffersBytes']
    return dict(selected=len(selected), mirror=sum(a['mode'] == 'mirror' for a in selected),
                powers=sum(a['e'] > 1 for a in selected), arrayBytes=arrays, ioBytes=io,
                denseT=dense, denseWithCRT=dense+crt['trafficT'], crt=crt)


def examine(tag, case, pp, lines, weights, maxima):
    s, L = case['S'], case['L']
    m = len(L)
    B = factorial(s+sum(L))//(factorial(s)*prod(map(factorial, L)))
    fact = s+sum(L)-m+1
    info = [outline(case, mode) for mode in (True, False)]
    groups = {}
    for i, ((p, e, q), w) in enumerate(zip(pp, weights, strict=True)):
        for k, mode in enumerate(('mirror', 'direct')):
            x = scores(p, e, q, w, lines[i+k*len(pp)], info[k], m, fact, mode)
            groups.setdefault(p, []).append(x)
    lower = {}
    for metric in ('pairT', 'withFG', 'noR'):
        price = [[(opt['w'], opt[metric]) for opt in g] for g in groups.values()]
        lower[metric] = dual(goal(B), price)
    witness = candidate(groups, lower['pairT'], B, case)
    cf = suffix(B, maxima)['lowerT']
    check(cf <= witness['crt']['trafficT'] and lower['pairT']['lowerT'] <= witness['denseT'],
          'E_INTERVAL')
    return dict(tag=tag, floors=lower, crtLowerT=cf,
                pairWithCRT=lower['pairT']['lowerT']+cf,
                withFGandCRT=lower['withFG']['lowerT']+cf,
                noRwithCRT=lower['noR']['lowerT']+cf, witness=witness)


def main():
    base, skew, first, profile, second, out = map(Path, sys.argv[1:])
    pp = powers()
    maxima = list({p: q for p, e, q in pp}.values())
    weights = [(q**GRID-1).bit_length() for p, e, q in pp]
    raw = second.read_bytes()
    lines = raw.splitlines()
    old = json.loads(profile.read_bytes())
    check(old['projectID'] == PROJECT and old['result'] == 'PASS'
          and old['transcriptSHA256'] == sha256(first.read_bytes()).hexdigest(), 'E_ORIGIN')
    span = 2*len(pp)
    check(len(lines) == span*2, 'E_SIZE')
    for a, b in zip(first.read_bytes().splitlines(), lines, strict=True):
        check(a.split()[:4]+a.split()[5:9] == b.split()[:8], 'E_FIELDS')
    rows = [examine(tag, case, pp, lines[i*span:(i+1)*span], weights, maxima)
            for i, (tag, case) in enumerate(cases(base, skew))]
    report = dict(projectID=PROJECT, schema='sm83-v32-crt-pair-v1', result='PASS',
                  grid=GRID, budgetT=LIMIT, matches=len(lines), rows=rows,
                  priorSHA256=old['transcriptSHA256'], pairSHA256=sha256(raw).hexdigest(),
                  targetNativeExecuted=False, fullStageAccepted=False)
    out.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    for row in rows:
        print(row['tag'], row['pairWithCRT'], row['witness']['denseWithCRT'],
              row['withFGandCRT'], row['noRwithCRT'])


if __name__ == '__main__':
    main()
