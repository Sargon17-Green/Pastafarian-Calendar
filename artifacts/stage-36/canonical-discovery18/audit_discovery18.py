import csv,sys
from pathlib import Path
from collections import defaultdict
from decimal import Decimal
p=Path(sys.argv[1])
def read(n):
    with (p/n).open(newline='') as f: return list(csv.DictReader(f))
def integer(x):
    d=Decimal(x); assert d.is_finite() and d==int(d); return int(d)
ys=defaultdict(list)
for r in read('discovery18_years.csv'):
    ys[r['label']].append(tuple(integer(r[k]) for k in ('yr','o','k')))
assert set(ys)=={'synthetic','real'}
exp={}
for label,rows in ys.items():
    rows.sort()
    assert len(rows)==(5 if label=='synthetic' else 3)
    assert all(252<=k-o<=5778 for _,o,k in rows)
    assert all(a[0]+1==b[0] and a[2]==b[1] for a,b in zip(rows,rows[1:]))
    anchor=next(o+1 for n,o,k in rows if n==5000)
    for n,o,k in rows:
        for t in range(o+1,k+1): exp[label,t]=(n,5000+(t-anchor)//365)
seen=set(); counts=defaultdict(lambda:[0,0])
for r in read('discovery18_results.csv'):
    k=r['label'],integer(r['target']);v=integer(r['expected']),integer(r['legacy'])
    assert k not in seen and exp[k]==v,k
    seen.add(k);counts[k[0]][0]+=1;counts[k[0]][1]+=v[0]!=v[1]
assert seen==set(exp) and counts['synthetic'][0]==4300
assert exp['real',-15053459]==(5000,5011)
r=read('discovery18_actual_path.csv')
assert len(r)==1 and integer(r[0]['legacy'])==5011 and integer(r[0]['normative'])==5000
for label in sorted(counts):
    n,red=counts[label];assert 0<red<n
    print(f'DISCOVERY18_{label.upper()}_AUDIT=PASS CASES={n} RED={red}')
