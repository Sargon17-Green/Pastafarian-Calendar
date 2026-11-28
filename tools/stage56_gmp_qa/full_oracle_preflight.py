#!/usr/bin/env python3
"""Independent exact full-word oracle preflight; no candidate or provider PASS."""
import functools, hashlib, itertools, json, math, resource, sys, time, tempfile, pickle, pathlib
from collections import Counter
if hasattr(sys, 'set_int_max_str_digits'): sys.set_int_max_str_digits(0)
VECTORS = {
4999:[123,123,122,120,123,120,120,123,121,123,123,122,122,122,123,123,123,118,120,121,122,122,123,117,121,120,123,123,118,120,119,123,119,121],
5000:[115,108,119,109,106,81,115,114,117,120,98,52,81,97,121,97,115,96,107,61,106,115,119,39,84,103,115,107,55,119,97,50,122,110,81,54,101,83,88,40,25,77,98,122,105],
5001:[123,120,121,121,119,123,123,122,118,123,120,123,123,118,120,117,123,118,120,121,121,123,123,123,123,116,122,120,120,122,122,120,123,122,123,114,123,123,122,123,122,114,118,123,123,123]}
DIGESTS={4999:'a092a613e33081084cf685467877dc49c00f6a403826e6a9fa81159e25a7a95e',5000:'6d64022344c04935e6423aa6f96b285098d35b9b5ecb4b8c57a4c7149773a134',5001:'7a6dfeded28c46b96de176bbe836802c7f80b03aaa2a614401991add6afcc7c6'}
def sha(x): return hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()
@functools.lru_cache(maxsize=16000)
def comb(n,k): return math.comb(n,k) if 0<=k<=n else 0
class Oracle:
    def __init__(self,L):
        self.L=L; self.n=len(L); self.width=list(itertools.accumulate(L)); self.width=[x-i for i,x in enumerate(self.width)]
        self.tmp=tempfile.TemporaryDirectory(prefix='stage56-oracle-')
        self.dir=pathlib.Path(self.tmp.name); self.disk_bytes=0
        following=[1]*(self.width[-1]+1); self.save(self.n-1,following)
        for i in range(self.n-2,-1,-1):
            m=L[i+1]; row=[0]
            for r in range(self.width[i]):
                w=int(r==0) if m==1 else math.comb(m+r-2,r)
                row.append(row[-1]+w*following[m+r])
            self.save(i,row); following=row
        self.total=following[L[0]]
    def save(self,i,row):
        path=self.dir/str(i)
        with path.open('wb') as f: pickle.dump(row,f,protocol=5)
        self.disk_bytes+=path.stat().st_size
        if self.disk_bytes>2*1024**3: raise RuntimeError('oracle disk budget')
    @functools.lru_cache(maxsize=2)
    def getrow(self,i):
        with (self.dir/str(i)).open('rb') as f: return pickle.load(f)
    def close(self):
        self.getrow.cache_clear(); self.tmp.cleanup()
    def blocks(self,R,h):
        # Compute each child count directly from products, without incremental
        # quotient/ratio arithmetic or candidate implementation.
        active=[i for i in range(h+1) if R[i]]; A=sum(R[i] for i in active)
        if h==-1: return [(0,self.total)]
        S=0; p=[1]; factors=[]
        for i in active:
            S+=R[i]; p.append(p[-1]*comb(S-1,R[i]-1)); factors.append((S,R[i]))
        suffix=[1]*(len(active)+1)
        for j in range(len(active)-1,-1,-1):
            s,m=factors[j]; suffix[j]=suffix[j+1]*comb(s-2,m-1)
        future=self.getrow(h)[A] if h<self.n-1 and A else 1
        out=[]
        for j,i in enumerate(active):
            s,m=factors[j]
            if m==1 and j!=0: continue
            b=p[j]*(1 if m==1 else comb(s-2,m-2))*suffix[j+1]*future
            if b: out.append((i,b))
        if h+1<self.n:
            m=R[h+1]
            b=(p[-1]*comb(A+m-2,m-2) if m>1 else int(A==0))
            b*=self.getrow(h+1)[A+m] if h+1<self.n-1 else 1
            if b: out.append((h+1,b))
        return out
    def traverse(self, rank=None, word=None):
        if rank is not None and not 1<=rank<=self.total: raise ValueError('rank')
        R=self.L.copy(); h=-1; result=[]; ordinal=1; residual=self.total
        for j in range(sum(R)):
            blocks=self.blocks(R,h)
            if sum(b for _,b in blocks)!=residual: raise AssertionError(('partition',j,h))
            for i,b in blocks:
                if (rank is not None and rank>b) or (word is not None and i<word[j]):
                    if rank is not None: rank-=b
                    ordinal+=b; continue
                if word is not None and i!=word[j]: raise ValueError('invalid word')
                result.append(i); R[i]-=1; h=max(h,i); residual=b; break
            else: raise ValueError('no child')
        assert residual==1 and (rank is None or rank==1)
        return result,ordinal

def legal(L,w):
    return len(w)==sum(L) and Counter(w)==dict(enumerate(L)) and [w.index(i) for i in range(len(L))]==sorted(w.index(i) for i in range(len(L))) and [len(w)-1-w[::-1].index(i) for i in range(len(L))]==sorted(len(w)-1-w[::-1].index(i) for i in range(len(L)))
def small():
    checks=0
    for L in ([2,2],[3,2,3],[1,2,1],[2,1,2],[3,2,1,2]):
        o=Oracle(L); words=[w for w in itertools.product(range(len(L)),repeat=sum(L)) if legal(L,list(w))]
        assert o.total==len(words)
        for r,w in enumerate(words,1):
            assert o.traverse(rank=r)==(list(w),r) and o.traverse(word=w)==(list(w),r); checks+=1
        o.close()
    return checks
if __name__=='__main__':
    year=int(sys.argv[1]); L=VECTORS[year]; assert hashlib.sha256(",".join(map(str,L)).encode("ascii")).hexdigest()==DIGESTS[year]
    t=time.monotonic(); checks=small(); o=Oracle(L); records=[]
    for r in sorted({1,2,(o.total+1)//2,o.total-1,o.total}):
        w,r1=o.traverse(rank=r); assert r1==r and legal(L,w); assert o.traverse(word=w)==(w,r)
        records.append({'rank_sha256':sha(str(r)),'word_sha256':sha(w),'word_length':len(w)})
    print(json.dumps({'year':year,'status':'ORACLE_ONLY_PASS','small_words':checks,'vector_sha256':DIGESTS[year],'total_digits':len(str(o.total)),'total_sha256':sha(str(o.total)),'ranks':records,'disk_bytes':o.disk_bytes,'wall_seconds':time.monotonic()-t,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}),flush=True)
    o.close()
