"""Independent B06 calendar-boundary oracle; derives seal-11 forward and seal-12 backward cases without reading WAT output.

This module intentionally supplies the calendar/selector side of the differential only.
The full month-weave word is computed separately by stage02_calendar_weave_independent_oracle.py.
"""

#!/usr/bin/env python3
"""WAT+Español foundation boundary five-field oracle, no WASM input.
Composes the same branch's signed-year and compositional QA algorithms.
Endpoint month IDs follow from strictly ordered first/last occurrences;
weave family cardinality and canonical selected rank are computed separately.
"""
import itertools, math, json, sys
from functools import lru_cache
if hasattr(sys,'set_int_max_str_digits'): sys.set_int_max_str_digits(0)
M=(1<<127)-1
ANCHOR=-15055671
PERMS=tuple(itertools.permutations(range(6)))
P=(3,5,7,11,13,17,19,23,29,31,37,41,43,47)
def keep(x): return (x-1)%M+1
def day_id(x): return 2*x+1 if x>=0 else -2*x
S=[(17,29,43,71,101)]
for n in range(2,47):
    a,b,c,d,e=S[-1]
    S.append(tuple(map(keep,(a*a+3*b+n,b*b+5*c+a,c*c+7*d+b,d*d+11*e+c,e*e+13*a+d))))
@lru_cache(maxsize=256)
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

def select(asked,bowl,seal,n):
    assert n>0
    bs,order=sauce(0,asked); i=bowl-1; nxt=order[(order.index(i)+1)%6]
    first=keep((bs[i]+seal+181)**2+179*bs[nxt]+seal)
    parity=keep((first+seal+194)**2+193*first+197*bs[5]); direction=1 if parity%2 else -1
    width=M; places=1
    while width<n:
        width*=M; places+=1; assert places<=253
    value=1+sum(((first-1+j*direction)%M)*M**j for j in range(places))
    upper=width-width%n
    if value>upper: value=1 if direction==1 else upper
    return (value-1)%n+1

class Gates:
    def __init__(self): self.days={0:0}; self.low=self.high=0
    def get(self,i):
        while i<self.low:
            j=self.low-1; self.days[j]=self.days[self.low]-(41+select(j,1,1,922)); self.low=j
        while i>self.high:
            j=self.high+1; self.days[j]=self.days[self.high]+41+select(j,1,1,922); self.high=j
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
    _,_,i,j,_=candidates[select(0,1,10,len(candidates))-1]
    return i,j

def neighbor(g,gate,forward):
    day=g.get(gate); options=[]
    for distance in range(1,139):
        other=gate+(distance if forward else -distance)
        length=abs(g.get(other)-day)
        if length>5778: break
        if distance>=6 and length>=252: options.append(other)
    return options[select(day,1,11 if forward else 12,len(options))-1]

def count_parts(rem,slots,cumulative,required,hit):
    if slots==0: return int(rem==0 and (required<0 or hit))
    if rem<slots: return 0
    if required<0 or hit: return math.comb(rem-1,slots-1)
    local=required-cumulative
    return math.comb(rem-2,slots-2) if 0<local<rem and slots>=2 else 0

def parts(gates,count,required,rank):
    rem,cumulative,hit=gates,0,False; result=[]
    for pos in range(count):
        for width in range(1,rem-(count-pos-1)+1):
            end=cumulative+width; new_hit=hit or (required>=0 and end==required)
            block=0 if required>=0 and not hit and end>required else count_parts(rem-width,count-pos-1,end,required,new_hit)
            if rank>block: rank-=block; continue
            result.append(width);rem-=width;cumulative=end;hit=new_hit;break
        else: raise AssertionError('partition unrank')
    assert rem==0 and rank==1 and (required<0 or hit)
    return result

def names(master,k,rank):
    u=list(range(1,master+1));code=rank-1;result=[]
    for p in range(k):
        choice,code=divmod(code,math.perm(master-p-1,k-p-1));result.append(u.pop(choice))
    assert code==0
    return result
@lru_cache(maxsize=20000)
def bounded_count(total,slots):
    if slots==0:return int(total==0)
    if slots<0 or not 4*slots<=total<=123*slots:return 0
    shifted=total-4*slots
    return sum((-1)**j*math.comb(slots,j)*math.comb(shifted-j*120+slots-1,slots-1) for j in range(min(slots,shifted//120)+1))
def month_lengths(total,count,rank):
    remaining=total;answer=[]
    for i in range(count):
        for candidate in range(4,124):
            block=bounded_count(remaining-candidate,count-i-1)
            if rank>block:rank-=block;continue
            answer.append(candidate);remaining-=candidate;break
        else:raise AssertionError('month composition unrank')
    assert remaining==0 and rank==1
    return answer

def weave_count(lengths):
    remaining=sum(q-1 for q in lengths);counts=[1]*(remaining+1)
    for q in reversed(lengths):
        remaining-=q-1;subtotal,coefficient=0,1;new=[]
        for r in range(remaining+1):
            subtotal+=coefficient*counts[r+q-1];new.append(subtotal)
            coefficient=coefficient*(q+r-1)//(r+1)
        counts=new
    assert remaining==0 and len(counts)==1
    return counts[0]

def year_structure(g,number,i,j):
    od,cd=g.get(i),g.get(j);length=cd-od;G=j-i;assert 252<=length<=5778 and G>=6
    offsets=[g.get(k)-od for k in range(i,j+1)];assert offsets[-1]==length
    required=-i if i<0<j else -1;asked=od+1
    k=5+select(asked,2,20,min(17,G)-5)
    cp=parts(G,k,required,select(asked,2,21,count_parts(G,k,0,required,False)))
    cn=names(17,k,select(asked,5,22,math.perm(17,k)))
    minm=max(3,(length+122)//123);maxm=min(47,length//4)
    m=minm-1+select(asked,3,30,maxm-minm+1)
    ml=month_lengths(length,m,select(asked,3,31,bounded_count(length,m)))
    count=weave_count(ml);rank=select(asked,4,32,count)
    mn=names(47,m,select(asked,5,33,math.perm(47,m)))
    assert 1<=rank<=count and sum(cp)==G and sum(ml)==length
    return dict(year=number,open_index=i,close_index=j,open_day=od+ANCHOR,close_day=cd+ANCHOR,length=length,cutlet_partition=cp,cutlet_names=cn,month_lengths=ml,month_names=mn,weave_count=str(count),weave_rank=str(rank),first=[str(number),cn[0],1,mn[0],1],last=[str(number),cn[-1],length-offsets[G-cp[-1]],mn[-1],ml[-1]])

def main():
    g=Gates();i,j=foundation(g);assert (i,j,g.get(i)+ANCHOR,g.get(j)+ANCHOR)==(-4,4,-15057703,-15053459)
    prev=year_structure(g,4999,neighbor(g,i,False),i)
    y=year_structure(g,5000,i,j)
    nxt=year_structure(g,5001,j,neighbor(g,j,True))
    assert prev['close_day']==y['open_day'] and nxt['open_day']==y['close_day']
    cases=[dict(label='opening',target=y['open_day'],expected=prev['last']),dict(label='opening+1',target=y['open_day']+1,expected=y['first']),dict(label='closing',target=y['close_day'],expected=y['last']),dict(label='closing+1',target=y['close_day']+1,expected=nxt['first'])]
    data=dict(project_id='PC-BRANCH-WAT-SPANISH',calculation_day=ANCHOR,scope='INDEPENDENT_ENDPOINT_ORACLE',years=[prev,y,nxt],cases=cases)
    json.dump(data,sys.stdout,sort_keys=True,separators=(',',':'));print()
if __name__=='__main__':main()
