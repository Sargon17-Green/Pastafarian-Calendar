"""PC-BRANCH-LOGO-IDO. Nombrar cifro-produkti sen inferar tempo."""
from bisect import bisect_right
from math import comb
import json,sys
from pathlib import Path
from logo_date_general_meter_v1 import vector
from logo_date_oracle_v1 import sha

if not __debug__:raise RuntimeError()
if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(10000)
v=vector()
powers=[10**(6*k) for k in range(1200)]
def width(x):
    k=bisect_right(powers,x)
    assert 0<k<len(powers)
    return k
n=sum(m-1 for m in v[:-1])
a=[comb(u+v[-1]-1,v[-1]-1) for u in range(n+1)]
g=[a[-1],1]
rows=[]
for i in reversed(range(len(v)-1)):
    m=v[i]
    n-=m-1
    value=count=peak=probe=0
    for u in range(n+1):
        b=comb(u+m-2,m-2)
        x=a[u+m-1]
        if b>1 and x>1:
            work=width(b)*width(x)
            count+=work
            peak=max(peak,work)
            if i==len(v)-2 and u<512:probe+=work
        value+=b*x
        a[u]=value
    g.insert(0,value)
    rows.append(dict(i=i+1,cases=n+1,products=count,peak=peak,probe=probe))
# Lektez la antecedanta tabelo nur pos la kalkulo.
s=Path('wf/corners.json').read_bytes()
assert sha(s)=='ae89665a12055532367dd2ad758b452fde827d0bf561f42fffdd362fe0bcf716'
ref=json.loads(s)
assert v==ref['v'] and list(map(str,g))==ref['G']
result=dict(G=len(g),positions=sum(t['cases'] for t in rows),
            products=sum(t['products'] for t in rows),peak=max(rows,key=lambda r:r['products']),
            probe=rows[0]['probe'],digits=len(str(g[0])))
print(json.dumps(result))
print(json.dumps(rows))
print('DG_KOSTO_PASIS')
