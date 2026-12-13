# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ፍትነተ Zech በክፍል ወምምላሰ CRT፤ አኮ ግብረ SM83።"""
from array import array
from collections import Counter
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import sys
import sm83_v32_tx_zech as old
from sm83_v32_crt_sweep import cases, powers
from sm83_v32_join_plan import selection
from sm83_v32_hierarchy_tiny import event_count
from sm83_v32_tx_tiny import samples
ROOT=Path(sys.argv[1]); TOP=5778; CAP=98134; CRT=7974
raw=(ROOT/'ZECH.json').read_bytes(); known={p:g for p,g,h in json.loads(raw)['tables']}
stats={}; peak=0
class Seq:
    def __init__(self,p,g): self.p=p; self.g=g
    def __getitem__(self,e): return 0 if e==self.p-1 else pow(self.g,e,self.p)
@lru_cache(None)
def tables(p):
    global peak
    n=p-1; h=n//2; g=known[p]; width=min(n,(CAP-CRT-n-4096)//2)
    z=array('H',[n])*h; assert z.itemsize==2
    c=Counter()
    for lo in range(1,p,width):
        hi=min(p,lo+width); D=array('H',[n])*(hi-lo); x=1
        peak=max(peak,2*(len(z)+len(D))+CRT)
        for d in range(h):
            a=x+1
            assert a<p
            if lo<=a<hi:
                assert D[a-lo]==n; D[a-lo]=d
            x=x*g%p
        assert x==n
        x=1
        for e in range(h):
            for a,j in ((x,e),(p-x,e+h)):
                if lo<=a<hi and D[a-lo]!=n:
                    d=D[a-lo]; assert z[d]==n; z[d]=j
            x=x*g%p
        assert x==n; del D
    log=array('H',[n])*(TOP+1); x=1
    for e in range(h):
        for a,j in ((x,e),(p-x,e+h)):
            if a<=TOP:
                assert log[a]==n; log[a]=j
        x=x*g%p
    assert x==n and all(v<n for v in log[1:]); log[0]=0
    peak=max(peak,2*(len(z)+len(log))+CRT)
    for d,e in enumerate(z): assert e<n and pow(g,e,p)==(1+pow(g,d,p))%p
    for a in range(1,TOP+1): assert pow(g,log[a],p)==a
    def add(a,b):
        c['add']+=1
        if a==n or b==n:
            c['zeroInput']+=1; return b if a==n else a
        d=(b-a)%n
        if d==h:
            c['cancel']+=1; return n
        if d>h: a,d=b,n-d
        c['zRead']+=1
        return (a+z[d])%n
    stats[p]=c
    return g,Seq(p,g),log,add
old.tables=tables
stamp=sha256(); tiny=large=0
for s,L,ps in samples():
    ref=event_count(s,L,s+sum(L))
    for p in ps:
        for u,r in old.oracle(s,L,p):
            assert r==ref%p; stamp.update(f'{s} {L} {p} {u} {r}\n'.encode('ascii')); tiny+=1
rows=(ROOT/'DOT.txt').read_bytes().splitlines(); inv=(ROOT/'INVERSE.txt').read_bytes().splitlines(); pp=powers(); reports=[]
for i,((tag,c),block) in enumerate(zip(cases(ROOT/'sm83_v32_event_poset_20261211.json',ROOT/'sm83_v32_boundary_skew_20261211.json'),(rows[:1737],rows[1737:]),strict=True)):
    targets={(int(f[0]),int(f[1])):int(f[5]) for f in (l.split() for l in block)}; common=sorted(p for p,u in targets if u==1); seen={}
    for p in common:
        for u,r in old.oracle(c['S'],c['L'],p):
            assert targets[p,u]==r; stamp.update(f'{tag} {p} {u} {r}\n'.encode('ascii')); large+=1
            assert p not in seen or seen[p]==r; seen[p]=r
    B,M,small,chosen=selection(c,pp); ref={q:int(l.split()[0]) for (_,_,q),l in zip(pp,inv[i*4*len(pp):i*4*len(pp)+len(pp)],strict=True)}
    assert all(ref[p]==r for p,r in seen.items()); ref.update(seen)
    N,m=0,1
    for q in chosen+[q for _,_,q in reversed(small)]: N+=((ref[q]-N)*pow(m,-1,q)%q)*m; m*=q
    assert m==M and 0<N<=B<M and all(N%q==r for q,r in ref.items()); h=sha256(format(N,'x').encode('ascii')).hexdigest(); assert h==c['countSHA256']; reports.append({'tag':tag,'samplePrimes':len(seen),'crtModuli':len(chosen)+len(small),'checkedResidues':len(ref),'countSHA256':h})
assert tiny==2656 and large==1012 and stamp.hexdigest()==json.loads(raw)['residuesSHA256']
assert all(c['add']==c['zeroInput']+c['cancel']+c['zRead'] for c in stats.values())
print(json.dumps({'projectID':old.PROJECT,'sourceSHA':(ROOT/'SOURCE_SHA').read_text().strip(),'tiny':tiny,'large':large,'residuesSHA256':stamp.hexdigest(),'tables':len(stats),'constructionPayloadWithCRT':peak,'hostFrontAdds':dict(sum(stats.values(),Counter())),'inputs':reports,'targetNativeExecuted':False,'fullStageAccepted':False},indent=2))
