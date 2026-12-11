# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ምርመራ ዘርእሱ በU ወልክዐ ንባብ ወጽሕፈት ዘQ።"""
import json
import sys
from hashlib import sha256
from itertools import accumulate
from math import comb, gcd
from pathlib import Path


def width(n):
    return (n.bit_length()+7)//8


def verify(ok,tag):
    if not ok:
        raise ArithmeticError(tag)


def measure(record,reference):
    s,L = record['S'],record['L']
    verify((s,L)==(reference['S'],reference['L']),'E_INPUT')
    m = len(L)
    v = [t-1 for t in L]
    y = list(accumulate(v,initial=s))
    u = [0]*m
    points = {row['d']:row for row in record['traces']}
    hits = 0
    old_bytes = previous_bytes = written_bytes = cells = 0
    high = [0,-1]
    prior = None
    first = None
    summary = sha256()
    for d in range(y[-2]+1):
        f = next(i for i in range(m) if y[i+1]>d)
        # ለU በመስመር ይትወሰክ ብዜተ ክፍል ሶበ d≤y_j።
        q = [1]*m
        edges = []
        for j in range(f,m):
            if d<=y[j]:
                c = comb(y[j]-d+v[j]-1,v[j]-1)
                u[j] += (u[j-1] if j else 1)*c
            if j==f:
                D = u[j]
                continue
            # G_j=M_j D_j፡ M_(j−1)/M_j=C(y_(j+1)−d,v_j)።
            common = D*comb(y[j+1]-d,v[j])
            D = gcd(common,u[j])
            edges.append(common//D)
            q[j] = u[j]//D
            if prior is not None:
                old_bytes += width(prior[j]) if prior[j]>1 else 0
                previous_bytes += width(q[j-1]) if q[j-1]>1 else 0
                written_bytes += width(q[j]) if q[j]>1 else 0
                cells += 1
                if first is None and 8*(2*(old_bytes+previous_bytes)+written_bytes)>8426880000:
                    first = [d,j]
        packed = [D,*edges,*q[f+1:]]
        length = sum(map(width,packed))
        if length>high[0]:
            high = [length,d]
        summary.update(length.to_bytes(4,'big'))
        if d in points:
            tag = points[d]
            verify(tag['start']==f and tag['liveBytes']==length,'E_WIDTH')
            message = ','.join(format(n,'x') for n in packed).encode()
            verify(sha256(message).hexdigest()==tag['treeSHA256'],'E_TREE')
            hits += 1
        prior = q
    nsha = sha256(format(u[-1],'x').encode()).hexdigest()
    verify(nsha==reference['countSHA256']==record['countSHA256'],'E_N')
    verify(hits==len(record['traces']) and high==record['persistentPeakBytesAndD'],'E_PEAK')
    verify(cells==record['updates']-record['drops'],'E_CELLS')
    one = old_bytes+previous_bytes+written_bytes
    two = one+old_bytes+previous_bytes
    return dict(S=s,L=L,cells=cells,matchedTrees=hits,peak=high,countSHA256=nsha,
                payloadBytesSequenceSHA256=summary.hexdigest(),
                oldQReadBytes=old_bytes,previousQReadBytes=previous_bytes,newQWriteBytes=written_bytes,
                oneReadPass8T=8*one,twoReadPass8T=8*two,firstTwoPassOverLimit=first)


def main():
    source,skew,baseline,out = map(Path,sys.argv[1:])
    ref = json.loads(baseline.read_bytes())
    case = next(c for c in ref['full'] if c['tag']=='L5778')
    inputs = [json.loads(skew.read_bytes()),case]
    original = json.loads(source.read_bytes())
    verify(len(original['full'])==len(inputs),'E_LENGTH')
    rows = []
    for trace,expected in zip(original['full'], inputs):
        result = measure(trace,expected)
        print(json.dumps({k:v for k,v in result.items() if k!='L'}),flush=True)
        rows.append(result)
    result = dict(schema='sm83-v32-ratio-tree-traffic-v1',projectID=ref['projectID'],
                  result='PASS',budgetT=8426880000,assumedTPerByte=8,cases=rows,
                  targetNativeExecuted=False,fullStageAccepted=False)
    out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')


if __name__ == '__main__':
    main()
