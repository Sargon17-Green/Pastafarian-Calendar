# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ዘተፈለጠ በt። ወገነ ጸጋም ይቀድም t፡ ወወገነ የማን ይጠነቀቅ እምt።"""
from hashlib import sha256
from itertools import accumulate
from math import comb,prod
from pathlib import Path
import json
import sys

from sm83_v32_cut_profile import PROJECT, LIMIT, CLOCK, size, pairs, add, merge, start, check


def significant(x):
    return size(x) if x>1 else 0


def minus(a,b):
    return [x-y for x,y in zip(a,b)]


def measure(case):
    s,L = case['S'],case['L']
    m = len(L)
    v = [x-1 for x in L]
    y = list(accumulate(v,initial=s))
    check(m==47 and 0<=s and s+sum(L)<=5778 and all(1<=x<=122 for x in v),'E_DOMAIN')
    end = y[-2]
    # ወሰን እምታሕት በሥርዓተ አሐዱ ምርጫ ቅድመ ምትህብራ።
    lo = [significant(prod(comb(y[i+1]-1,v[i]-1) for i in range(j))) for j in range(m)]
    hi = [significant(prod(comb(y[i+1]-y[j]-1,v[i]-1) for i in range(j+1,m))) for j in range(m)]
    right = [0]*m+[1]
    rs = start()
    lower = 0
    for d in range(end,-1,-1):
        for j in range(m-1,-1,-1):
            if d>y[j]:
                break
            c = comb(y[j+1]-d-1,v[j]-1)
            old = right[j]
            part = c*right[j+1]
            right[j] += part
            add(rs,c,right[j+1],part,old,right[j])
            lower += significant(c)*hi[j]
    expected = right[0]
    check(sha256(format(expected,'x').encode()).hexdigest()==case['countSHA256'],'E_N')
    left = [0]*m
    ls = start()
    active = live = lpeak = 0
    top = None
    best_bytes = best_cost = best_floor = None
    checked = joined = fit = affordable = 0
    stream = sha256()
    for t in range(end+2):
        f = active
        occupied = sum(map(size,right[f:m]))
        check(live==sum(map(size,left)), 'E_LIVE')
        # በምትህብራ ይትነሣእ ነፍስ ወከፍ ጽምድ ድኅረ ንባብ።
        available = live+occupied
        n = 0
        jpeak = available
        js = start()
        for k in range(f,m+1):
            a = left[k-1] if k else 1
            b = right[k]
            if not a:
                continue
            term = a*b
            old = n
            n += term
            add(js,a,b,term,old,n)
            jpeak = max(jpeak,available+size(n)+size(term))
            available -= (size(a) if k else 0)+(size(b) if k<m else 0)
        check(n==expected and (not t or available==0),'E_JOIN')
        # ለምርመራ ባሕቲቱ ይትፈታሕ አሐዱ መስመር ዘየማን።
        # በግብር ወገነ የማን ይበጽሕ እስከt ወይቀውም።
        work = start()
        rpeak = tail = 0
        row = []
        for j in range(f,m):
            c = comb(y[j+1]-t-1,v[j]-1)
            new = right[j]
            part = c*right[j+1]
            right[j] -= part
            check(right[j]>=0 and (right[j]==0)==(t==y[j]),'E_RIGHT')
            add(work,c,right[j+1],part,right[j],new)
            row.append((j,c,size(new),size(right[j]),size(c)+size(part)+(size(right[m]) if j==m-1 else 0)))
        for j,c,after,before,tmp in reversed(row):
            tail += after
            rpeak = max(tail+tmp,before+rpeak)
        check(tail==occupied,'E_RPEAK')
        cells = merge(ls,rs)
        check(cells[0]==sum(z+1 for z in y[:-1]) and cells[1]>=lower,'E_COST')
        cost = merge(cells,js)
        mem = max(lpeak,live+rpeak,jpeak)
        io = 8*(cost[2]+cost[3])
        time = max(4*cost[1],io)
        if t and t<=end:
            checked += 1
            joined += js[0]
            fit += int(mem<=LIMIT)
            affordable += int(time<=CLOCK and mem<=LIMIT)
            score = (max(0,mem-LIMIT),time,mem,t)
            if top is None or score<top[0]:
                top = (score,dict(t=t,first=f,left=ls[:],right=rs[:],join=js,
                                  leftPeak=lpeak,rightPeak=rpeak,leftAtCut=live,rightAtCut=occupied,
                                  joinPeak=jpeak,peakBytes=mem,traffic8T=io,schoolbook4T=4*cost[1]))
            best_bytes = min(best_bytes or (mem,t),(mem,t))
            best_cost = min(best_cost or (time,t),(time,t))
            best_floor = min(best_floor or (4*lower,t),(4*lower,t))
            fields = [t,f,*ls,*rs,*js,lpeak,rpeak,live,occupied,jpeak,lower]
            stream.update((','.join(map(str,fields))+'\n').encode())
        if t>end:
            break
        rs = minus(rs,work)
        for j,c,_,_,_ in row:
            lower += significant(c)*(lo[j]-hi[j])
            pred = left[j-1] if j else 1
            part = c*pred
            old = left[j]
            left[j] += part
            add(ls,c,pred,part,old,left[j])
            live += size(left[j])-size(old)
            lpeak = max(lpeak,live+size(part)+size(c))
        if y[f]==t:
            if f:
                live -= size(left[f-1])
                left[f-1] = 0
            active += 1
    check(checked==end and active==m and rs==start() and left[-1]==expected, 'E_END')
    return dict(S=s,L=L,countSHA256=case['countSHA256'],Nbits=expected.bit_length(),
                thresholds=checked,joinTerms=joined,withinPayload=fit,withinBoth=affordable,
                selected=top[1],minBytesAndTIndex=best_bytes,minScoreAndTIndex=best_cost,
                minFloorAndTIndex=best_floor,traceSHA256=stream.hexdigest())


def main():
    source,output = map(Path,sys.argv[1:])
    data = json.loads(source.read_bytes())
    check(data['projectID']==PROJECT and data['schema']=='sm83-v32-cut-profile-v1' and
          len(data['cases'])==2,'E_HEADER')
    cases = []
    for row in data['cases']:
        result = measure(row)
        cases.append(result)
        print(json.dumps({k:v for k,v in result.items() if k!='L'}),flush=True)
    out = dict(schema='sm83-v32-threshold-v1',projectID=PROJECT,result='PASS',cases=cases,
               limitBytes=LIMIT,limitT=CLOCK,targetNativeExecuted=False,fullStageAccepted=False)
    output.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
