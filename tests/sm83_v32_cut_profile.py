# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ዋጋ ዘነፍስ ወከፍ መፍለጢያ ለክልኤቱ ሥርዓት።"""
from hashlib import sha256
from itertools import accumulate
from math import comb
from pathlib import Path
import json
import sys

LIMIT = 98134
CLOCK = 8426880000
PROJECT = 'PC-BRANCH-SM83-ASSEMBLY-GEEZ'


def check(ok,why):
    if not ok:
        raise ArithmeticError(why)


def size(n):
    return (n.bit_length()+7)//8


def pairs(x,y):
    return size(x)*size(y) if x>1 and y>1 else 0


def start():
    return [0,0,0,0]


def merge(a,b):
    return [a[0]+b[0],a[1]+b[1],a[2]+b[2],a[3]+b[3]]


def add(a,x,y,z,old,new):
    # ብዜት z=x·y ይትጸሐፍ ወይትነበብ ቅድመ ድምር ወምንሣእ።
    a[0] += 1
    a[1] += pairs(x,y)
    a[2] += size(x)+size(y)+size(z)+size(old)
    a[3] += size(z)+size(new)


def suffix(lengths):
    sums = [0]*(len(lengths)+1)
    for j in reversed(range(len(lengths))):
        sums[j] = sums[j+1]+lengths[j]
    return sums


def profile(case,mode):
    mirror = mode=='mirror'
    s,L = case['S'],case['L']
    m = len(L)
    check(m==47 and s>=0 and all(2<=n<=123 for n in L) and s+sum(L)<=5778,'E_INPUT')
    v = [x-1 for x in (L[::-1] if mirror else L)]
    y = list(accumulate(v,initial=0 if mirror else s))
    h = s if mirror else 0
    # በየማን ይትደለው F_j(y_j) በዘይንእስ d። ዝክረ መነሻ ይበዝኅ እስከ d=0።
    right = [0]*m
    seed = [start() for _ in range(m)]
    extra = [0]*m
    for d in range(y[-2],-1,-1):
        if not d:
            pre = list(map(size,right))
        base = comb(y[-1]-d+h,h)
        for j in range(m-1,0,-1):
            if y[j]<d:
                break
            c = comb(y[j+1]-d-1,v[j]-1)
            r = right[j+1] if j+1<m else base
            term = c*r
            old = right[j]
            right[j] += term
            add(seed[j],c,r,term,old,right[j])
            if not d:
                extra[j] = size(c)+size(term)+(size(base) if j+1==m else 0)
    peak_seed = [0]*m
    post = suffix(list(map(size,right)))
    for j in range(m-1,0,-1):
        peak_seed[j] = max(post[j]+extra[j],pre[j]+(peak_seed[j+1] if j+1<m else 0))
        if j+1<m:
            seed[j] = merge(seed[j],seed[j+1])
    seed_hash = [sha256(''.join(format(z,'x')+'\n' for z in right[p:]).encode()).hexdigest()
                 for p in range(m)]
    # ውስተ ፍትነት ባሕቲቱ ይትካፈሉ አካፍለ ስሌት ለኵሉ p።
    u = [0]*m
    n = [0]*m
    digests = [sha256() for _ in range(m)]
    left = [start() for _ in range(m)]
    inverse = [start() for _ in range(m)]
    join = [start() for _ in range(m)]
    phases = [[peak_seed[p],0,0,0] for p in range(m)]
    scratch = [0]*m
    join_live = [None]*m
    a = 0
    for d in range(y[m-2]+1):
        while y[a]<d:
            if a:
                u[a-1]=0
            a += 1
        old_right = list(map(size,right))
        occupied = suffix(old_right)
        live = size(u[a-1]) if a else 0
        high = live
        prefix = start()
        # ጸጋም እስከ p−2 ባሕቲቱ ይዕቀብ U። ለp−1 ብዜት B ባሕቲቱ።
        for j in range(a,m-1):
            p = j+1
            c = comb(y[j+1]-d-1,v[j]-1)
            pred = u[j-1] if j else 1
            mass = pred*c
            left[p] = merge(left[p],prefix)
            left[p] = merge(left[p],[1,pairs(c,pred),size(c)+size(pred),size(mass)])
            phases[p][1] = max(phases[p][1],occupied[p]+size(n[p])+max(high,live+size(mass)+size(c)))
            r = right[p]
            check(mass>0 and r>0,'E_SIGN')
            digests[p].update((format(mass,'x')+','+format(r,'x')+'\n').encode())
            product = mass*r
            old_n = n[p]
            n[p] += product
            add(join[p],mass,r,product,old_n,n[p])
            temp = size(mass)+size(product)
            scratch[p] = max(scratch[p],temp)
            total = live+occupied[p]+size(n[p])+temp
            if total>phases[p][2]:
                phases[p][2] = total
                join_live[p] = [d,live,occupied[p],size(n[p]),size(mass),size(product)]
            # ለመፍለጢያ ዘይትሎ ይደሉ ምሕዳሰ U_j።
            before = u[j]
            u[j] += mass
            add(prefix,c,pred,mass,before,u[j])
            live += size(u[j])
            high = max(high+size(before),live+size(mass)+size(c))
            extra[p] = live-size(u[j])
        if d==y[m-2]:
            break
        # F_j(y_j−d−1) ይትረከብ በምንሣእ በዘይዓቢ j።
        first = a+1+int(y[a]==d)
        base = comb(y[-1]-d+h,h)
        parts = [None]*m
        for j in range(first,m):
            c = comb(y[j+1]-d-1,v[j]-1)
            r = right[j+1] if j+1<m else base
            before = right[j]
            delta = c*r
            right[j] -= delta
            check(right[j]>0,'E_RIGHT')
            stats = start()
            add(stats,c,r,delta,before,right[j])
            parts[j] = (stats,size(c)+size(delta)+(size(base) if j+1==m else 0))
        high = 0
        back = start()
        for p in range(m-1,first-1,-1):
            stats,temp = parts[p]
            back = merge(back,stats)
            inverse[p] = merge(inverse[p],back)
            high = max(occupied[p]+temp,size(right[p])+high)
            phases[p][3] = max(phases[p][3],extra[p]+size(n[p])+high)
    cuts = []
    for p in range(1,m):
        match = sha256(format(n[p],'x').encode()).hexdigest()
        check(match==case['countSHA256'] and n[p].bit_length()==case['Nbits'],'E_N')
        check(join[p][0]==y[p-1]+1 and inverse[p][0]==y[p-1]*(m-p),'E_SPAN')
        check(left[p][0]+seed[p][0]==sum(z+1 for z in y[:-1]),'E_ROWS')
        cost = merge(merge(seed[p],left[p]),merge(inverse[p],join[p]))
        peak = max(phases[p])
        cuts.append(dict(mode=mode,p=m-p if mirror else p,streamCut=p,joinTerms=join[p][0],
                         seed=seed[p],left=left[p],inverse=inverse[p],join=join[p],
                         phasePeaks=phases[p],joinScratchBytes=scratch[p],joinPeak=join_live[p],
                         peakBytes=peak,traffic8T=8*(cost[2]+cost[3]),schoolbook4T=4*cost[1],
                         scoreT=max(4*cost[1],8*(cost[2]+cost[3])),
                         seedSHA256=seed_hash[p],pairSHA256=digests[p].hexdigest(),countSHA256=match))
    return sorted(cuts,key=lambda c:c['p'])


def key(row):
    return (max(0,row['peakBytes']-LIMIT),row['scoreT'],row['peakBytes'],row['p'],row['mode'])


def main():
    base,skew,output = map(Path,sys.argv[1:])
    check(sha256(base.read_bytes()).hexdigest()=='40f284f669928e0da9497762a1a97f6d7d4fa823daa3b3362b711abb9b039a94','E_BASE')
    check(sha256(skew.read_bytes()).hexdigest()=='d37d71a14d7d9ee97d693eac1c04dc0352c3a3298b42ce1cf9fb07dd16fa7dd0','E_SKEW')
    full = next(x for x in json.loads(base.read_bytes())['full'] if x['tag']=='L5778')
    cases = []
    for row in [full,json.loads(skew.read_bytes())]:
        cuts = []
        selected = []
        for mode in ['direct','mirror']:
            batch = profile(row,mode)
            choice = min(batch,key=key)
            print(json.dumps([row['S'],mode,choice['p'],choice['peakBytes'],choice['scoreT'],
                              min(x['peakBytes'] for x in batch),sum(x['peakBytes']<=LIMIT for x in batch)]),flush=True)
            cuts.extend(batch)
            selected.append(choice)
        pick = min(selected,key=key)
        cases.append(dict(S=row['S'],L=row['L'],countSHA256=row['countSHA256'],
                          selected=selected,choice=[pick['mode'],pick['p']],cuts=cuts))
    report = dict(schema='sm83-v32-cut-profile-v1',projectID=PROJECT,result='PASS',
                  columns=['cells','bytePairs','readBytes','writeBytes'],
                  phaseOrder=['seed','left','join','inverse'],
                  joinColumns=['d','left','right','sum','mass','product'],
                  limitBytes=LIMIT,limitT=CLOCK,cases=cases,
                  targetNativeExecuted=False,fullStageAccepted=False)
    output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')


if __name__ == '__main__':
    main()
