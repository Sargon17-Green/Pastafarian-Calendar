# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ወሰን በነፍስ ወከፍ d ዘምርጫ እምየማን።"""
import json
import sys
from itertools import accumulate
from math import comb, prod
from pathlib import Path

from sm83_v32_cut_floor import LIMIT, PROJECT, width, require
from sm83_v32_cell_floor import signed_weight


def descend(c,x,t):
    q,r = divmod(c*x,x+t)
    require(r==0 and q>0,'E_RATIO')
    return q


def prove(case):
    rev = case['mode']=='mirror'
    v = [k-1 for k in case['L']]
    if rev:
        v.reverse()
    h = case['S'] if rev else 0
    m = len(v)
    y = list(accumulate(v,initial=0 if rev else case['S']))
    c = [comb(y[j+1]-1,v[j]-1) for j in range(m)]
    minimum = [width(prod(c[:j])) for j in range(m)]
    terminal = comb(y[m]+h,h)
    prices = (4,8,12,16,24)
    totals = [[0]*len(prices) for _ in v]
    rows = [0]*m
    for d in range(y[m-1]+1):
        # ኵሉ d_i=d ዘi>j ሕጋዊ ውእቱ።
        right = terminal
        for j in range(m-1,-1,-1):
            x = y[j]-d
            if x<0:
                break
            q = c[j]
            base = case['rows'][j]
            u = min(minimum[j],width(right))
            require(u>=base['widthLower'] and minimum[j]==base['left'],'E_MONOTONE')
            if not x:
                require(q==1 and width(right)==base['right'],'E_END')
            odd = q//(q & -q)
            dense = 4*width(odd)
            # ዘይንእስ ቍጽረ ድምር በወሰነ እጥፍ።
            count = (signed_weight(q)-1).bit_length()
            for i,t in enumerate(prices):
                totals[j][i] += min(dense,count*t)*u
            rows[j] += 1
            right *= q
            if x:
                c[j] = descend(q,x,v[j]-1)
        if d<y[m-1]:
            terminal = descend(terminal,y[m]-d,h)
    require(rows==[a+1 for a in y[:-1]],'E_COVER')
    mixed = list(map(sum,zip(*totals)))
    require(all(mixed[i]>=b for i,b in zip((0,1,3,4),case['mixed'])),'E_OLD')
    require(mixed[3]>LIMIT,'E_INCONCLUSIVE')
    return dict(S=case['S'],mode=case['mode'],cells=sum(rows),byLabel=totals,
                lowerT=mixed,overBudget16T=mixed[3]-LIMIT)


def main():
    src,out = map(Path,sys.argv[1:])
    data = json.loads(src.read_bytes())
    require(data['projectID']==PROJECT and data['schema']=='sm83-v32-cell-floor-v1'
            and len(data['cases'])==4,'E_HEADER')
    rows = [prove(c) for c in data['cases']]
    result = dict(projectID=PROJECT,schema='sm83-v32-moving-floor-v1',result='PASS',
                  prices=[4,8,12,16,24],cases=rows,budgetT=LIMIT,
                  targetNativeExecuted=False,fullStageAccepted=False)
    out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps([c['lowerT'] for c in rows]))


if __name__=='__main__':
    main()
