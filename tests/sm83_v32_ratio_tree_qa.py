# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ምሕዳሰ ዕፅ በክፍለት ዘእንበለ ፍታሐ ኵሉ H።"""
from hashlib import sha256
from itertools import accumulate
from math import comb, gcd
from pathlib import Path
import json
import sys

from sm83_v32_common_divisor_qa import SKEW, H_HASH, digest, check

LIMIT = 98134
CLOCK = 8426880000


def width(x):
    return (x.bit_length()+7)//8


def exact(x, y):
    a,b = divmod(x,y)
    check(not b and a>0, 'E_RATIO')
    return a


def reduce_pair(x, y):
    g = gcd(x,y)
    return exact(x,g), exact(y,g)


def pairs(a,b):
    return width(a)*width(b) if min(a,b)>1 else 0


def audit_state(f,root,q,r):
    # ለምርመራ ባሕቲቱ ይትፈታሕ H።
    g = root
    h = [0]*(len(q)-f)
    for j in range(len(q)-1, f-1, -1):
        h[j-f] = q[j]*g
        if j>f:
            check(gcd(r[j-1],q[j]) == 1, 'E_GCD')
            g *= r[j-1]
    check(q[f]==1, 'E_UNIT')
    return h


def solve(s,L,stops=(),tiny=False):
    m = len(L)
    check(0<=s and m<=47 and all(2<=n<=123 for n in L) and s+sum(L)<=5778, 'E_DOMAIN')
    if not m:
        return 1, {}
    v = [n-1 for n in L]
    y = list(accumulate(v,initial=s))
    # በd=0 ይኹን H_j/H_(j−1)=v_j/y_(j+1)።
    q = [1]
    r = []
    initial = 1
    for j,t in enumerate(v):
        initial *= comb(y[j+1]-1,t-1)
        if j:
            a,b = reduce_pair(q[-1]*t,y[j+1])
            q.append(a)
            r.append(b)
    root = exact(initial,q[-1])
    f = 0
    live = width(root)+sum(map(width,q[1:]))+sum(map(width,r))
    peak = [live,0]
    peak_live = [live,0,0]
    scratch = [0]
    product_cost = drops = updates = 0
    pass_time = pass_bytes = None
    traces = []
    u = comb(y[1]-1,v[0]-1)
    for d in range(y[-2]+1):
        if d:
            X = y[m]-d+1
            if d <= s:
                u1 = comb(y[1],v[0])-comb(y[1]-d-1,v[0])
                b,a = u1*(y[1]-d+1),u*X
                u = u1
            else:
                b,a = y[f+1]-d+1,X
            remove = y[f+1]==d
            if f==m-1:
                root1 = exact(root*b,a)
            else:
                B,A = reduce_pair(b*r[f],a)
                for j in range(f+1,m):
                    z = y[j+1]-d
                    D = z*X
                    check(z>0,'E_Z')
                    # G′_(j−1)/G_j=B/A። ይቀድም ንባበ Q_j ዘቀደመ።
                    product_cost += pairs(A,q[j])+pairs(B,q[j-1])
                    p = A*q[j]*z*(z+1)
                    t = B*q[j-1]*v[j]*X
                    e = p+t
                    extra = width(A)+width(B)+width(p)+width(t)+width(e)
                    if live+extra > scratch[0]:
                        scratch = [live+extra,d,j,live,width(A),width(B),width(p),width(t),width(e)]
                    if pass_bytes is None and live+extra>LIMIT:
                        pass_bytes = [d,j,live,extra]
                    if pass_time is None and 4*product_cost>CLOCK:
                        pass_time = [d,j,product_cost]
                    drop = remove and j==f+1
                    g = e if drop else gcd(e,B*D)
                    live -= width(q[j])+width(r[j-1])
                    q[j] = exact(e,g)
                    if drop:
                        check(q[j]==1, 'E_DROP')
                        r[j-1]=0
                    else:
                        r[j-1] = exact(B*D,g)
                        live += width(q[j])+width(r[j-1])
                    if live>peak_live[0]:
                        peak_live = [live,d,j]
                    if j+1<m:
                        B,A = reduce_pair(g*r[j],D*A)
                    else:
                        root1 = exact(root*g,D*A)
                    updates += 1
            if remove:
                f += 1
                drops += 1
            live += width(root1)-width(root)
            root = root1
            if live>peak[0]:
                peak = [live,d]
            if live>peak_live[0]:
                peak_live = [live,d,m]
        check(live==width(root)+sum(map(width,q[f+1:]))+sum(map(width,r[f:])), 'E_LIVE')
        if d in stops or tiny:
            h = audit_state(f,root,q,r)
            if tiny:
                from sm83_v32_hierarchy_tiny import witness
                check(witness(s,L,d) == h, 'E_TINY')
            traces.append(dict(d=d,start=f,liveBytes=live,hSHA256=digest(h),
                               treeSHA256=digest([root,*r[f:],*q[f+1:]]),bytePairs=product_cost))
    check(f==m-1 and drops==m-1 and q[f]==1, 'E_FINAL')
    return root, dict(S=s,L=L,steps=y[-2],drops=drops,updates=updates,
                      persistentPeakBytesAndD=peak,mixedPeakBytesDAndJ=peak_live,
                      scratchWitnessBytesDAndJLiveABPTE=scratch,
                      firstExplicitScratchOverLimit=pass_bytes,
                      coefficientBytePairs=product_cost,schoolbook4TLower=4*product_cost,
                      firstSchoolbookOverLimit=pass_time,traces=traces,
                      Nbits=root.bit_length(),countSHA256=sha256(format(root,'x').encode()).hexdigest())


def main():
    base,skew,hierarchy,output = map(Path,sys.argv[1:])
    check(sha256(base.read_bytes()).hexdigest()=='40f284f669928e0da9497762a1a97f6d7d4fa823daa3b3362b711abb9b039a94', 'E_BASE')
    ref = json.loads(base.read_bytes())
    share = json.loads(hierarchy.read_bytes())
    cases = ref['small']+ref['medium']
    for case in cases:
        n,_ = solve(case['S'],case['L'])
        check(str(n)==case['N'], 'E_N')
    tiny = []
    for s,L in [(0,[4]),(2,[4]),(1,[4,3,2]),(0,[2,2,2,3]),(2,[3,4,4])]:
        n,row = solve(s,L,tiny=True)
        tiny.append(dict(S=s,L=L,N=n,states=len(row['traces'])))
    tested = []
    for row in [json.loads(skew.read_bytes()), next(c for c in ref['full'] if c['tag']=='L5778')]:
        s,L = row['S'],row['L']
        n,record = solve(s,L,[0,1,s,1200,1201,1530,s+L[0]-1,s+sum(L[:-1])-len(L)+1])
        check(record['countSHA256']==row['countSHA256'] and record['Nbits']==row['Nbits'], 'E_FULL')
        if L==SKEW:
            item, = [item for item in record['traces'] if item['d']==1200]
            check(item['hSHA256']==H_HASH and item['treeSHA256']==share['prefixTree']['packedSHA256'],'E_PATH')
            check(item['liveBytes']==share['prefixTree']['separateBytes'],'E_LAYOUT')
        tested.append(record)
        print(json.dumps({k:v for k,v in record.items() if k not in ('L','traces')}),flush=True)
    report = dict(schema='sm83-v32-ratio-tree-v1',projectID=ref['projectID'],result='PASS',
                  limitBytes=LIMIT,budgetT=CLOCK,smallAndMedium=len(cases),tiny=tiny,full=tested,
                  targetNativeExecuted=False,fullStageAccepted=False)
    output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')


if __name__ == '__main__':
    main()
