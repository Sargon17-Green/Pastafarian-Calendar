# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ወሰን ለሕብረ ብዜት ወድምር በአሐዱ ሕዋስ።"""
import json
import sys
from functools import lru_cache
from itertools import accumulate
from math import comb, prod
from pathlib import Path

from sm83_v32_cell_floor import signed_weight
from sm83_v32_cut_floor import PROJECT, LIMIT, width, require


def weight(q,bits):
    # እምአኃዝ ዘይንእስ፡ ኅረይ ትራፈ በማእከል ዘ±2^bits።
    half = 1<<bits
    n = 0
    while q:
        q //= q & -q
        q = (q+half)>>(bits+1)
        n += 1
    return n


def audit(bits,stop):
    # መርምር ኵሎ አኃዘ ዘይክሉ በቀዳሚ መካን።
    upper = (1<<bits)-1
    dp = [0]
    for q in range(1,stop):
        if not q%2:
            a = dp[q//2]
        elif q<=upper:
            a = 1
        else:
            a = 1+min(dp[(q-upper)//2:(q+upper)//2+1])
        require(a==weight(q,bits),'E_MIN_WEIGHT')
        dp.append(a)
    return stop-1


@lru_cache(maxsize=65536)
def bound(q):
    # q ዘኢይክፈል በ2። D=0 አኃዝ ±1 ባሕቲቱ።
    steps = (signed_weight(q)-1).bit_length()
    prices = (8,12,16,24)
    best = [min(4*width(q),p*steps) for p in prices]
    d = 1
    while 4*d < best[-1]:
        n = (weight(q,8*d)-1).bit_length()
        for i,p in enumerate(prices):
            best[i] = min(best[i],4*d+p*n)
        d += 1
    return tuple(best)


def profile(row,previous):
    rev = row['mode']=='mirror'
    s = row['S']
    v = [x-1 for x in row['L']]
    if rev:
        v.reverse()
    y = list(accumulate(v,initial=0 if rev else s))
    h = s if rev else 0
    c = [comb(y[j+1]-1,n-1) for j,n in enumerate(v)]
    low = [width(prod(c[:j])) for j in range(len(v))]
    scores = [[0]*4 for _ in v]
    visits = 0
    for d in range(y[-2]+1):
        right = comb(y[-1]-d+h,h)
        for j in reversed(range(len(v))):
            if d>y[j]:
                break
            u = min(low[j],width(right))
            q = c[j]
            costs = bound(q//(q & -q))
            for i,x in enumerate(costs):
                scores[j][i] += x*u
            if d<y[j]:
                c[j],r = divmod(q*(y[j]-d),y[j+1]-1-d)
                require(not r,'E_DIV')
            right *= q
            visits += 1
    require(visits==previous['cells'] and previous['S']==s and row['mode']==previous['mode'],'E_SCOPE')
    require(all(a<=b for a,b in zip(map(sum,zip(*scores)),previous['lowerT'][1:])),'E_RELAX')
    return dict(S=s,mode=row['mode'],cells=visits,byLabel=scores,lowerT=list(map(sum,zip(*scores))))


def main():
    fixed,moving,out = map(Path,sys.argv[1:])
    a,b = [json.loads(p.read_bytes()) for p in (fixed,moving)]
    require(a['projectID']==b['projectID']==PROJECT and b['prices']==[4,8,12,16,24],'E_PROJECT')
    require(len(a['cases'])==len(b['cases'])==4,'E_CASES')
    checks = sum(audit(i,4096) for i in range(1,10))
    witness = 3*((1<<48)+1)
    require(bound(witness)[2]==20 and min(4*width(witness),16*(signed_weight(witness)-1).bit_length())==28,'E_MIX')
    rows = [profile(x,y) for x,y in zip(a['cases'],b['cases'])]
    report = dict(schema='sm83-v32-hybrid-floor-v1',projectID=PROJECT,result='PASS',
                  weightChecks=checks,prices=[8,12,16,24],cases=rows,budgetT=LIMIT,
                  targetNativeExecuted=False,fullStageAccepted=False)
    out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps([checks,[row['lowerT'] for row in rows]]))


if __name__=='__main__':
    main()
