# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ምግዓዘ ክልኤ ወገን ወምሕባር ቅድመ ስሌተ ብዜት።"""
import json
import sys
from functools import lru_cache
from itertools import accumulate
from math import factorial, prod
from pathlib import Path

from sm83_v32_crt_dual import LIMIT, suffix
from sm83_v32_crt_sweep import PROJECT, cases, check, powers

AUX = ((12289, 2), (18433, 10), (61441, 6))
LEN = 6144
LAYERS = 12
CAP = 98134


def selection(case, pp):
    s, L = case['S'], case['L']
    B = factorial(s+sum(L))//(factorial(s)*prod(map(factorial, L)))
    maxima = {p: (p, e, q) for p, e, q in pp}
    small = [v for p, v in maxima.items() if p <= 5778]
    large = []
    M = prod(t[2] for t in small)
    for p in sorted(maxima, reverse=True):
        if M > B:
            break
        check(p > 5778 and maxima[p][1] == 1, 'E_PRIME')
        large.append(p)
        M *= p
    check(M//large[-1] <= B < M, 'E_BOUND')
    return B, M, small, large


@lru_cache(None)
def schedule(x, y):
    # ዋጋ በቃላት ዘ2 B፡ ጊዜያዊ ዝክር ወቍጽረ ብዜታት።
    if x < y:
        return schedule(y, x)
    n = x+y-1
    leaf = (x*y+y+n, 0, x*y, 1)
    # ለካልእ ወሰን አሐዱ ንባብ ለነፍስ ወከፍ ክፍል ወ4 T ለብዜት።
    relaxed = 16*(x+y+n)+4*x*y
    if y == 1:
        return *leaf, relaxed
    h = (x+1)//2
    if y <= h:
        children = [(h, y), (x-h, y)]
        overhead = additions = 0
    else:
        children = [(h, h), (x-h, y-h), (h, h)]
        overhead, additions = x+y+2*h, 2*h
    sub = [schedule(i, j) for i, j in children]
    sizes = sum(i+j-1 for i, j in children)
    words = sum(t[0] for t in sub)+sizes+n+overhead
    temp = sizes+additions+max(t[1] for t in sub)
    branch = (words, temp, sum(t[2] for t in sub), sum(t[3] for t in sub))
    # ለካልእ ወሰን ዋጋ ዘወላዲ በነጻ።
    choice = branch if words < leaf[0] else leaf
    return *choice, min(relaxed, sum(t[4] for t in sub))


def geometry(case, u):
    v = [i-1 for i in case['L']]
    y = list(accumulate(v[:u], initial=case['S']))
    z = list(accumulate(v[u:][::-1], initial=0))
    a, b = y[-2]+1, z[-2]+1
    cells = sum(y[:-1])+sum(z[:-1])+len(v)
    return cells, a, b


def certificates(tag, case, pp):
    B, M, small, large = selection(case, pp)
    count, m = len(large), len(case['L'])
    top = case['S']+sum(case['L'])-m
    crt = suffix(B, list({p: q for p, e, q in pp}.values()))
    crt_buffers = 2*((M.bit_length()+7)//8)
    # ክልኤ ለውጥ ቀጥተኛ፡ አሐዱ ዘይመለስ፡ ንባብ ወጽሕፈት በበደረጃ።
    one = 3*LEN*LAYERS*32
    ntt = one*len(AUX)
    rows = []
    for u in range(1, m):
        cells, a, b = geometry(case, u)
        n = a+b-1
        bound = min(a, b)*65520**2
        check(n <= LEN and bound < prod(p for p, _ in AUX), 'E_WIDE')
        words, temp, mult, leaves, relaxed = schedule(a, b)
        front = 3*cells-a-b
        # ዕቀብ f ለድምር ድኅረ ብዜት። አውጽእ g ወc ቅድመ ምሕባር።
        keep = 2*(top+1)+crt_buffers+2*(a+b)
        front_b = keep+2*(top+1+max(a, b))
        kara_b = keep+2*(n+temp)
        ntt_b = keep+4*LEN+8*n
        rows.append(dict(cut=u, cells=cells, a=a, b=b, terms=n, bound=bound,
                         frontWords=front, karaWords=words, tempWords=temp,
                         scalarProducts=mult, leaves=leaves,
                         frontB=front_b, karaB=kara_b, nttB=ntt_b,
                         karaT=16*(front+words), nttT=16*front+ntt,
                         relaxedT=16*front+min(relaxed, one)))
    best = {}
    for key in ('cells', 'karaT', 'nttT', 'relaxedT'):
        r = min(rows, key=lambda x: x[key])
        best[key] = dict(cut=r['cut'], value=r[key])
    for key in ('karaT', 'nttT', 'relaxedT'):
        value = best[key]['value']*count
        best[key].update(beforeCRT=value, withCRT=value+crt['lowerT'],
                         excess=value+crt['lowerT']-LIMIT)
    mix = count*min(min(r['karaT'], r['nttT']) for r in rows)
    check(mix == min(best[key]['beforeCRT'] for key in ('karaT', 'nttT')), 'E_MIX')
    print(tag, count, best['cells']['cut'], mix, best['relaxedT']['beforeCRT'])
    return dict(tag=tag, small=len(small), largeAtLeast=count, Bbits=B.bit_length(),
                Mbits=M.bit_length(), crt=crt, crtB=crt_buffers, nttOneT=one, nttThreeT=ntt,
                best=best, mixedIO=mix, rows=rows)


def main():
    base, skew, out = map(Path, sys.argv[1:])
    pp = powers()
    valid = [p for p, e, q in pp if e == 1 and (p-1) % LEN == 0]
    check(valid == [p for p, _ in AUX] and LEN == 3*2**(LAYERS-1), 'E_SUPPORT')
    for p, w in AUX:
        check(pow(w, LEN, p) == 1 and all(pow(w, LEN//d, p) != 1 for d in (2, 3)), 'E_ROOT')
    data = [certificates(tag, case, pp) for tag, case in cases(base, skew)]
    report = dict(projectID=PROJECT, schema='sm83-v32-join-plan-v1', result='PASS',
                  budgetB=CAP, budgetT=LIMIT, length=LEN, layers=LAYERS, primes=AUX,
                  modulus=prod(p for p, _ in AUX), inputs=data,
                  targetNativeExecuted=False, fullStageAccepted=False)
    out.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
