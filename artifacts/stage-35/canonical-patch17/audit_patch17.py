import csv,sys
from pathlib import Path
from collections import defaultdict
p=Path(sys.argv[1])
def read(name):
    with (p/name).open(newline='') as f: return list(csv.DictReader(f))
def grouped(name):
    out=defaultdict(list)
    for r in read(name):
        out[r['label']].append(tuple(int(r[k]) for k in ('candidate_rank','open_pos','close_pos','day_length','source_ord')))
    return out
a,b=grouped('patch17_actual.csv'),grouped('patch17_legacy.csv')
cases=read('patch17_cases.csv')
assert len(cases)==518 and len({r['label'] for r in cases})==len(cases)
total=0
for f in cases:
    name=f['label']; d=list(map(int,f['days'].strip('{}').split(','))); c=int(f['c'])
    candidates=[(i+1,j+1,d[j]-d[i]) for i in range(len(d)) for j in range(i+6,len(d)) if 252<=d[j]-d[i]<=5778 and d[i]<c<=d[j]]
    src=sorted(candidates,reverse=True)
    ords={v:k for k,v in enumerate(src,1)}
    old=sorted(src,key=lambda v:v[2]); new=sorted(src,key=lambda v:(v[2],v[0]))
    assert b[name]==[(k,*v,ords[v]) for k,v in enumerate(old,1)],name
    assert a[name]==[(k,*v,ords[v]) for k,v in enumerate(new,1)],name
    assert [v[3] for v in a[name]]==[v[3] for v in b[name]],name
    total+=len(new)
assert set(a)==set(b)=={r['label'] for r in cases}
assert sum(x!=y for x,y in zip(a['tie'],b['tie']))==12
print(f'PATCH17_INDEPENDENT_AUDIT=PASS CASES={len(cases)} POSITIONS={total}')
