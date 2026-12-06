"""QA only: factored triangular/diagonal modular transfer, exact CRT root.
No exact integer rows or expanded binomial coefficients retained. NumPy >=2.
Residue payload bound is representation-specific, not legacy raming or whole-call.
"""
import hashlib, json
from itertools import product
from math import comb, prod
import numpy as np

PROFILE=(103,119,108,107,112,95,116,113,117,70,85,120,111,122,110,75,116,107,121,122,100,93,119,106,80,114,123,117,113,114,117,102,122)
ROOT_HASH='e691b2b2e4b0d847a8cb62fb74357d6a7adf1cefeed7f3f9cb90daa637b8c336'
CAP=5_000_000

def prime(n):
    # Deterministic for n < 2**30, by trial division.
    if n<2 or n%2==0: return n==2
    d=3
    while d*d<=n:
        if n%d==0: return False
        d+=2
    return True

def factors(p):
    assert 2<=len(p)<=47 and all(type(k) is int and 2<=k<=123 for k in p)
    n=p[0]; out=[]; bound=1
    for k in p[1:]:
        out.append((n,k)); bound*=comb(n+k,k); n+=k
    return out,n,bound

def moduli(bound):
    m=1; q=(1<<30)-1; out=[]
    while m<=bound:
        if prime(q): out.append(q); m*=q
        q-=2
    return out,m

def residue(blocks,n,q):
    # T_k = prefix-sum * diagonal(binomial weights) * shift.
    # The modulus is <2**30; pair products <2**60 and prefix sums
    # <= (n+1)*(q-1) <2**43 throughout the admitted domain.
    f=np.ones(n+1,dtype=np.int64); inv=f.copy()
    for j in range(1,n+1): f[j]=int(f[j-1])*j%q
    inv[n]=pow(int(f[n]),-1,q)
    for j in range(n,0,-1): inv[j-1]=int(inv[j])*j%q
    row=None
    for width,k in reversed(blocks):
        w=(f[k-2:k-2+width]*inv[:width]%q)*int(inv[k-2])%q
        if row is not None: w=w*row[k-1:k-1+width]%q
        row=np.cumsum(w,dtype=np.int64)%q
    return int(row[-1])

def plan(p):
    blocks,n,bound=factors(p); qs,m=moduli(bound)
    cells=sum(w for w,k in blocks)
    # Two 30-bit residues per logical word is deliberately favorable.
    # This is cumulative output payload, not peak live memory or op cost.
    words=(cells*len(qs)+1)//2
    return blocks,n,bound,qs,m,cells,words

def evaluate(p,cap):
    blocks,n,bound,qs,modulus,cells,words=plan(p)
    result={'required':words,'residue_cells_per_pass':cells,'passes':len(qs),
            'bound_bits':bound.bit_length(),'modulus_bits':modulus.bit_length(),
            'max_row_width':blocks[-1][0]}
    if words>cap: return dict(result,status='REFUSED_BEFORE_RESIDUE_EVALUATION')
    x=0; m=1
    for q in qs:
        r=residue(blocks,n,q)
        x+=m*((r-x)%q*pow(m,-1,q)%q); m*=q
        assert 0<=x<m and x%q==r
    assert m==modulus and m>bound and x<=bound
    return dict(result,status='QA_ONLY',root=x)

def forward(p):
    # Independent first-gap insertion count; not part of candidate ledger.
    n=p[0]; hist=[0,1]
    for k in p[1:]:
        out=[0]*(n+k+1); running=0
        for g in range(n+1):
            if g<len(hist): running+=hist[g]
            out[g+1]=running*comb(n-g+k-2,k-2)
        n+=k; hist=out
    return sum(hist)

def main():
    tiny=0
    for m in range(2,5):
        for p in product(range(2,6),repeat=m):
            cap=plan(p)[-1]; a=evaluate(p,cap)
            assert a['root']==forward(p)
            assert evaluate(p,cap-1)['status']=='REFUSED_BEFORE_RESIDUE_EVALUATION'
            tiny+=1
    cap=plan(PROFILE)[-1]; fixed=evaluate(PROFILE,CAP); under=evaluate(PROFILE,cap-1)
    assert fixed['status']==under['status']=='REFUSED_BEFORE_RESIDUE_EVALUATION'
    a=evaluate(PROFILE,cap); root=a.pop('root'); assert root==forward(PROFILE)
    h=hashlib.sha256(format(root,'x').encode()).hexdigest(); assert h==ROOT_HASH
    print(json.dumps(dict(status='FACTORED_CRT_ROOT_QA_ONLY',tiny=tiny,canonical=a,
          root_bits=root.bit_length(),root_hex_sha256=h,fixed_cap=fixed,one_under=under,
          whole_call_metered=False,legacy_equivalence=False,prefix_differential='NOT_RUN',
          stage2_accepted=False),sort_keys=True))
if __name__=='__main__': main()
