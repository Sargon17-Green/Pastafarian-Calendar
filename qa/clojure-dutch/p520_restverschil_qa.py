import sys,json,hashlib,zipfile
from functools import lru_cache
from math import comb
from time import monotonic
sys.set_int_max_str_digits(25000)

def moves(state):
    c,o,z=state
    for i in range(min(len(c),o+1)):
        if c[i] and (c[i]>1 or i==z):
            d=list(c);d[i]-=1
            yield i+1,(tuple(d),max(o,i+1),z+int(d[i]==0))

writes=0
@lru_cache(maxsize=2048)
def tail(n,unopened,first):
    global writes
    row=None; total=1
    for j,k in enumerate(unopened):
        constrained=first or j>0
        out=[0]*(n+k+1);prefix=total;weight=1
        for a in range(n,-1,-1):
            t=n-a
            if k>=2:
                if t:weight=weight*(t+k-2)//t
                ways=weight
            else:ways=int(t==0)
            factor=(int(a>=1) if constrained else 1) if row is None else (prefix if constrained else total)
            out[a+1]=factor*ways
            writes+=1
            if writes>5_000_000:raise RuntimeError('DP-grens overschreden')
            if row is not None and constrained:prefix-=row[a]
        row=out;total=sum(row);n+=k
    return total
@lru_cache(maxsize=2048)
def count(state):
    c,o,z=state
    if z==len(c):return 1
    if z==o:return tail(c[z],c[z+1:],True)
    n=c[z];base=1
    for a in c[z+1:o]:
        n+=a;base*=comb(n-1,a-1)
    return base*tail(n,c[o:],False)

def trace(profile,rank,target,oracle,total=None,verify_new=False):
    root=(tuple(profile),0,0)
    if total is None:total=oracle(root)
    assert 1<=rank<=total
    state=dict(moves(root))[1];prefix=[1];T=total;A=B=0;new_groups=0;verified=0
    while len(prefix)<target:
        c,o,z=state;U=len(c)-o;R=sum(c);legal=list(moves(state));active=[(i,s) for i,s in legal if i<=o];new=[(i,s) for i,s in legal if i==o+1]
        if active:A+=1+U*R
        remainder=T
        for i,s in active:
            b=oracle(s);assert 0<b<=remainder
            if rank<=b:
                choice=(i,s,b);break
            rank-=b;remainder-=b
        else:
            assert len(new)==1 and 1<=rank<=remainder
            i,s=new[0]
            if verify_new:
                assert oracle(s)==remainder;verified+=1
            B+=1+(U-1)*R;new_groups+=1
            choice=(i,s,remainder)
        i,state,T=choice;prefix.append(i)
    return prefix,A,B,new_groups,verified

def brute(profile):
    result=[];rem=list(profile)
    def visit(w):
        if len(w)==sum(profile):
            first=[w.index(i) for i in range(1,len(profile)+1)]
            last=[len(w)-1-w[::-1].index(i) for i in range(1,len(profile)+1)]
            if first==sorted(first) and last==sorted(last):result.append(tuple(w))
            return
        for i,x in enumerate(rem):
            if x:rem[i]-=1;visit(w+[i+1]);rem[i]+=1
    visit([]);return result

if __name__=='__main__':
    cases=words=0
    for p in [(2,2),(2,3),(3,2),(2,2,2),(2,3,2),(3,2,2),(2,2,2,2),(4,4),(4,4,4)]:
        w=brute(p);words+=len(w)
        @lru_cache(None)
        def exact(s):return sum(exact(ch) for _,ch in moves(s)) if sum(s[0]) else 1
        assert exact((p,0,0))==len(w)
        for r,word in enumerate(w,1):
            for t in range(1,len(word)+1):
                assert tuple(trace(p,r,t,exact,verify_new=True)[0])==word[:t];cases+=1
    print('kleine gevallen',words,cases,flush=True)
    with zipfile.ZipFile(sys.argv[1]) as z:d=json.loads(z.read('discovery24_canonical_dp_input.json'))
    p=tuple(d['profile']);r=int(d['weaving_rank']);expected=int(d['weaving_total'])
    start=monotonic();actual=count((p,0,0));assert actual==expected
    prefix,A,B,ng,v=trace(p,r,520,count,actual,True)
    digest=hashlib.sha256(','.join(map(str,prefix)).encode()).hexdigest();assert digest=='65c683810ee69f740e38334bbc67969d4ac429bc7d7943646a2a02aa14d8ae0b';assert (A,B,ng,v)==(3455662,1762595,32,32)
    print(json.dumps({'modus':'vergelijking met afzonderlijke NEW-telling','prefix':digest,'actief':A,'nieuw':B,'nieuw_controles':v,'dp_writes':writes,'tijd_s':monotonic()-start}),flush=True)
    count.cache_clear();tail.cache_clear();writes=0;start=monotonic()
    actual=count((p,0,0));assert actual==expected
    prefix2,A2,B2,ng2,v2=trace(p,r,520,count,actual,False);assert (prefix2,A2,B2,ng2)==(prefix,A,B,ng)
    print(json.dumps({'modus':'exact restverschil zonder afzonderlijke NEW-telling','prefix':digest,'actief':A2,'oud_nieuw':B2,'nieuw_restbewerkingen':ng2,'dp_writes':writes,'tijd_s':monotonic()-start,'hypothetische_kosten_met_1_per_nieuw':A2+ng2}),flush=True)
