"""QA-only positive binomial-basis block transform, not production admission.
Pinned source f7bdac4b655942e05a240c2f3277403f0862e675 / run47535165384.
"""
from math import comb
from itertools import product
import json, hashlib

PROFILE=(103,119,108,107,112,95,116,113,117,70,85,120,111,122,110,75,116,107,121,122,100,93,119,106,80,114,123,117,113,114,117,102,122)
CAP=5_000_000

def words(n): return max(1,(n.bit_length()+63)//64)

class Refusal(Exception): pass
class Ledger:
    # A conservative *arithmetic payload* ledger, not JVM heap, primitive
    # bit operations, or the legacy 5M semantic accounting. Charges operands
    # and a priori upper bound on result before bigint arithmetic.
    def __init__(self,cap=None): self.cap=cap; self.spent=0; self.ops=0
    def take(self,n,where):
        if self.cap is not None and self.spent+n>self.cap:
            raise Refusal({'spent':self.spent,'next':n,'required':self.spent+n,'where':where})
        self.spent+=n; self.ops+=1
    def add(self,a,b,where):
        self.take(words(a)+words(b)+max(words(a),words(b))+1,where)
        return a+b
    def mul(self,a,b,where):
        self.take(2*(words(a)+words(b)),where)
        return a*b
    def div(self,a,b,where):
        self.take(2*words(a)+words(b),where)
        q,r=divmod(a,b)
        assert r==0
        return q

def symbolic(p,cap=None):
    assert len(p)>=2 and all(k>=2 for k in p)
    l=Ledger(cap); coeff=[1]; degree=0; stored=1; cells=1; peak=1
    try:
        for i in range(len(p)-1,0,-1):
            k=p[i]; nxt=[0]*(degree+k); tail=0
            # weight_j = C(k-2+j,j); generate by exact ratio backwards.
            w=1
            for j in range(1,degree+1):
                w=l.div(l.mul(w,k-2+j,(i,j,'weight_mul')),j,(i,j,'weight_div'))
            for j in range(degree,-1,-1):
                tail=l.add(tail,coeff[j],(i,j,'tail'))
                v=l.mul(tail,w,(i,j,'coefficient'))
                l.take(words(v),(i,j,'retain'))
                nxt[k-1+j]=v; stored+=words(v); cells+=1
                if j: w=l.div(l.mul(w,j,(i,j,'back_mul')),k-2+j,(i,j,'back_div'))
            degree+=k-1; coeff=nxt
            peak=max(peak,sum(words(v) for v in coeff))
        t=p[0]-1; w=1; result=0
        for d,c in enumerate(coeff):
            if d: w=l.div(l.mul(w,t+d,('eval',d,'mul')),d,('eval',d,'div'))
            if c: result=l.add(result,l.mul(c,w,('eval',d,'term')),('eval',d,'sum'))
        return {'status':'QA_ONLY','root':result,'degree':degree,'cells':cells,'stored_words':stored,'peak_row_words':peak,'charged':l.spent,'ops':l.ops}
    except Refusal as e: return {'status':'REFUSED',**e.args[0]}

def forward(p):
    # Independent forward gap insertion distribution.
    n=p[0]; hist=[0,1]
    for k in p[1:]:
        nxt=[0]*(n+k+1); running=0
        for gap in range(n+1):
            if gap<len(hist): running+=hist[gap]
            nxt[gap+1]=running*comb(n-gap+k-2,k-2)
        n+=k; hist=nxt
    return sum(hist)

def main():
    count=0
    for m in range(2,5):
        for p in product(range(2,6),repeat=m):
            a=symbolic(p); assert a['root']==forward(p)
            assert symbolic(p,a['charged'])==a
            assert symbolic(p,a['charged']-1)['status']=='REFUSED'
            count+=1
    a=symbolic(PROFILE); assert a['root']==forward(PROFILE)
    assert symbolic(PROFILE,a['charged'])==a
    under=symbolic(PROFILE,a['charged']-1); assert under['status']=='REFUSED'
    fixed=symbolic(PROFILE,CAP); assert fixed['status']=='REFUSED'
    root=a.pop('root'); a['root_bits']=root.bit_length(); a['root_hex_sha256']=hashlib.sha256(format(root,'x').encode()).hexdigest()
    print(json.dumps({'status':'SYMBOLIC_BLOCK_QA_ONLY','tiny_profiles':count,'canonical':a,'fixed_cap':fixed,'one_under':under,'independent_forward_root_equal':True,'exact_cap_pass':True,'whole_call_metered':False,'legacy_equivalence':False,'prefix_differential':'NOT_RUN','stage2_accepted':False},sort_keys=True))
if __name__=='__main__': main()
