from pathlib import Path
import csv, sys
from decimal import Decimal
from itertools import combinations
p=Path(sys.argv[1])
def read(name):
    with (p/name).open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))
def integer(s):
    d=Decimal(s)
    assert d.is_finite() and d==d.to_integral_value()
    return int(d)
fixtures={'five500':(5,500),'six251':(6,251),'six252':(6,252),'six5778':(6,5778),'seven5777':(7,5777),'seven5778':(7,5778),'seven5779':(7,5779),'seven5780':(7,5780),'seven5781':(7,5781),'seven5782':(7,5782),'seven3000':(7,3000)}
foundation=-15055671
expected_points={}
for label,(n,total) in fixtures.items():
    q,r=divmod(total,n)
    expected_points[label]={i+1:foundation+i*q+min(i,r) for i in range(n+1)}
gr=read('discovery16_real_gaps.csv')
g={integer(r['k']):integer(r['gap']) for r in gr}
assert len(gr)==len(g)==16 and set(g)==set(range(-8,0))|set(range(1,9))
assert all(42<=v<=963 for v in g.values())
assert all(g[k]==v for k,v in {-2:441,-1:503,1:345,2:818}.items())
expected_points['real']={k+9:foundation+(-sum(g[i] for i in range(k,0)) if k<0 else sum(g[i] for i in range(1,k+1))) for k in range(-8,9)}
points=read('discovery16_points.csv')
assert len(points)==sum(map(len,expected_points.values()))
assert {(r['label'],integer(r['pos']),integer(r['day'])) for r in points}=={(label,i,v) for label,ds in expected_points.items() for i,v in ds.items()}
expected={}
for label,days in expected_points.items():
    for i,j in combinations(sorted(days),2):
        n=j-i; L=days[j]-days[i]
        expected[label,i,j]=(n,L,n>=6 and 252<=L<=5781,n>=6 and 252<=L<=5778)
rows=read('discovery16_pairs.csv')
actual={(r['label'],integer(r['open_pos']),integer(r['close_pos'])):(integer(r['gap_count']),integer(r['day_length']),r['legacy']=='t',r['normative']=='t') for r in rows}
assert all(r['legacy'] in ('t','f') and r['normative'] in ('t','f') for r in rows)
assert len(rows)==len(actual)==len(expected) and actual==expected
legacy=read('discovery16_legacy.csv')
actual_legacy={(r['label'],integer(r['open_pos']),integer(r['close_pos']),integer(r['gap_count']),integer(r['day_length'])) for r in legacy}
want_legacy={(label,i,j,n,L) for (label,i,j),(n,L,old,new) in expected.items() if old}
assert len(legacy)==len(actual_legacy) and actual_legacy==want_legacy
red={k for k,(n,L,old,new) in expected.items() if old!=new}
assert {k for k in red if k[0]!='real'}=={('seven5779',1,8),('seven5780',1,8),('seven5781',1,8)}
print(f'DISCOVERY16_INTEGER_AUDIT=PASS PAIRS={len(rows)} SYNTHETIC_RED=3 REAL_RED={sum(k[0]=="real" for k in red)}')
