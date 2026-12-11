# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""በመሠረተ C(x+k,k) እምድኅሪት ዘይትቈጸር N።"""
from functools import lru_cache
from hashlib import sha256
from math import comb
from pathlib import Path
import json
import sys


def check(ok, message):
    if not ok:
        raise ValueError(message)


def size(n):
    return (n.bit_length()+7)//8


def cost(a,b):
    return size(a)*size(b) if a>1 and b>1 else 0


def shift(c,x,y):
    a,r = divmod(c*x,y)
    check(r==0 and a>0,'E_DIV')
    return a


def oracle(s,v):
    # መሠረት በምልኡ ለንኡሳን ባሕቲቱ።
    @lru_cache(None)
    def direct(j,x):
        if j==len(v):
            return 1
        return sum(comb(i+v[j]-1,v[j]-1)*direct(j+1,i+v[j]) for i in range(x+1))
    a = [1]
    rows = {}
    for j in reversed(range(len(v))):
        b = [0]*v[j]
        for r in range(len(a)):
            b.append(sum(a[r:])*comb(v[j]+r-1,r))
        for x in {0,1,s}:
            check(sum(z*comb(x+k,k) for k,z in enumerate(b))==direct(j,x),'E_BASIS')
        rows[j] = a = b
    return rows


def count(s,L,small=False):
    m = len(L)
    v = [t-1 for t in L]
    check(s>=0 and m<=47 and all(1<=n<=122 for n in v) and s+sum(L)<=5778,'E_INPUT')
    if m==0:
        return 1,dict(cells=0)
    rows = oracle(s,v) if small else None
    D = [sum(v[j:]) for j in range(m+1)]
    c = [comb(D[j]-1,v[j]-1) for j in range(m)]
    w = comb(s+D[0],s)
    a = [0]*m+[1]
    live = 0
    weights = sum(map(size,c))
    peak = witness = inner = end = cells = 0
    top = m-1
    for t in range(D[1]+1):
        while t>D[top+1]:
            if top+1<m:
                live -= size(a[top+1])
                a[top+1] = 0
            top -= 1
        for j in range(top,-1,-1):
            x = D[j+1]-t
            prev = a[j+1]
            beta = prev*c[j]
            check(beta>0,'E_POSITIVE')
            if small:
                check(beta==rows[j][D[j]-t], 'E_TERM')
            inner += cost(prev,c[j])
            before = size(a[j])
            if j:
                a[j] += beta
                extra = size(beta)
            else:
                term = beta*w
                end += cost(beta,w)
                a[0] += term
                extra = size(beta)+size(term)
            live += size(a[j])-before
            now = live+weights+size(w)
            peak = max(peak,now)
            witness = max(witness,now+extra)
            weights -= size(c[j])
            c[j] = shift(c[j],x,x+v[j]-1) if x else 0
            weights += size(c[j])
            cells += 1
        if t<D[1]:
            w = shift(w,D[0]-t,s+D[0]-t)
    check(cells==sum(x+1 for x in D[1:]) and not weights,'E_SUPPORT')
    return a[0],dict(cells=cells,degree=D[0],terminalTerms=D[1]+1,
                     stateWitnessBytes=peak,separateProductsWitnessBytes=witness,
                     innerBytePairs=inner,terminalBytePairs=end,schoolbook4TLower=4*(inner+end))


def main():
    source,skew,output = map(Path,sys.argv[1:])
    check(sha256(source.read_bytes()).hexdigest()=='40f284f669928e0da9497762a1a97f6d7d4fa823daa3b3362b711abb9b039a94','E_BASE')
    base = json.loads(source.read_bytes())
    tiny = base['small']+base['medium']
    total = 0
    for case in tiny:
        n,row = count(case['S'],case['L'],True)
        check(str(n)==case['N'],'E_SMALL')
        total += row['cells']
    full = []
    for case in base['full']+[json.loads(skew.read_bytes())]:
        n,row = count(case['S'],case['L'])
        h = sha256(format(n,'x').encode()).hexdigest()
        check(n.bit_length()==case['Nbits'] and h==case['countSHA256'],'E_COUNT')
        tag = case.get('tag','S1252')
        full.append(dict(tag=tag,S=case['S'],L=case['L'],Nbits=n.bit_length(),countSHA256=h,**row))
        print(json.dumps(dict(tag=tag,**row)),flush=True)
    report = dict(projectID=base['projectID'],schema='sm83-v32-rising-basis-v1',result='PASS',
                  smallAndMedium=len(tiny),tinyCoefficients=total,full=full,
                  targetNativeExecuted=False,fullStageAccepted=False)
    output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')


if __name__ == '__main__':
    main()
