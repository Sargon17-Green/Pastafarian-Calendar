#!/usr/bin/env python3
"""Independent Scroll year-boundary oracle, fixed work day = foundation.
Source: Sargon17-Green/pastafari-calendar@73a3ff88d34133a002f9bf6151fcdf3452b7b777,
sources/מגילת העיתים.md, tables I, II, VII-XIX. No WAT dependencies.
All offsets below are relative to foundation; output days are absolute Rata Die.
This is a year-boundary oracle, not a five-field calendar oracle.
"""
import argparse, itertools, json, time
from functools import lru_cache
M=(1<<127)-1
ANCHOR=-15055671
PERMS=tuple(itertools.permutations(range(6)))
P=(3,5,7,11,13,17,19,23,29,31,37,41,43,47)

def keep(x):
    return (x-1)%M+1

def day_id(x):
    return 2*x+1 if x>=0 else -2*x

def stones():
    out=[(17,29,43,71,101)]
    for n in range(2,47):
        a,b,c,d,e=out[-1]
        out.append(tuple(map(keep,(a*a+3*b+n,b*b+5*c+a,c*c+7*d+b,d*d+11*e+c,e*e+13*a+d))))
    return out
S=stones()

def sauce(work,asked):
    a,b=day_id(work),day_id(asked)
    d=abs(work-asked)+1; c=a+b; v=1 if asked<work else 2 if asked==work else 3
    drops=[]
    for i in range(7,0,-1):
        s=S[i-1]; x=keep(a+(2*i+1)*b+(3*i+1)*d+(4*i+2)*c+(4*i+4)*v+sum(s))
        for j in range(1,8): x=keep(x*x+3*x+s[(j-1)%5]+j)
        drops.append(x)
    bowls=[keep((a+(i+1)*b+d+c+v+k*k)**2+i+1) for i,k in enumerate((17,19,23,29,31,37))]
    for i,s in enumerate(S,1):
        p,q,r=drops[-1],drops[-3],drops[-7]
        x=keep(sum(k*l for k,l in zip(s,(a,b,d,c,v)))+p+3*q+5*r+i)
        for j in range(11): x=keep(x*x+P[j]*x+P[j+1]*p+P[j+2]*q+P[j+3]*r+s[j%5])
        drops.append(x)
        order=PERMS[(x-1)%720]; new=[0]*6
        for j,k in enumerate(order):
            u,w=bowls[order[j-1]],bowls[order[(j+1)%6]]
            pour=keep(x*x+s[j]*bowls[k]+(3+2*j)*i) if j<3 else 0
            z=bowls[k]+2*u+3*w+pour+x+s[j%5]
            new[k]=keep(z*z+5*u*w+i*(j+1))
        bowls=new
    final_order=order
    for i in range(1,13):
        x=keep(sum(bowls)+149*i); order=PERMS[(x-1)%720]; new=[0]*6
        for j,k in enumerate(order):
            u,w=bowls[order[j-1]],bowls[order[(j+1)%6]]
            z=bowls[k]+3*u+5*w+x+i+(j+1)**2
            new[k]=keep(z*z+7*u*w)
        bowls=new
    return bowls,final_order

def select(work,asked,seal,n):
    assert 1<=n<=M
    bowls,order=sauce(work,asked)
    nxt=order[(order.index(0)+1)%6]
    first=keep((bowls[0]+seal+181)**2+179*bowls[nxt]+seal)
    direction=keep((first+seal+1+193)**2+193*first+197*bowls[5])
    lim=M//n*n
    if first>lim: first=1 if direction%2 else lim
    return (first-1)%n # zero-based rank

class Gates:
    def __init__(self): self.days={0:0}; self.low=self.high=0
    def get(self,i):
        while i<self.low:
            j=self.low-1; self.days[j]=self.days[self.low]-(42+select(0,j,1,922)); self.low=j
        while i>self.high:
            j=self.high+1; self.days[j]=self.days[self.high]+42+select(0,j,1,922); self.high=j
        return self.days[i]

def foundation(g):
    candidates=[]
    for i in range(-1,-139,-1):
        od=g.get(i)
        if -od>5778: break
        for j in range(0,139):
            cd=g.get(j); length=cd-od
            if length>5778: break
            if j-i>=6 and length>=252: candidates.append((length,od,i,j,cd))
    candidates.sort()
    length,od,i,j,cd=candidates[select(0,0,10,len(candidates))]
    return i,j

def prior(g,close):
    cd=g.get(close); options=[]
    for i in range(close-1,close-139,-1):
        od=g.get(i); length=cd-od
        if length>5778: break
        if close-i>=6 and length>=252: options.append(i)
    return options[select(0,cd,12,len(options))]

def forward_probe(g, year, close):
    # Scroll table XIX: known closing gate is opening gate and asked day.
    # Enumerate in ascending distance; do not infer the inverse of prior().
    od=g.get(close); options=[]
    for k in range(close+1,close+139):
        cd=g.get(k); length=cd-od
        if length>5778: break
        if k-close>=6 and length>=252: options.append(k)
    assert options
    rank=select(0,od,11,len(options))
    k=options[rank]; cd=g.get(k)
    return dict(kind='FORWARD_SEAL11_ORACLE',source_year=str(year),seal=11,
                candidate_count=len(options),rank_1based=rank+1,
                record=dict(year=year+1,open_index=close,close_index=k,
                            open_day=ANCHOR+od,close_day=ANCHOR+cd,length=cd-od))


def backward_probe(g, year, source_open_index):
    # The previous year's close is the current year's open gate.
    # Enumerate candidate openings from nearest to farthest and use seal 12.
    close_index = source_open_index
    cd = g.get(close_index)
    options = []
    for i in range(close_index - 1, close_index - 139, -1):
        od = g.get(i)
        length = cd - od
        if length > 5778:
            break
        if close_index - i >= 6 and length >= 252:
            options.append(i)
    assert options
    rank = select(0, cd, 12, len(options))
    i = options[rank]
    od = g.get(i)
    return dict(
        kind='BACKWARD_SEAL12_ORACLE',
        source_year=str(year),
        seal=12,
        candidate_count=len(options),
        rank_1based=rank + 1,
        record=dict(
            year=year - 1,
            open_index=i,
            close_index=close_index,
            open_day=ANCHOR + od,
            close_day=ANCHOR + cd,
            length=cd - od,
        ),
    )

def main():
    p=argparse.ArgumentParser(); p.add_argument('--steps',type=int,default=5001); p.add_argument('--all',action='store_true'); p.add_argument('--directional',action='store_true'); args=p.parse_args()
    assert 0<=args.steps<=5001
    g=Gates(); i,j=foundation(g); started=time.monotonic()
    for step in range(args.steps+1):
        year=5000-step; od,cd=g.get(i),g.get(j)
        assert 252<=cd-od<=5778 and j-i>=6
        if args.all or step in (0,1,10,27,args.steps) or year in (1,0,-1):
            print(json.dumps(dict(step=step,year=str(year),open_index=str(i),close_index=str(j),open_day=str(ANCHOR+od),close_day=str(ANCHOR+cd),length=str(cd-od),gate_cache=len(g.days))),flush=True)
        if args.directional and year in (1,0):
            print(json.dumps(backward_probe(g,year,i)),flush=True)
        if args.directional and year in (1,0,-1):
            print(json.dumps(forward_probe(g,year,j)),flush=True)
        if step<args.steps: j,i=i,prior(g,i)
    print(json.dumps(dict(scope='INDEPENDENT_YEAR_BOUNDARIES_ONLY',steps=args.steps,elapsed_s=time.monotonic()-started,gate_cache=len(g.days))),flush=True)

if __name__=='__main__': main()
