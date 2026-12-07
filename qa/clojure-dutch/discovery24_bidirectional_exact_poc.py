#!/usr/bin/env python3
"""QA-only exact adjoint contraction of compact-certified prefix queries.
No production admission or accounting equivalence. Run with archived input/result.
"""
import argparse
import hashlib
import itertools
import json
import math
import sys
from collections import defaultdict

PROJECT = 'PC-BRANCH-CLOJURE-DUTCH'
SOURCE = 'f7bdac4b655942e05a240c2f3277403f0862e675'
LEGACY = 5_000_000
EXPECTED = {81: ('2d44e8c3ba6770c498098be3a463df3941d1079ee8c0bfbdd9c2010b87be8e1a',20,4,4995675),
            82: ('3408b680fac534e4c34ef0d123b6f09e05314be31210d82f14d2a61e84d8c219',20,5,5002652),
            520: ('65c683810ee69f740e38334bbc67969d4ac429bc7d7943646a2a02aa14d8ae0b',10,18,5218257)}

def require(ok, why):
    if not ok: raise AssertionError(why)

def sums(p):
    return list(itertools.accumulate(p, initial=0))

def words(bits): return (bits+63)//64

class Refusal(Exception): pass

class Ledger:
    # Proposed payload metric, not a CPU-time, RSS or legacy raming metric.
    # Charge before each represented operation; Python VM overhead is excluded.
    def __init__(self, cap):
        self.cap=cap; self.spent=0; self.by=defaultdict(int)
        self.max_bits=0; self.max_slots=0; self.row_words=0
    def charge(self, kind, units):
        require(units>=0,'negative charge')
        if self.spent+units>self.cap:
            raise Refusal((kind,self.spent,units,self.spent+units))
        self.spent+=units; self.by[kind]+=units
    def allocate(self,n):
        self.charge('state_slots',n); self.max_slots=max(self.max_slots,n)
        return [0]*n
    def store(self,x):
        self.charge('retained_payload',max(1,words(x.bit_length())))
        return x
    def row_store(self,x):
        self.store(x); self.row_words+=words(x.bit_length()); return x
    def binary(self,kind,a,b):
        wa=max(1,words(a.bit_length())); wb=max(1,words(b.bit_length()))
        bound=(a.bit_length()+b.bit_length() if kind=='mul' else
               max(a.bit_length(),b.bit_length())+1 if kind in ('add','sub') else a.bit_length())
        self.charge('arithmetic_payload',wa+wb+max(1,words(bound)))
        self.max_bits=max(self.max_bits,bound)
        if kind=='mul': return a*b
        if kind=='add': return a+b
        if kind=='sub': return a-b
        if kind in ('div','mod'):
            self.charge('comparison',wb)
            require(b>0,'division by zero'); return a//b if kind=='div' else a%b
        raise AssertionError(kind)
    def digest(self,x):
        n=max(1,(x.bit_length()+7)//8)
        self.charge('output_conversion',2*n+64)
        return hashlib.sha256(format(x,'x').encode()).hexdigest()
    def info(self): return {'spent':self.spent,'categories':dict(self.by),'row_words':self.row_words,
                            'max_arithmetic_bound_bits':self.max_bits,'max_single_allocation_slots':self.max_slots}

class Dyadic:
    # Positive intervals with shared exponent; shifts never expand a mantissa.
    # bit_count equality supplies the sticky bit without reconstructing x.
    def __init__(self,bits): self.bits=bits; self.peak=0; self.ops=0
    @staticmethod
    def up(x,s):
        if not x or not s:return x
        if s>=x.bit_length():return 1
        q=x>>s
        return q+int(q.bit_count()!=x.bit_count())
    def norm(self,l,h,e):
        require(0<=l<=h and e>=0,'interval')
        while h.bit_length()>self.bits:
            s=h.bit_length()-self.bits;l>>=s;h=self.up(h,s);e+=s
        self.peak=max(self.peak,h.bit_length());return l,h,e if h else 0
    def from_int(self,x):return self.norm(x,x,0)
    def from_decimal(self,text):
        require(0<len(text)<=6000 and text.isascii() and text.isdecimal() and text[0]!='0','decimal rank')
        a=self.from_int(0)
        for i in range(0,len(text),9):
            chunk=text[i:i+9];a=self.add(self.mul(a,self.from_int(10**len(chunk))),self.from_int(int(chunk)))
        return a
    def align(self,a,e):
        s=e-a[2];return a[0]>>s,self.up(a[1],s)
    def add(self,a,b):
        self.ops+=1;e=max(a[2],b[2]);l,h=self.align(a,e);x,y=self.align(b,e)
        return self.norm(l+x,h+y,e)
    def mul(self,a,b):
        self.ops+=1;return self.norm(a[0]*b[0],a[1]*b[1],a[2]+b[2])
    def sub(self,a,b):
        self.ops+=1;e=max(a[2],b[2]);l,h=self.align(a,e);x,y=self.align(b,e)
        return self.norm(max(0,l-y),max(0,h-x),e)
    @staticmethod
    def cmp(x,e,y,f):
        if not x or not y:return (x>y)-(x<y)
        a=x.bit_length()+e;b=y.bit_length()+f
        if a!=b:return (a>b)-(a<b)
        if e<f:return -Dyadic.cmp(y,f,x,e)
        q=y>>(e-f)
        if x!=q:return (x>q)-(x<q)
        return -int(y.bit_count()!=q.bit_count())
    def greater(self,a,b):return self.cmp(a[0],a[2],b[1],b[2])>0
    def le(self,a,b):return self.cmp(a[1],a[2],b[0],b[2])<=0
    def contains(self,a,x):return self.cmp(a[0],a[2],x,0)<=0 and self.cmp(a[1],a[2],x,0)>=0

# Each count = product of active-group binomials * R_i(t).
# i==m represents the constant terminal R_m=1; t is then immaterial.
def query(rest,o,c):
    m=len(rest)
    if c==m:return (m,0,())
    n=rest[c]; factors=[]
    if o==c:return (c+1,n-1,())
    for i in range(c+1,o):
        n+=rest[i]; factors.append((n-1,rest[i]-1))
    return (o,n,tuple(factors))

def compact_trace(p,rank,target,bits):
    m=len(p);s=sums(p);A=Dyadic(bits);one=A.from_int(1);zero=A.from_int(0)
    rows={};child=None
    for i in range(m-1,0,-1):
        k=p[i];w=1;acc=zero;row=[]
        for t in range(s[i]+1):
            if t:w=w*(t+k-2)//t
            acc=A.add(acc,A.mul(A.from_int(w),one if child is None else child[t+k-1]));row.append(acc)
        rows[i]=row;child=row
    cache={}
    def get(q):
        i,t,f=q;v=one if i==m else rows[i][t]
        for n,k in f:
            key=(n,min(k,n-k))
            if key not in cache:cache[key]=A.from_int(math.comb(*key))
            v=A.mul(v,cache[key])
        return v
    root=query(p,0,0);root_i=get(root);r=A.from_decimal(rank) if isinstance(rank,str) else A.from_int(rank)
    require((isinstance(rank,str) or rank>=1) and not A.greater(r,root_i),'rank range')
    if not A.le(r,root_i):return {'ambiguous':1,'prefix':[],'numeric_witness':None}
    rest=list(p);rest[0]-=1;o=1;c=0;prefix=[1];legacy=0;first=None
    skipped=[];checks={}
    def snap():
        checks[len(prefix)]={'skip_count':len(skipped),'q':query(rest,o,c),
            'rank_i':r,'suffix_i':get(query(rest,o,c)),'rest':tuple(rest),'o':o,'c':c,'legacy':legacy}
    if target==1:snap()
    while len(prefix)<target:
        n=sum(rest);active=False;found=False
        for i in range(min(m,o+1)):
            if not rest[i] or (rest[i]==1 and i!=c):continue
            cost=0
            if i<o and not active:cost=1+(m-o)*n;active=True
            if i==o:cost=1+(m-o-1)*n
            if cost:
                if first is None and legacy+cost>LEGACY:first=(len(prefix)+1,legacy,legacy+cost)
                legacy+=cost
            nxt=rest.copy();nxt[i]-=1;no=max(o,i+1);nc=c+int(rest[i]==1)
            q=query(nxt,no,nc);b=get(q)
            if A.greater(r,b):r=A.sub(r,b);skipped.append(q);continue
            if A.le(r,b):rest=nxt;o=no;c=nc;prefix.append(i+1);found=True;break
            return {'ambiguous':len(prefix)+1,'prefix':prefix,'numeric_witness':None}
        require(found,'no legal block')
        if len(prefix) in (81,82,520,target):snap()
    return {'ambiguous':None,'root':root,'root_i':root_i,'prefix':prefix,'skipped':skipped,'checks':checks,
            'legacy_refusal':first,'max_mantissa_bits':A.peak,'interval_ops':A.ops,'numeric_witness':None}

# Exact fallback: adjoint contraction for a SUM of queries, not a dense exact table.
# For weights V_i(t), sum_t V_i(t)R_i(t) =
# sum_u [w_i(u) sum_{t>=u}V_i(t)] R_{i+1}(u+k_i-1).
# Insert all skipped-block queries at their own row, then evaluate the sum in one sweep.
class Contraction:
    def __init__(self,p,cut,ledger):
        self.p=p;self.s=sums(p);self.m=len(p);self.cut=cut;self.L=ledger
        self.reverse={};self.choose_cache={};r=None
        self.L.charge('planning',len(p)+len(self.s))
        for i in range(self.m-1,cut-1,-1):
            n=self.s[i];k=p[i];row=self.L.allocate(n+1);acc=0;w=1
            for t in range(n+1):
                self.L.charge('planning',1)
                if t:w=self.div(self.mul(w,t+k-2),t)
                acc=self.add(acc,self.mul(w,1 if r is None else r[t+k-1]));row[t]=self.L.row_store(acc)
            self.reverse[i]=row;r=row
    def add(self,a,b):return self.L.binary('add',a,b)
    def mul(self,a,b):return self.L.binary('mul',a,b)
    def div(self,a,b):return self.L.binary('div',a,b)
    def choose(self,n,k):
        k=min(k,n-k);key=(n,k);self.L.charge('planning',1)
        if key not in self.choose_cache:
            v=1
            for j in range(1,k+1):v=self.div(self.mul(v,n-j+1),j)
            self.L.charge('state_slots',1);self.choose_cache[key]=self.L.store(v)
        return self.choose_cache[key]
    def evaluate(self,queries):
        injections={};total=0
        self.L.charge('planning',len(queries))
        for i,t,coeff in queries:
            if not coeff:continue
            if i==self.m:total=self.add(total,coeff);continue
            if i>=self.cut:
                total=self.add(total,self.mul(coeff,self.reverse[i][t]));continue
            require(0<=t<=self.s[i],'query bounds')
            if i not in injections:injections[i]=self.L.allocate(self.s[i]+1)
            v=injections[i];v[t]=self.L.store(self.add(v[t],coeff))
        if not injections:return total
        start=min(injections);v=injections.pop(start)
        for i in range(start,self.cut):
            k=self.p[i];n=self.s[i];j=i+1
            nxt=injections.pop(j,None)
            if nxt is None:nxt=self.L.allocate(self.s[j]+1)
            # Accumulated outgoing weights scanned from highest query t to zero.
            running=0;w=self.choose(n+k-2,k-2)
            for u in range(n,-1,-1):
                self.L.charge('planning',1);running=self.add(running,v[u])
                if running:
                    idx=u+k-1;nxt[idx]=self.L.row_store(self.add(nxt[idx],self.mul(running,w)))
                if u:w=self.div(self.mul(w,u),u+k-2)
            v=nxt
        if self.cut==self.m:
            for x in v:
                if x:total=self.add(total,x)
        else:
            r=self.reverse[self.cut]
            for t,x in enumerate(v):
                self.L.charge('planning',1)
                if x:total=self.add(total,self.mul(x,r[t]))
        return total

# The active-group coefficient B counts words with ordered last occurrences.
# For prefix sums S_i, n=S_(o-1), the cumulative block coefficient through j
# is B*S_j/(n-1)*product_(i=j+1..o-2) S_i/(S_i-1), for j<o-1.
# Telescoping gives B for j=o-1; j<c gives 0. This collapses all skipped
# legal active labels at a position into one weighted suffix query.
def weighted_prefix(p,trace,C):
    L=C.L;m=len(p);L.charge('state_slots',m);rest=list(p);o=c=0;B=1;skips=[];checks={}
    for pos,label in enumerate(trace['prefix'],1):
        j=label-1;L.charge('planning',o-c+1);require(c<=j<=o and j<m and rest[j]>0,'prefix domain')
        if c==o:
            require(j==o,'first of unopened');B=1;o+=1
        else:
            S=sums(rest[c:o])[1:];n=S[-1]
            def cumulative(k):
                if k<c:return 0
                if k>=o-1:return B
                num=S[k-c];den=n-1
                for x in S[k-c+1:-1]:num=C.mul(num,x);den=C.mul(den,x-1)
                v=C.mul(B,num);require(L.binary('mod',v,den)==0,'nonintegral cumulative');return C.div(v,den)
            before=cumulative(j-1)
            if before:
                L.charge('state_slots',1);skips.append((o,n-1,L.store(before)))
            if j==o:
                B=C.mul(B,C.choose(n+p[j]-2,p[j]-2));o+=1
            else:
                B=C.L.binary('sub',cumulative(j),before);require(B>0,'empty chosen active block')
                if rest[j]==1:require(j==c,'last order');c+=1
        rest[j]-=1
        if pos in trace['checks']:
            s=trace['checks'][pos];require(tuple(rest)==s['rest'] and o==s['o'] and c==s['c'],'state differential')
            if c==m:q=(m,0,1)
            elif c==o:q=(c+1,rest[c]-1,1)
            else:q=(o,sum(rest[c:o]),B)
            L.charge('state_slots',1);checks[pos]=(len(skips),q)
    return skips,checks

def exact_fallback(p,rank,trace,cut,cap):
    if trace['ambiguous'] is not None:return {'status':'AMBIGUOUS_REFUSAL','numeric_witness':None}
    L=Ledger(cap);C=Contraction(p,cut,L);root=C.evaluate([(1,p[0]-1,1)]);prev=0;skipped=0;out={}
    require(1<=rank<=root,'exact rank')
    weighted,checkpoints=weighted_prefix(p,trace,C)
    for pos,s in sorted(trace['checks'].items()):
        stop,q=checkpoints[pos];L.charge('state_slots',stop-prev)
        skipped=C.add(skipped,C.evaluate(weighted[prev:stop]));prev=stop
        residual=L.binary('sub',rank,skipped);suffix=C.evaluate([q])
        require(1<=residual<=suffix,'residual range')
        A=Dyadic(1);require(A.contains(s['rank_i'],residual) and A.contains(s['suffix_i'],suffix),'interval/exact')
        out[pos]={'rank':residual,'suffix':suffix,'rank_sha256_hex':L.digest(residual),'suffix_sha256_hex':L.digest(suffix)}
    return {'status':'EXACT_QA_ONLY','root':root,'root_sha256_hex':L.digest(root),'checkpoints':out,'ledger':L.info(),'weighted_skip_queries':len(weighted),'numeric_witness':None}

# Independent insertion oracle: hist[h] counts words whose last-added label first occurs at h.
# Used on distinct scalar queries; no reverse table and no adjoint aggregation.
def forward_scalar(p,i,t):
    if i==len(p):return 1
    hist=[1];n=t
    for k in p[i:]:
        nxt=[0]*(n+1);running=0;w=math.comb(n+k-2,k-2)
        for gap in range(n+1):
            if gap<len(hist):running+=hist[gap]
            nxt[gap]=running*w
            if gap<n:w=w*(n-gap)//(n-gap+k-2)
        hist=[0]+nxt;n+=k
    return sum(hist)

def independent_count(p,q,cache):
    i,t,fs=q;key=(i,t)
    if key not in cache:cache[key]=forward_scalar(p,i,t)
    return cache[key]*math.prod(math.comb(n,k) for n,k in fs)

def brute(p):
    out=[];r=list(p);w=[];n=sum(p)
    def visit():
        if len(w)==n:
            if all(w.index(i)<w.index(i+1) and len(w)-1-w[::-1].index(i)<len(w)-1-w[::-1].index(i+1) for i in range(1,len(p))):out.append(tuple(w))
            return
        for i in range(len(p)):
            if r[i]:r[i]-=1;w.append(i+1);visit();w.pop();r[i]+=1
    visit();return out

def selftest():
    checks=0;refusals=0;ambiguous=0
    for p in ((2,2),(2,3),(3,2),(3,3),(4,4),(2,2,2),(3,3,2),(2,2,2,2)):
        b=brute(p)
        for j,w in enumerate(b,1):
            for pos in range(1,len(w)+1):
                tr=compact_trace(p,j,pos,64);require(tuple(tr['prefix'])==w[:pos],'tiny prefix')
                a=exact_fallback(p,j,tr,max(1,len(p)//2),10**9);r=a['checkpoints'][pos]
                matches=[k for k,v in enumerate(b,1) if v[:pos]==w[:pos]]
                require(a['root']==len(b) and r['rank']==j-matches[0]+1 and r['suffix']==len(matches),'tiny exact')
                cache={};require(independent_count(p,tr['root'],cache)==len(b),'tiny forward root')
                require(independent_count(p,tr['checks'][pos]['q'],cache)==len(matches),'tiny forward suffix')
                cap=a['ledger']['spent'];require(exact_fallback(p,j,tr,max(1,len(p)//2),cap)==a,'tiny exact cap')
                try:exact_fallback(p,j,tr,max(1,len(p)//2),cap-1)
                except Refusal:refusals+=1
                else:raise AssertionError('tiny one under')
                low=compact_trace(p,str(j),pos,2)
                require(tuple(low['prefix'])==w[:len(low['prefix'])] and low['numeric_witness'] is None,'low precision certificate')
                if low['ambiguous'] is not None:
                    require(exact_fallback(p,j,low,max(1,len(p)//2),10**9)=={'status':'AMBIGUOUS_REFUSAL','numeric_witness':None},'ambiguous fallback leak');ambiguous+=1
                checks+=1
    # Exhaustive sticky-bit/compare checks over a small integer domain.
    for x in range(64):
        for s in range(8):require(Dyadic.up(x,s)==(x+(1<<s)-1)//(1<<s),'sticky')
    for x,y,e,f in itertools.product(range(16),range(16),range(5),range(5)):
        a=x<<e;b=y<<f;require(Dyadic.cmp(x,e,y,f)==(a>b)-(a<b),'compare')
    return {'tiny_exact':checks,'tiny_one_under':refusals,'sticky':512,'compare':6400,'ambiguous_refusals':ambiguous}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('result');ap.add_argument('--cut',type=int,default=20);ap.add_argument('--scalar-oracle',action='store_true');args=ap.parse_args()
    print(json.dumps(selftest()),flush=True)
    def load_bounded(path):
        with open(path,'rb') as f:data=f.read(65537)
        require(len(data)<=65536,'archive input bound');return json.loads(data)
    d=load_bounded(args.input);a=load_bounded(args.result)
    require(d['project_id']==a['project_id']==PROJECT and d['source_sha']==a['source_sha']==SOURCE and d['profile']==a['profile'] and d['weaving_rank']==a['weaving_rank'] and d['weaving_total']==a['production_weaving_total'],'archive identity')
    p=d['profile'];require(len(p)==33 and sum(p)==3569 and all(type(k)==int and 2<=k<=123 for k in p),'canonical profile')
    sys.set_int_max_str_digits(6000);require(all(isinstance(d[k],str) and 0<len(d[k])<=6000 and d[k].isascii() and d[k].isdecimal() for k in ('weaving_rank','weaving_total')),'decimal envelope')
    tr=compact_trace(p,d['weaving_rank'],520,4096);rank=int(d['weaving_rank']);root=int(d['weaving_total']);require(tr['ambiguous'] is None and Dyadic(1).contains(tr['root_i'],root),'canonical certification')
    require(tr['legacy_refusal']==(82,4995675,5002652),'legacy refusal')
    for pos,(h,label,day,bill) in EXPECTED.items():
        pre=tr['prefix'][:pos];require(hashlib.sha256(','.join(map(str,pre)).encode()).hexdigest()==h and pre[-1]==label and pre.count(label)==day and tr['checks'][pos]['legacy']==bill,'archived prefix')
    print(json.dumps({'trace':{'skipped_blocks':len(tr['skipped']),'distinct_scalar_queries':len(set((i,t) for i,t,_ in tr['skipped'])),'max_mantissa_bits':tr['max_mantissa_bits'],'interval_ops':tr['interval_ops'],'checkpoints':{pos:{'opened':s['o'],'closed':s['c'],'skip_count':s['skip_count'],'legacy':s['legacy']} for pos,s in tr['checks'].items()}}}),flush=True)
    result=exact_fallback(p,rank,tr,args.cut,10**9);require(result['root']==root,'canonical exact root')
    cap=result['ledger']['spent'];require(exact_fallback(p,rank,tr,args.cut,cap)==result,'canonical exact cap')
    try:exact_fallback(p,rank,tr,args.cut,cap-1)
    except Refusal as e:one_under=e.args[0]
    else:raise AssertionError('canonical one under')
    try:exact_fallback(p,rank,tr,args.cut,LEGACY)
    except Refusal as e:fixed=e.args[0]
    else:fixed=None
    # Independent scalar root and suffix, and optional all skipped-block residuals.
    cache={};require(independent_count(p,tr['root'],cache)==root,'independent root')
    for pos,s in tr['checks'].items():require(independent_count(p,s['q'],cache)==result['checkpoints'][pos]['suffix'],'independent suffix')
    if args.scalar_oracle:
        prev=0;spent=0
        for pos,s in sorted(tr['checks'].items()):
            for q in tr['skipped'][prev:s['skip_count']]:spent+=independent_count(p,q,cache)
            prev=s['skip_count'];require(rank-spent==result['checkpoints'][pos]['rank'],'independent residual')
    for s in result['checkpoints'].values():del s['rank'];del s['suffix']
    del result['root']
    print(json.dumps({'cut':args.cut,**result,'legacy_refusal':tr['legacy_refusal'],'exact_cap':cap,'one_under_refusal':one_under,'fixed_5m_refusal':fixed,'independent_scalar_root_suffix':True,'independent_scalar_residual':args.scalar_oracle,'prefix_hashes':True,'stage2_accepted':False,'production_admission':False,'whole_call_metered':False}),flush=True)

if __name__=='__main__':main()
