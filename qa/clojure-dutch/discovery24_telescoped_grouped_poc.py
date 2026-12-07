#!/usr/bin/env python3
"""QA only: telescope cumulative coefficients and group checkpoint queries.
Dense exact trace is a QA reference, not an admitted fallback or whole-call meter.
"""
import argparse, hashlib, itertools, json, math, sys
from collections import defaultdict
from functools import lru_cache
PROJECT='PC-BRANCH-CLOJURE-DUTCH'
SOURCE='f7bdac4b655942e05a240c2f3277403f0862e675'
EXPECTED={81:('2d44e8c3ba6770c498098be3a463df3941d1079ee8c0bfbdd9c2010b87be8e1a',20,4,4995675),82:('3408b680fac534e4c34ef0d123b6f09e05314be31210d82f14d2a61e84d8c219',20,5,5002652),520:('65c683810ee69f740e38334bbc67969d4ac429bc7d7943646a2a02aa14d8ae0b',10,18,5218257)}
def check(b,msg):
    if not b: raise AssertionError(msg)
def sums(p):return list(itertools.accumulate(p,initial=0))
def digest(x):return hashlib.sha256(format(x,'x').encode()).hexdigest()
class Refusal(Exception):pass
class Meter:
    # Same logical arithmetic payload formula for both coefficient methods.
    # Not wall time, whole-call, or legacy raming. No numeric witness is emitted.
    def __init__(self,cap):
        if cap<0:raise Refusal(('negative_cap',0,0,0))
        self.cap=cap;self.spent=0;self.ops=0
    def op(self,k,a,b):
        wa=max(1,(a.bit_length()+63)//64);wb=max(1,(b.bit_length()+63)//64)
        bound=a.bit_length()+b.bit_length() if k=='mul' else max(a.bit_length(),b.bit_length())+1 if k in ('add','sub') else a.bit_length()
        cost=wa+wb+max(1,(bound+63)//64)+(wb if k in ('div','mod') else 0)
        if self.spent+cost>self.cap:raise Refusal((k,self.spent,cost,self.spent+cost))
        self.spent+=cost;self.ops+=1
        if k=='mul':return a*b
        if k=='add':return a+b
        if k=='sub':return a-b
        if k=='div':return a//b
        if k=='mod':return a%b
        raise AssertionError(k)
    def exact(self,a,b):
        check(b>0 and self.op('mod',a,b)==0,'nonintegral coefficient')
        return self.op('div',a,b)

def dense_trace(p,rank,target):
    m=len(p);s=sums(p);rows={};child=None
    for i in range(m-1,0,-1):
        k=p[i];w=1;acc=0;row=[]
        for t in range(s[i]+1):
            if t:w=w*(t+k-2)//t
            acc+=w*(1 if child is None else child[t+k-1]);row.append(acc)
        rows[i]=row;child=row
    @lru_cache(maxsize=100000)
    def choose(n,k):return math.comb(n,k)
    def q(rest,o,c):
        if c==m:return (m,0,1)
        n=rest[c];b=1
        if o==c:return (c+1,n-1,1)
        for i in range(c+1,o):n+=rest[i];b*=choose(n-1,rest[i]-1)
        return o,n,b
    def value(query):
        i,t,b=query;return b*(1 if i==m else rows[i][t])
    root=value(q(p,0,0));check(1<=rank<=root,'rank')
    r=rank;rest=list(p);rest[0]-=1;o=1;c=0;prefix=[1];skipped=[];snaps={};legacy=0;first=None
    def snap():snaps[len(prefix)]=(r,q(rest,o,c),len(skipped),legacy)
    if target==1:snap()
    while len(prefix)<target:
        n=sum(rest);active=False
        for j in range(min(m,o+1)):
            if not rest[j] or (rest[j]==1 and j!=c):continue
            cost=0
            if j<o and not active:cost=1+(m-o)*n;active=True
            if j==o:cost=1+(m-o-1)*n
            if cost:
                if first is None and legacy+cost>5000000:first=(len(prefix)+1,legacy,legacy+cost)
                legacy+=cost
            nxt=rest.copy();nxt[j]-=1;no=max(o,j+1);nc=c+int(rest[j]==1);query=q(nxt,no,nc);b=value(query)
            if r>b:r-=b;skipped.append(query);continue
            rest=nxt;o=no;c=nc;prefix.append(j+1);break
        else:raise AssertionError('no block')
        if len(prefix) in (81,82,520,target):snap()
    choose.cache_clear()
    return root,prefix,skipped,snaps,first,rows

def coefficients(p,prefix,positions,cap,telescope):
    M=Meter(cap);op=M.op;m=len(p);rest=list(p);o=c=0;B=1;skips=[];snaps={}
    for pos,label in enumerate(prefix,1):
        j=label-1;check(c<=j<=o and j<m and rest[j]>0,'prefix domain')
        if c==o:check(j==o,'unopened');B=1;o+=1
        else:
            S=sums(rest[c:o])[1:];n=S[-1]
            def direct(k):
                if k<c:return 0
                if k>=o-1:return B
                num=S[k-c];den=n-1
                for x in S[k-c+1:-1]:num=op('mul',num,x);den=op('mul',den,x-1)
                return M.exact(op('mul',B,num),den)
            if telescope=='ratio':
                # Telescope the small rational, not the large active coefficient B.
                if j==o:before=high=B
                else:
                    num=den=1
                    for k in range(o-2,max(c,j)-1,-1):num=op('mul',num,S[k-c]);den=op('mul',den,S[k-c+1]-1)
                    high=B if j==o-1 else M.exact(op('mul',B,num),den)
                    before=0 if j==c else M.exact(op('mul',B,op('mul',num,S[j-c-1])),op('mul',den,S[j-c]-1))
            elif telescope:
                # C(k)=C(k+1)*S_k/(S_(k+1)-1), C(o-1)=B.
                high=B;before=B if j==o else 0
                if j<o:
                    for k in range(o-2,max(c,j)-1,-1):high=M.exact(op('mul',high,S[k-c]),S[k-c+1]-1)
                    if j>c:before=M.exact(op('mul',high,S[j-c-1]),S[j-c]-1)
            else:before=direct(j-1);high=direct(j)
            if before:skips.append((o,n-1,before))
            if j==o:B=op('mul',B,math.comb(n+p[j]-2,p[j]-2));o+=1
            else:
                B=op('sub',high,before);check(B>0,'chosen coefficient')
                if rest[j]==1:check(j==c,'last order');c+=1
        rest[j]-=1
        if pos in positions:
            q=(m,0,1) if c==m else (c+1,rest[c]-1,1) if c==o else (o,sum(rest[c:o]),B)
            snaps[pos]=(len(skips),q)
    return skips,snaps,M.spent,M.ops

def grouped(skips,snaps,rows,m,rank,cap):
    M=Meter(cap);op=M.op;groups={};prev=0;positions=sorted(snaps)
    # Distinct (i,t) keys shared across all disjoint checkpoint segments.
    for col,pos in enumerate(positions):
        stop,_=snaps[pos]
        for i,t,b in skips[prev:stop]:
            key=(i,t)
            if key not in groups:groups[key]=[0]*len(positions)
            groups[key][col]=op('add',groups[key][col],b)
        prev=stop
    totals=[0]*len(positions)
    for (i,t),vec in groups.items():
        v=1 if i==m else rows[i][t]
        for col,b in enumerate(vec):
            if b:totals[col]=op('add',totals[col],op('mul',b,v))
    out={};spent=0
    for col,pos in enumerate(positions):
        spent=op('add',spent,totals[col]);i,t,b=snaps[pos][1]
        out[pos]=(op('sub',rank,spent),op('mul',b,1 if i==m else rows[i][t]))
    return out,len(groups),sum(bool(b) for v in groups.values() for b in v),M.spent

def forward(p,i,t):
    hist=[1];n=t
    for k in p[i:]:
        nxt=[0]*(n+1);running=0;w=math.comb(n+k-2,k-2)
        for gap in range(n+1):
            if gap<len(hist):running+=hist[gap]
            nxt[gap]=running*w
            if gap<n:w=w*(n-gap)//(n-gap+k-2)
        hist=[0]+nxt;n+=k
    return sum(hist)

def audit(p,rank,target,oracle=False):
    root,prefix,raw,snaps,first,rows=dense_trace(p,rank,target);m=len(p)
    old=coefficients(p,prefix,snaps,10**9,False);new=coefficients(p,prefix,snaps,10**9,True)
    ratio=coefficients(p,prefix,snaps,10**9,'ratio')
    check(old[:2]==new[:2]==ratio[:2],'telescoped coefficients')
    check(coefficients(p,prefix,snaps,new[2],True)==new,'coefficient exact cap')
    check(coefficients(p,prefix,snaps,ratio[2],'ratio')==ratio,'ratio exact cap')
    for fn,cap in [(lambda x:coefficients(p,prefix,snaps,x,True),new[2]),(lambda x:coefficients(p,prefix,snaps,x,'ratio'),ratio[2])]:
        try:fn(cap-1)
        except Refusal:pass
        else:raise AssertionError('coefficient one-under')
    g=grouped(*new[:2],rows,m,rank,10**9);check(grouped(*new[:2],rows,m,rank,g[3])==g,'group exact cap')
    try:grouped(*new[:2],rows,m,rank,g[3]-1)
    except Refusal:pass
    else:raise AssertionError('group one-under')
    cache={}
    def count(q):
        i,t,b=q;key=(i,t)
        if key not in cache:cache[key]=forward(p,i,t)
        return b*cache[key]
    if oracle:check(root==count((1,p[0]-1,1)),'independent root')
    prev=0;spent=0;out={}
    for pos,(r,q,stop,bill) in sorted(snaps.items()):
        suffix=q[2]*(1 if q[0]==m else rows[q[0]][q[1]])
        check(g[0][pos]==(r,suffix),'group residual/suffix')
        if oracle:
            for query in raw[prev:stop]:spent+=count(query)
            check(rank-spent==r and count(q)==suffix,'independent residual/suffix')
        prev=stop;out[pos]={'rank_sha256_hex':digest(r),'suffix_sha256_hex':digest(suffix),'legacy':bill,'prefix_sha256':hashlib.sha256(','.join(map(str,prefix[:pos])).encode()).hexdigest()}
    return {'root_sha256_hex':digest(root),'raw_skips':len(raw),'weighted_skips':len(new[0]),'global_keys':g[1],'segment_keys':g[2],'old_coefficient_payload':old[2],'new_coefficient_payload':new[2],'old_coefficient_ops':old[3],'new_coefficient_ops':new[3],'ratio_coefficient_payload':ratio[2],'ratio_coefficient_ops':ratio[3],'group_payload':g[3],'checkpoints':out,'first_legacy_refusal':first,'prefix':prefix,'root':root}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('result');a=ap.parse_args();sys.set_int_max_str_digits(6000)
    tiny=0
    for p in ((2,2),(2,3),(3,2),(3,3),(4,4),(2,2,2),(3,3,2),(2,2,2,2)):
        root=forward(p,1,p[0]-1)
        for r in range(1,root+1):
            for t in range(1,sum(p)+1):audit(p,r,t,True);tiny+=1
    print(json.dumps({'tiny_exact_and_one_under':tiny}),flush=True)
    def load(path):
        with open(path,'rb') as f:b=f.read(65537)
        check(len(b)<=65536,'input length');return json.loads(b)
    d=load(a.input);z=load(a.result);check(d['project_id']==z['project_id']==PROJECT and d['source_sha']==z['source_sha']==SOURCE and d['profile']==z['profile'] and d['weaving_rank']==z['weaving_rank'] and d['weaving_total']==z['production_weaving_total'],'archive identity')
    p=d['profile'];check(len(p)==33 and sum(p)==3569 and all(type(k)==int and 2<=k<=123 for k in p),'profile')
    r=audit(p,int(d['weaving_rank']),520,True);check(r.pop('root')==int(d['weaving_total']),'archived root');prefix=r.pop('prefix')
    for pos,(h,label,day,bill) in EXPECTED.items():check(r['checkpoints'][pos]['prefix_sha256']==h and prefix[pos-1]==label and prefix[:pos].count(label)==day and r['checkpoints'][pos]['legacy']==bill,'archived prefix')
    check(r['first_legacy_refusal']==(82,4995675,5002652),'legacy refusal')
    print(json.dumps({**r,'independent_root_residual_suffix':True,'numeric_witness':None,'whole_call_metered':False,'production_admission':False,'stage2_accepted':False}),flush=True)
if __name__=='__main__':main()
