#!/usr/bin/env python3
"""Afzonderlijk hypothetisch restverschilcontract; geen Clojure Native."""
import hashlib
import itertools
import json
import sys
import zipfile
from collections import Counter, defaultdict
from functools import lru_cache
from math import comb
from pathlib import Path

CAP = 5_000_000
PIN = 'd20f9b49ab6f1b109a3fbd938a183dacdb54eaaf21a0abeb67d78e5f9f105e7d'
PREFIX = '65c683810ee69f740e38334bbc67969d4ac429bc7d7943646a2a02aa14d8ae0b'
sys.set_int_max_str_digits(25000)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

class Refusal(Exception):
    pass

class Book:
    def __init__(self, cap, mode):
        if type(cap) is not int or not 1 <= cap <= CAP or mode not in ('old','new'):
            raise Refusal('ongeldig budget of versie')
        self.cap, self.mode = cap, mode
        self.used, self.events, self.work, self.count_calls = 0, [], [], []
        self.output = None

    def group(self, pos, kind, u, r, operation):
        assert r > 0 and u >= 0 and kind in ('ACTIVE','NEW')
        assert kind != 'NEW' or u > 0
        charge = 1 if self.mode == 'new' and kind == 'NEW' else 1+(u-int(kind=='NEW'))*r
        required = self.used+charge
        self.events.append((pos,kind,self.used,charge,required))
        if required > self.cap:
            raise Refusal('budget')
        self.used = required
        self.work.append((pos,kind))
        return operation()

def moves(s):
    c,o,z = s
    for i in range(min(len(c),o+1)):
        if c[i] and (c[i]>1 or i==z):
            d=list(c); d[i]-=1
            yield i+1,(tuple(d),max(o,i+1),z+int(d[i]==0))

def pick(profile, rank, target, total, count_child, book, fault=None):
    if not 1 <= rank <= total or not 1 <= target <= sum(profile):
        raise Refusal('ongeldige rang of positie')
    s=dict(moves((profile,0,0)))[1]; prefix=(1,)
    while len(prefix)<target:
        c,o,_=s; pos=len(prefix)+1; u=len(c)-o; r=sum(c)
        legal=list(moves(s))
        active=[(i,t) for i,t in legal if i<=o]
        new=[(i,t) for i,t in legal if i>o]
        assert len(new)<=1 and all(i==o+1 for i,_ in new)
        rem=total; choice=None
        if active:
            def count_active():
                nonlocal rank,rem
                if fault==(pos,'ACTIVE'): raise Refusal('foutinspuiting')
                for i,t in active:
                    book.count_calls.append((pos,i))
                    b=count_child(prefix,i,t)
                    if not 0<b<=rem: raise Refusal('blok')
                    if rank<=b: return i,t,b
                    rank-=b; rem-=b
                return None
            choice=book.group(pos,'ACTIVE',u,r,count_active)
        if choice is None:
            if len(new)!=1: raise Refusal('ontbrekend nieuw blok')
            def derive_new():
                if fault==(pos,'NEW'): raise Refusal('foutinspuiting')
                if not 1<=rank<=rem: raise Refusal('restverschil')
                i,t=new[0]
                if book.mode=='old':
                    book.count_calls.append((pos,i))
                    if count_child(prefix,i,t)!=rem: raise Refusal('restverschil')
                return i,t,rem
            choice=book.group(pos,'NEW',u,r,derive_new)
        i,s,total=choice; prefix+=(i,)
    book.output=(prefix,total,rank)
    return book.output

def legal_words(profile):
    r=list(profile)
    def visit(w):
        if not any(r):
            a=[w.index(i) for i in range(1,len(profile)+1)]
            b=[len(w)-1-w[::-1].index(i) for i in range(1,len(profile)+1)]
            if a==sorted(a) and b==sorted(b): yield w
        else:
            for i,n in enumerate(r):
                if n:
                    r[i]-=1; yield from visit(w+(i+1,)); r[i]+=1
    return list(visit(()))

def small():
    profiles=list(dict.fromkeys([(2,2),(2,3),(3,2),(2,2,2),(2,3,2),(3,2,2),(2,2,2,2),(4,4),(4,4,4)]+list(itertools.product((1,2,3),repeat=3))))
    stats=Counter()
    for p in profiles:
        words=legal_words(p); assert words==sorted(set(words))
        lengths=Counter(); lower={}
        for j,w in enumerate(words,1):
            for k in range(1,len(w)+1):
                lengths[w[:k]]+=1; lower.setdefault(w[:k],j)
        def child(prefix,i,_): return lengths[prefix+(i,)]
        stats['woorden']+=len(words)
        for rank,w in enumerate(words,1):
            for target in range(1,len(w)+1):
                prefix=w[:target]; want=(prefix,lengths[prefix],rank-lower[prefix]+1)
                books={}
                for mode in ('old','new'):
                    b=Book(CAP,mode); assert pick(p,rank,target,len(words),child,b)==want
                    books[mode]=b
                    if b.used>1:
                        eq=Book(b.used,mode); assert pick(p,rank,target,len(words),child,eq)==want
                        assert eq.events==b.events and eq.count_calls==b.count_calls
                        low=Book(b.used-1,mode)
                        try: pick(p,rank,target,len(words),child,low)
                        except Refusal as e:
                            assert str(e)=='budget' and low.output is None and low.events==b.events
                            assert low.work==b.work[:-1]
                            assert low.count_calls==[x for x in b.count_calls if not (x[0]==b.work[-1][0] and ((x[1]>max(prefix[:-1]))==(b.work[-1][1]=='NEW')))] if target>1 else not low.count_calls
                        else: raise AssertionError('grens-minus-een')
                        stats['grenzen']+=1
                a,b=books['old'],books['new']
                assert a.work==b.work and b.used==sum(1 if k=='NEW' else q for _,k,_,q,_ in a.events)
                assert len(a.count_calls)-len(b.count_calls)==sum(k=='NEW' for _,k in a.work)
                for fault in b.work:
                    f=Book(CAP,'new')
                    try: pick(p,rank,target,len(words),child,f,fault)
                    except Refusal as e:
                        assert str(e)=='foutinspuiting' and f.output is None
                        assert f.work[-1]==fault and f.events==b.events[:len(f.events)]
                    else: raise AssertionError('foutinspuiting')
                    stats['fouten']+=1
                stats['rang_prefix']+=1
    for cap in (0,-1,CAP+1,True,'5000000'):
        try: Book(cap,'new')
        except Refusal: stats['ongeldig_budget']+=1
        else: raise AssertionError('ongeldig budget')
    return dict(stats,profielen=len(profiles))

# Exacte invoegidentiteit, afkomstig uit het eerdere model van dezelfde tak.
writes=0
@lru_cache(maxsize=2048)
def tail(n,unopened,first):
    global writes
    row=None; total=1
    for j,k in enumerate(unopened):
        constrained=first or j>0
        out=[0]*(n+k+1); prefix=total; weight=1
        for a in range(n,-1,-1):
            t=n-a
            if k>=2:
                if t: weight=weight*(t+k-2)//t
                ways=weight
            else: ways=int(t==0)
            factor=(int(a>=1) if constrained else 1) if row is None else (prefix if constrained else total)
            out[a+1]=factor*ways; writes+=1
            if writes>CAP: raise Refusal('DP-grens')
            if row is not None and constrained: prefix-=row[a]
        row=out; total=sum(row); n+=k
    return total
@lru_cache(maxsize=2048)
def count(s):
    c,o,z=s
    if z==len(c): return 1
    if z==o: return tail(c[z],c[z+1:],True)
    n=c[z]; base=1
    for a in c[z+1:o]: n+=a; base*=comb(n-1,a-1)
    return base*tail(n,c[o:],False)

def canonical(path):
    raw=Path(path).read_bytes(); assert len(raw)==8686 and sha(raw)==PIN
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None and len(z.namelist())==3
        data=z.read('discovery24_canonical_dp_input.json')
        oracle=z.read('discovery24_p520_v2_oracle.edn')
        native=z.read('discovery24_p520_v2_native.edn')
    assert sha(data)=='3c23ca964deaf3986f4a00fae711c3cb1281800902456bb132ebc700ad81259a'
    assert sha(oracle)=='b34fba84efcd44e5597309cb4ff32f01b0d623142170e2e9eed77df592deab47'
    assert sha(native)=='4f6fe6e48d9411b7a5ac9f3970e40945098f6e89844d45201507756333b3badc'
    d=json.loads(data); p=tuple(d['profile']); rank=int(d['weaving_rank']); expected=int(d['weaving_total'])
    assert len(p)==33 and sum(p)==3569 and sha(d['weaving_rank'].encode())=='a5ee76ac92a58289a3c518c7939ff0e50846db4260718778552b34e7f942fcd4'
    assert count((p,0,0))==expected
    b=Book(3455694,'new'); prefix,_,_=pick(p,rank,520,expected,lambda _,i,s:count(s),b)
    assert sha(','.join(map(str,prefix)).encode())==PREFIX and prefix[-1]==10 and prefix.count(10)==18
    assert b.used==3455694 and len(b.work)==551 and Counter(k for _,k in b.work)=={'ACTIVE':519,'NEW':32}
    assert ':actual-fields [5000N 7 17N 27 18N]' in native.decode() and ':normative-fields [5000 7 17N 27 18N]' in native.decode()
    # Geen tweede dure DP: herbereken de precharge uit de exacte gekozen prefix.
    groups=[]; s=(p,0,0)
    for pos,i in enumerate(prefix,1):
        c,o,_=s; legal=dict(moves(s)); assert i in legal
        if pos>1:
            u,r=len(c)-o,sum(c)
            if any(j<=o for j in legal): groups.append((pos,'ACTIVE',u,r))
            if i>o: groups.append((pos,'NEW',u,r))
        s=legal[i]
    def replay(cap,mode):
        x=Book(cap,mode)
        try:
            for pos,kind,u,r in groups: x.group(pos,kind,u,r,lambda:None)
            x.output=prefix
        except Refusal as e: assert str(e)=='budget' and x.output is None
        return x
    exact=replay(b.used,'new'); minus=replay(b.used-1,'new'); full=replay(CAP,'new'); old=replay(CAP,'old'); generic=replay(100000,'new')
    assert b.events==exact.events==full.events and exact.output==full.output==prefix
    assert minus.output is old.output is generic.output is None and minus.work==b.work[:-1]
    assert minus.events[-1]==(520,'ACTIVE',3455693,1,3455694) and old.events[-1]==(82,'ACTIVE',4995675,6977,5002652)
    oldcost=sum(1+(u-int(k=='NEW'))*r for _,k,u,r in groups); assert oldcost==5218257
    return {'oude_kosten':oldcost,'nieuwe_kosten':b.used,'dp_writes':writes,'actieve_tellingen':len(b.count_calls),'groepen':len(groups),'nieuwe_min_een':minus.events[-1],'oude_weigering':old.events[-1],'generieke_weigering':generic.events[-1],'prefix_sha256':PREFIX,'historische_vijf_velden':[5000,7,17,27,18],'nieuwe_native':False}

if __name__=='__main__':
    print(json.dumps({'klein':small(),'canoniek':canonical(sys.argv[1])},sort_keys=True))
