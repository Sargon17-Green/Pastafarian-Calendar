# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ወሰነ ጊዜ እምታሕት ለክልኤቱ ወገን ቅድመ ምትህብራ።"""
import json
import sys
from hashlib import sha256
from itertools import accumulate
from math import comb, prod
from pathlib import Path


PROJECT = 'PC-BRANCH-SM83-ASSEMBLY-GEEZ'
LIMIT = 8426880000
PAIR_T = 4
BASE = '40f284f669928e0da9497762a1a97f6d7d4fa823daa3b3362b711abb9b039a94'
SKEW = 'd37d71a14d7d9ee97d693eac1c04dc0352c3a3298b42ce1cf9fb07dd16fa7dd0'


def require(condition, name):
    if not condition:
        raise ValueError(name)


def source(path, expected):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == expected, 'E_SHA256')
    data = json.loads(raw)
    require(data['projectID'] == PROJECT, 'E_PROJECT')
    return data


def width(n):
    # ብዜት በ1 ኢተቈጽረ።
    return (n.bit_length()+7)//8 if n > 1 else 0


def coefficient(v, x):
    return comb(x+v-1, v-1)


def sums(v, x, d):
    # ድምረ ስፍሐት K_j(x) ወK_j(d) በአሐዱ ዙር።
    c = 1
    result = {}
    total = 0
    for i in range(max(x,d)+1):
        if i:
            c,r = divmod(c*(i+v-1), i)
            require(r == 0, 'E_DIV')
        total += width(c)
        if i == x or i == d:
            require(c == coefficient(v,i), 'E_COEFFICIENT')
            result[i] = total
    return result[x], result[d]


def certificate(tag, s, lengths):
    m = len(lengths)
    require(2 <= m <= 47 and s >= 0 and s+sum(lengths) <= 5778 and
            all(2 <= r <= 123 for r in lengths), 'E_DOMAIN')
    v = [r-1 for r in lengths]
    y = list(accumulate(v,initial=s))
    D = [y[-1]-a for a in y]
    rows = []
    for j in range(m):
        ky,kd = sums(v[j], y[j], D[j+1])
        # U_(j−1)(d) ≥ U_(j−1)(0)።
        left = prod(coefficient(v[i],y[i]) for i in range(j))
        # F_(j+1)(x+v_j) ≥ F_(j+1)(v_j)። ኅረይ ድኅራዊ ክፍል በነፍስ ወከፍ ድምር።
        right = prod(coefficient(v[i],y[i]-y[j]) for i in range(j+1,m))
        # Σ_(k≥r) a_(j+1,k) ≥ a_(j+1,D_(j+1))።
        basis = prod(coefficient(v[i],D[i+1]) for i in range(j+1,m))
        rows.append(dict(j=j, y=y[j], suffixDegree=D[j+1], K_y=ky, K_D=kd,
                         leftWidth=width(left), rightWidth=width(right), basisWidth=width(basis),
                         L=ky*width(left), R=ky*width(right), A=kd*width(basis)))
    cuts = []
    for p in range(1,m):
        left = sum(r['L'] for r in rows[:p])
        direct = sum(r['R'] for r in rows[p:])
        basis = sum(r['A'] for r in rows[p:])
        cuts.append(dict(p=p, leftPairs=left, directRightPairs=direct, basisRightPairs=basis,
                         directT=PAIR_T*(left+direct), basisT=PAIR_T*(left+basis)))
    minima = {}
    for key in ('direct','basis'):
        cost,p = min((row[key+'T'],row['p']) for row in cuts)
        require(cost > LIMIT, 'E_INCONCLUSIVE')
        minima[key] = dict(p=p, lowerT=cost, excessT=cost-LIMIT)
    return dict(tag=tag, S=s, L=lengths, rows=rows, cuts=cuts, minima=minima)


def main():
    base,skew,out = map(Path,sys.argv[1:])
    full, = [c for c in source(base,BASE)['full'] if c['tag']=='L5778']
    uneven = source(skew,SKEW)
    cases = [certificate('L5778',full['S'],full['L']),
             certificate('S1252',uneven['S'],uneven['L'])]
    data = dict(schema='sm83-v32-cut-floor-v1', projectID=PROJECT, result='PASS',
                scope='FULL_ROWS_DENSE_BYTE_PAIRS_EXCLUDING_JOIN', budgetT=LIMIT, pairT=PAIR_T,
                sourceSHA256=[BASE,SKEW], cases=cases, targetNativeExecuted=False,
                fullStageAccepted=False)
    out.write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({case['tag']:case['minima'] for case in cases}))


if __name__ == '__main__':
    main()
