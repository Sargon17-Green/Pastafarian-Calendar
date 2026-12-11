# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ወሰነ ዘነፍስ ወከፍ ሕዋስ እምታሕት ለብዜት ወለድምረ አኃዝ።"""
from hashlib import sha256
from itertools import accumulate
from math import comb, prod
from pathlib import Path
import json
import sys

from sm83_v32_cut_floor import BASE, SKEW, LIMIT, PROJECT, width, require, source


def signed_weight(c):
    return ((3*c)^c).bit_count()


def digits_oracle(c):
    # አኃዝ 0,−1,+1፡ ዘይተርፍ 0 ወ1።
    a,b = 0, c.bit_length()+2
    while c:
        if c & 1:
            a,b = a+1,min(a+1,b)
        else:
            a,b = min(a,b+1),b+1
        c >>= 1
    return min(a,b+1)


def measure(s,L,mirror):
    v = [n-1 for n in L]
    if mirror:
        v.reverse()
    h = s if mirror else 0
    y = list(accumulate(v,initial=0 if mirror else s))
    m = len(v)
    rows = []
    exact = 0
    label = sha256()
    for j in range(m):
        low = prod(comb(y[i+1]-1,v[i]-1) for i in range(j))
        high = comb(y[m]-y[j]+h,h)*prod(comb(y[i+1]-y[j]-1,v[i]-1) for i in range(j+1,m))
        u = min(width(low),width(high))
        dense = shifted = min_add = 0
        mixed = [0]*4
        c = 1
        for x in range(y[j]+1):
            if x:
                c,rem = divmod(c*(x+v[j]-1),x)
                require(not rem,'E_DIV')
            if x in (0,1,y[j]//2,y[j]):
                require(c==comb(x+v[j]-1,v[j]-1) and signed_weight(c)==digits_oracle(c),'E_DIGITS')
                exact += 1
            odd = c//(c & -c)
            steps = (signed_weight(c)-1).bit_length()
            dense += 4*width(c)*u
            shifted += 4*width(odd)*u
            min_add += steps*u
            for i,price in enumerate((4,8,16,24)):
                mixed[i] += min(4*width(odd),price*steps)*u
            label.update(bytes((steps,width(odd))))
        rows.append(dict(j=j,y=y[j],left=width(low),right=width(high),widthLower=u,
                         dense4T=dense,shiftFree4T=shifted,opBytes=min_add,mixed=mixed))
    return dict(mode='mirror' if mirror else 'direct',S=s,L=L,rows=rows,
                cells=sum(x+1 for x in y[:-1]),oracleChecks=exact,traceSHA256=label.hexdigest(),
                dense4T=sum(row['dense4T'] for row in rows),
                shiftFree4T=sum(row['shiftFree4T'] for row in rows),
                opBytes=sum(row['opBytes'] for row in rows),
                mixed=[sum(row['mixed'][i] for row in rows) for i in range(4)])


def main():
    base,skew,out = map(Path,sys.argv[1:])
    require(all(digits_oracle(n)==signed_weight(n) for n in range(65536)),'E_EXHAUSTIVE')
    full = next(c for c in source(base,BASE)['full'] if c['tag']=='L5778')
    cases = []
    for data in (full,source(skew,SKEW)):
        for mirror in (False,True):
            record = measure(data['S'],data['L'],mirror)
            print(json.dumps({k:v for k,v in record.items() if k not in ('L','rows')}))
            cases.append(record)
    result = dict(schema='sm83-v32-cell-floor-v1',projectID=PROJECT,result='PASS',cases=cases,
                  exhaustive=65536,prices=[4,8,16,24],budgetT=LIMIT,
                  targetNativeExecuted=False,fullStageAccepted=False)
    out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')


if __name__ == '__main__':
    main()
