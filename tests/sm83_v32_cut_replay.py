# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ምርመራ በመሠረተ የማን ወምትህብራ ለመፍለጢያት ዘተኀርዩ።"""
from hashlib import sha256
from itertools import accumulate
from math import comb
from pathlib import Path
import json
import sys


PROJECT = 'PC-BRANCH-SM83-ASSEMBLY-GEEZ'


def check(ok, where):
    if not ok:
        raise ArithmeticError(where)


def descend(value, x, n):
    q, r = divmod(value*x, n)
    check(r == 0 and q > 0, 'E_SHIFT')
    return q


def seed(y, v, p, terminal):
    # D_j = terminal + y_m − y_j። ለj=m ድምረ ክፍላት 1 ውእቱ እስከ t=terminal።
    m = len(v)
    total = y[m]+terminal
    degree = [total-a for a in y]
    tail = [0]*m+[1]
    right = [0]*m+[comb(total, terminal)]
    c = {j: comb(degree[j]-1, v[j]-1) for j in range(p,m)}
    w = {j: comb(total, y[j]) for j in range(p,m)}
    top = m-1
    terms = 0
    for t in range(degree[p+1]+1):
        while degree[top+1] < t:
            top -= 1
        for j in range(top,p-1,-1):
            # r=D_(j+1)−t፡ a_(j,v_j+r)=C(v_j+r−1,r) Σ_(k≥r) a_(j+1,k)።
            coefficient = c[j]*tail[j+1]
            tail[j] += coefficient
            right[j] += coefficient*w[j]
            terms += 1
            if t < degree[j+1]:
                c[j] = descend(c[j], degree[j+1]-t, degree[j]-t-1)
                w[j] = descend(w[j], degree[j]-t, total-t)
    check(terms == sum(k+1 for k in degree[p+1:]), 'E_SUPPORT')
    return right, terms


def replay(s, lengths, chosen, expected):
    mode = chosen['mode']
    m = len(lengths)
    cut = chosen['p']
    check(mode in ('direct','mirror') and type(cut) is int and 1 <= cut < m, 'E_CUT')
    v = [n-1 for n in lengths]
    if mode == 'mirror':
        v.reverse()
        p, start, terminal = m-cut, 0, s
    else:
        p, start, terminal = cut, s, 0
    y = list(accumulate(v, initial=start))
    check(chosen['joinTerms'] == y[p-1]+1, 'E_TERMS')
    right, seed_terms = seed(y,v,p,terminal)
    seed_hash = sha256()
    for j in range(p,m):
        seed_hash.update(f'{right[j]:x}\n'.encode('ascii'))
    check(seed_hash.hexdigest() == chosen['seedSHA256'], ('E_SEED', mode, cut))

    # በጸጋም ይትዐቀብ U እስከ p−2፡ በp−1 ይትቈጸር B_d ባሕቲቱ።
    c = [comb(y[j+1]-1, v[j]-1) for j in range(m)]
    left = [0]*(p-1)
    first = count = 0
    pairs = sha256()
    for d in range(y[p-1]+1):
        while y[first] < d:
            first += 1
        u = left[first-1] if first else 1
        for j in range(first,p-1):
            left[j] += c[j]*u
            u = left[j]
        mass = c[p-1]*u
        check(mass > 0 and right[p] > 0, 'E_POSITIVE')
        pairs.update(f'{mass:x},{right[p]:x}\n'.encode('ascii'))
        count += mass*right[p]
        if d == y[p-1]:
            break
        # ይቅደም j ከመ ይትነበብ F_(j+1) ቅድመ ምሕዳሱ።
        for j in range(p,m):
            right[j] -= c[j]*right[j+1]
            check(right[j] > 0, 'E_INVERSE')
        if terminal:
            right[m] = descend(right[m], y[m]-d, y[m]+terminal-d)
        for j in range(first,m):
            if y[j] > d:
                c[j] = descend(c[j], y[j]-d, y[j+1]-d-1)
    check(pairs.hexdigest() == chosen['pairSHA256'], ('E_PAIRS', mode, cut))
    digest = sha256(format(count,'x').encode('ascii')).hexdigest()
    check(digest == expected, ('E_COUNT',mode,cut))
    return dict(mode=mode, p=cut, effectiveP=p, joinTerms=y[p-1]+1, seedTerms=seed_terms,
                seedSHA256=seed_hash.hexdigest(), pairSHA256=pairs.hexdigest(),
                countSHA256=digest, Nbits=count.bit_length())


def main():
    profile, output = map(Path,sys.argv[1:])
    data = json.loads(profile.read_bytes())
    check(data.get('projectID') == PROJECT and data.get('schema') == 'sm83-v32-cut-profile-v1'
          and data.get('result') == 'PASS' and len(data['cases']) == 2, 'E_PROFILE')
    cases = []
    for row in data['cases']:
        s,L = row['S'],row['L']
        check(type(s) is int and s >= 0 and 2 <= len(L) <= 47 and s+sum(L) <= 5778
              and all(type(n) is int and 2 <= n <= 123 for n in L), 'E_DOMAIN')
        chosen = row['selected']
        check(len(chosen)==2 and {item['mode'] for item in chosen} == {'direct','mirror'}, 'E_MODES')
        results = [replay(s,L,item,row['countSHA256']) for item in chosen]
        cases.append(dict(S=s,L=L,countSHA256=row['countSHA256'],selected=results))
    check(len({(c['S'],tuple(c['L'])) for c in cases}) == len(cases), 'E_DUPLICATE')
    report = dict(schema='sm83-v32-cut-replay-v1',projectID=PROJECT,result='PASS',
                  cases=cases, matchedSeeds=4, matchedPairStreams=4,
                  matchedPairs=sum(t['joinTerms'] for c in cases for t in c['selected']),
                  targetNativeExecuted=False,fullStageAccepted=False)
    output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='cases'}))


if __name__ == '__main__':
    main()
