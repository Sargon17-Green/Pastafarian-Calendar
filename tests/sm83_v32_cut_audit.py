# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ምርመራ ዘምርጫ ወወሰናት ዘሥርዓተ ብዜት በክልኤቱ ወገን።"""
from itertools import accumulate, combinations
from math import comb, prod
from pathlib import Path
import json
import sys

PHASES = ('seed','left','join','inverse')
T = 8426880000
B = 98134


def check(ok,reason):
    if not ok:
        raise ValueError(reason)


def width(x):
    return (x.bit_length()+7)//8 if x>1 else 0


def bounds(v,s,h):
    # እምቀዳሚ ክፍል ዘU ወድኅራዊ ምርጫ ዘF አቅም ወሰነ ብዜት።
    y = list(accumulate(v,initial=s))
    m = len(v)
    left,right = [],[]
    for j in range(m):
        c = sum(width(comb(x+v[j]-1,v[j]-1)) for x in range(y[j]+1))
        l = prod(comb(y[i+1]-1,v[i]-1) for i in range(j))
        r = comb(y[m]-y[j]+h,h)*prod(comb(y[i+1]-y[j]-1,v[i]-1) for i in range(j+1,m))
        left.append(c*width(l))
        right.append(c*width(r))
    return left,right,y


def price(cut,omit):
    rows = [cut[k] for k in PHASES if k not in omit]
    return max(sum(a[1] for a in rows)*4, sum(a[2]+a[3] for a in rows)*8)


def key(x):
    return max(0,max(x['phasePeaks'])-B),price(x,()),max(x['phasePeaks']),x['p'],x['mode']


def audit(case,lower):
    s,L,allcuts = case['S'],case['L'],case['cuts']
    check((s,L)==(lower['S'],lower['L']), 'E_DOMAIN')
    m = len(L)
    summary = []
    for mode in ('direct','mirror'):
        v = [r-1 for r in L]
        if mode=='direct':
            l,r,y = bounds(v,s,0)
        else:
            l,r,y = bounds(v[::-1],0,s)
        rows = [c for c in allcuts if c['mode']==mode]
        check(sorted(c['p'] for c in rows)==list(range(1,m)),'E_SET')
        chosen = min(rows,key=key)
        check(chosen in case['selected'],'E_PICK')
        floors = []
        for c in rows:
            p = c['streamCut']
            check(p==(c['p'] if mode=='direct' else m-c['p']),'E_P')
            a,b = sum(l[:p]),sum(r[p:])
            check(a<=c['left'][1] and b<=c['seed'][1],'E_FLOOR')
            if mode=='direct':
                f = lower['cuts'][p-1]
                check((a,b)==(f['leftPairs'],f['directRightPairs']),'E_DIRECT')
            floors.append((4*(a+b),c['p']))
            check(c['countSHA256']==case['countSHA256'],'E_COUNT')
            check(c['left'][0]==sum(y[:p])+p and c['seed'][0]==sum(y[p:m])+m-p,'E_CELLS')
            check(c['join'][0]==y[p-1]+1 and c['inverse'][0]==(m-p)*y[p-1],'E_JOIN')
            check(sum(c['joinPeak'][1:])==c['phasePeaks'][2] and c['peakBytes']==max(c['phasePeaks']),'E_SPACE')
            check(c['scoreT']==price(c,()) and c['schoolbook4T']==sum(c[k][1] for k in PHASES)*4 and
                  c['traffic8T']==sum(c[k][2]+c[k][3] for k in PHASES)*8, 'E_COST')
        floor,p0 = min(floors)
        check(floor>T,'E_OPEN')
        summary.append(dict(mode=mode,lowerT=floor,lowerP=p0,selectedP=chosen['p'],
                            selectedT=chosen['scoreT'],selectedBytes=chosen['peakBytes'],
                            cutsWithinPayload=sum(c['peakBytes']<=B for c in rows)))
    check(len(allcuts)==2*(m-1) and len(case['selected'])==2,'E_SCOPE')
    choice = min(allcuts,key=key)
    check(case['choice']==[choice['mode'],choice['p']],'E_TOTAL')
    fit = [c for c in allcuts if c['peakBytes']<=B]
    # እመ ይትነሣእ ኵሉ ዋጋ ዘክፍል ምስለ ዝክር ዘኢተወለጠ።
    changes = []
    for n in (1,2):
        for omit in combinations(PHASES,n):
            costs = sorted((price(c,omit),c['mode'],c['p']) for c in fit)
            best,mode,p = costs[0]
            changes.append(dict(omit=omit,residualT=best,mode=mode,p=p,remainingT=T-best,
                                possible=sum(v<=T for v,_,_ in costs)))
    return dict(S=s,profiles=len(allcuts),modes=summary,payloadWithin=len(fit),
                bothWithin=sum(c['scoreT']<=T for c in fit),omissions=changes)


def main():
    source,floor,out = map(Path,sys.argv[1:])
    data,lo = [json.loads(f.read_bytes()) for f in (source,floor)]
    check(data['projectID']==lo['projectID']=='PC-BRANCH-SM83-ASSEMBLY-GEEZ','E_PROJECT')
    check(data['limitBytes']==B and data['limitT']==T and len(data['cases'])==len(lo['cases'])==2,'E_HEADER')
    cases = [audit(c,l) for c,l in zip(data['cases'],lo['cases'])]
    report = dict(schema='sm83-v32-cut-audit-v1',projectID=data['projectID'],result='PASS',
                  cases=cases,limitT=T,limitBytes=B,targetNativeExecuted=False,fullStageAccepted=False)
    out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    for c in cases:
        print(json.dumps(c['modes']))


if __name__ == '__main__':
    main()
