# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""መፍለጢያ በt፡ ምስክር ለነፍስ ወከፍ ብዜት በቍጽረ ሥርዓታተ ግብራት።"""
import json
import sys
from hashlib import sha256
from itertools import accumulate
from math import comb
from pathlib import Path


PROJECT = 'PC-BRANCH-SM83-ASSEMBLY-GEEZ'
BASE = '40f284f669928e0da9497762a1a97f6d7d4fa823daa3b3362b711abb9b039a94'


def check(ok, name):
    if not ok:
        raise ArithmeticError(name)


def split(v, y, t):
    # ጸጋም በd<t እምንኡስ እስከ ዐቢይ። left[k]=U_(k−1)(t−1)።
    m = len(v)
    left = [1]+[0]*m
    for d in range(t):
        for j in range(m):
            x = y[j]-d
            if x >= 0:
                left[j+1] += left[j]*comb(x+v[j]-1,v[j]-1)
    # የማን በd≥t እምዐቢይ እስከ ንኡስ። right[k]=F_k(y_k−t)።
    right = [0]*m+[1]
    for d in range(y[-2] if m else -1,t-1,-1):
        for j in reversed(range(m)):
            x = y[j]-d
            if x >= 0:
                right[j] += right[j+1]*comb(x+v[j]-1,v[j]-1)
    return left, right


def events(s, lengths):
    # ሰንሰለተ S ወሰንሰለተ ነፍስ ወከፍ ምልክት።
    # መካነ ግብር በዝንቱ መዝገብ መለያሁ ባሕቲቱ ውእቱ።
    pred = []
    marks = {}
    previous_start = None
    for j,n in enumerate([s]+lengths, start=-1):
        start = len(pred)
        for i in range(n):
            pred.append(1 << (start+i-1) if i else 0)
        if j >= 0:
            marks[start] = j
            if previous_start is not None:
                pred[start] |= 1 << previous_start
            if start:
                pred[-1] |= 1 << (start-1)
            previous_start = start
    return pred, marks


def ideals(pred, marks, t):
    # ውስተ ዘተፈጸሙ ግብራት ይትዐቀብ ቍጽረ ሥርዓታት ለነፍስ ወከፍ k።
    m = len(marks)
    layer = {0: [1]+[0]*m}
    for position in range(len(pred)):
        following = {}
        for mask,counts in layer.items():
            for i,required in enumerate(pred):
                bit = 1 << i
                if mask & bit or required & ~mask:
                    continue
                add = int(i in marks and position-marks[i] < t)
                vector = following.setdefault(mask | bit,[0]*(m+1))
                for k,n in enumerate(counts):
                    if n:
                        vector[k+add] += n
        layer = following
    return layer[(1 << len(pred))-1]


def audit(case):
    s,L,N = case['S'],case['L'],int(case['N'])
    m = len(L)
    v = [r-1 for r in L]
    y = list(accumulate(v,initial=s))
    pred,marks = events(s,L)
    # ለm=0 አልቦ ምልክት፤ ፈትን t=0…S+1 ለN=1።
    last = (y[m-1] if m else s)+1
    matrix = []
    for t in range(last+1):
        u,f = split(v,y,t)
        terms = [a*b for a,b in zip(u,f)]
        expected = ideals(pred,marks,t)
        check(terms == expected, ('E_PRODUCT',s,L,t))
        check(sum(terms) == N, ('E_TOTAL',s,L,t))
        check(all(f[k]==0 for k in range(m) if t>y[k]), 'E_SUPPORT')
        matrix.append(terms)
    check(matrix[0] == [N]+[0]*m and matrix[-1] == [0]*m+[N], 'E_ENDPOINT')
    return dict(S=s,L=L,N=N,productsByThreshold=matrix)


def main():
    source,out = map(Path,sys.argv[1:])
    raw = source.read_bytes()
    check(sha256(raw).hexdigest()==BASE, 'E_SHA256')
    ref = json.loads(raw)
    check(ref['projectID']==PROJECT, 'E_PROJECT')
    cases = [audit(c) for c in ref['small']+ref['medium']]
    check(len(cases)==109, 'E_CASES')
    rows = [row for c in cases for row in c['productsByThreshold']]
    totals = dict(cases=len(cases),thresholds=len(rows),products=sum(map(len,rows)),
                  zeroProducts=sum(row.count(0) for row in rows),
                  emptyCases=sum(not c['L'] for c in cases),
                  emptyThresholds=sum(len(c['productsByThreshold']) for c in cases if not c['L']))
    result = dict(projectID=PROJECT,schema='sm83-v32-threshold-tiny-v1',result='PASS',
                  sourceSHA256=BASE,totals=totals,cases=cases,
                  targetNativeExecuted=False,fullStageAccepted=False)
    out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(totals))


if __name__ == '__main__':
    main()
