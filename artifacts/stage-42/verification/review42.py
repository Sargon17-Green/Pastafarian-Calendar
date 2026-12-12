#!/usr/bin/env python3
"""கட்டம் 42 இன் மூல வரிசைகளுக்கும் தேர்வுகளுக்கும் சுயாதீன மறுகணக்கீடு."""
import csv
import hashlib
import io
import json
import math
import sys
import zipfile
from collections import Counter
from functools import cache

M=(1<<127)-1
FIXTURE='de621f0fb52ef3436d4d9b30f6c084a2b011c8e20fe45a687b3c720fa73c0e05'

def check(condition, detail):
    if not condition:
        raise ValueError(detail)

def distinct(pairs):
    obj={}
    for key,value in pairs:
        check(key not in obj,('நகல் JSON விசை',key))
        obj[key]=value
    return obj

def reject(text):
    raise ValueError(('முழு எண் அல்ல',text))

def parse(text):
    return json.loads(text,object_pairs_hook=distinct,parse_float=reject,parse_constant=reject)

def same(actual,expected,path=''):
    check(type(actual) is type(expected),('தவறான வகை',path,type(actual).__name__))
    if type(expected) is dict:
        check(actual.keys()==expected.keys(),('புல வேறுபாடு',path,actual.keys()^expected.keys()))
        for key, value in expected.items():
            same(actual[key],value,path+'/'+key)
    elif type(expected) is list:
        check(len(actual)==len(expected),('தவறான நீளம்',path))
        for i,(a,e) in enumerate(zip(actual,expected)):
            same(a,e,f'{path}/{i}')
    else:
        check(actual==expected,('மதிப்பு வேறுபாடு',path,actual,expected))

def compositions(g,k):
    if k==1:
        yield (g,)
        return
    for head in range(1,g-k+2):
        for tail in compositions(g-head,k-1):
            yield (head,)+tail

def boundary(parts,r):
    for p in parts[:-1]:
        r-=p
        if r<=0:
            return r==0
    return False

def integer(token):
    check(token.isascii() and token.isdecimal() and str(int(token))==token,
          ('முழு எண் புலப் பிழை',token))
    return int(token)

def ranks(data,proof):
    records=csv.reader(io.StringIO(data,newline=''),strict=True)
    fields=['g','k','r','family_rank','parts']
    check(next(records,None)==fields,'தலைப்புப் பிழை')
    rows={}
    for line in records:
        check(len(line)==5,('புல எண்ணிக்கை',records.line_num))
        g,k,r,q,parts=line
        key=integer(g),integer(k),None if r=='' else integer(r),integer(q)
        check(key not in rows,('நகல் வரிசை',key))
        rows[key]=tuple(integer(x) for x in parts.split(':'))
    size=len(rows)
    totals=Counter()
    first=None
    for g in range(6,13):
        for k in range(6,g+1):
            totals['families']+=1
            family=list(compositions(g,k))
            check(len(family)==math.comb(g-1,k-1),(g,k))
            for r in (*range(1,g),0,g,None):
                inner=r not in (0,g,None)
                totals['internal_cases' if inner else 'control_cases']+=1
                valid=0
                for q,want in enumerate(family,1):
                    key=g,k,r,q
                    got=rows.pop(key,None)
                    check(got==want,('விடுபாடு அல்லது பகிர்வுப் பிழை',key,want,got))
                    if not inner:
                        totals['control_rows']+=1
                    elif boundary(got,r):
                        totals['valid_rows']+=1
                        valid+=1
                    else:
                        totals['invalid_rows']+=1
                        if first is None:
                            first=dict(zip(fields,[str(g),str(k),str(r),str(q),':'.join(map(str,got))]))
                if inner:
                    check(valid==math.comb(g-2,k-2),('எல்லை எண்ணிக்கை',g,k,r))
    check(not rows,('கூடுதல் வரிசைகள்',len(rows)))
    check(totals==dict(families=28,internal_cases=252,control_cases=84,
                       valid_rows=15322,invalid_rows=10702,control_rows=7530),totals)
    same(proof,first,'எதிர்சான்று')
    return dict(totals,rows=size,first_invalid=first)

def save(v):
    return (v%M) or M

def draw(s,seal,n):
    # திசை வளையத்தில் ஒவ்வொரு நிராகரிப்பையும் தனித்தனியாகக் கடக்கிறோம்.
    ring=s['order']
    follows=dict(zip(ring,ring[1:]+ring[:1]))
    b=dict(enumerate(s['bowls'],1))
    first=save(pow(b[2]+181+seal,2,M)+179*b[follows[2]]+seal)
    bit=save(pow(first+194+seal,2,M)+193*first+197*b[6]) & 1
    step=2*bit-1
    for rejected in range(M%n+1):
        ticket=save(first+rejected*step)
        if ticket<=M-M%n:
            return (ticket%n or n),rejected
    raise ValueError('தேர்வு வளையம் முடிவடையவில்லை')

@cache
def ways(g,k,r):
    # r என்பது இன்னும் எட்டப்படாத எல்லைக்கான தொலைவு. பூஜ்யம் கட்டுப்பாடற்றதைக் குறிக்கும்.
    if k==0:
        return int(g==0 and r==0)
    limit=min(g-k+1,r or g)
    return sum(ways(g-h,k-1,max(r-h,0)) for h in range(1,limit+1))

def choose(s,g,k,r):
    n=ways(g,k,r)
    check(n==math.comb(g-2,k-2) if r else n==math.comb(g-1,k-1),'குடும்ப அளவு')
    rank,steps=draw(s,21,n)
    remain=rank
    parts=[]
    while k:
        for h in range(1,min(g-k+1,r or g)+1):
            nr=max(r-h,0)
            block=ways(g-h,k-1,nr)
            if remain>block:
                remain-=block
            else:
                parts.append(h)
                g,k,r=g-h,k-1,nr
                break
        else:
            raise ValueError('தரவரிசை வரம்பு')
    check((g,k,r,remain)==(0,0,0,1),'தேர்வு மீதி')
    return n,rank,parts,steps

def expectations(fx):
    out={}
    rejected=0
    for s in fx['sauces']:
        for y in fx['years']:
            g=y['g']
            days=y['gate_days']
            origin=y['open_gate_index']
            gates={day:origin+i for i,day in enumerate(days)}
            cases={'open':days[0], 'close':days[-1], 'r1':days[1],
                   'rmid':days[g//2], 'rlast':days[-2], 'nongate':days[0]+1}
            for label,d in cases.items():
                gate=gates.get(d)
                r=0 if gate is None or gate in (origin,origin+g) else gate-origin
                q,steps=draw(s,20,g-5)
                k=q+5
                a,b,c,x=choose(s,g,k,0)
                m,n,p,z=choose(s,g,k,r)
                rejected+=steps+x+z
                key=s['id'],g,label
                check(key not in out,key)
                out[key]=dict(seed=key[0],g=g,case=label,day=d,gate=gate,k=k,
                              legacy_k=k,legacy_count=a,legacy_rank=b,legacy_parts=c,
                              corrected_count=m,corrected_rank=n,production_parts=p)
    check(len(out)==24,len(out))
    return out,rejected

def selections(data,fx):
    want,rejected=expectations(fx)
    differences=[]
    invalid=[]
    seen=set()
    for text in data.splitlines():
        row=parse(text)
        check(type(row) is dict,'வழக்குப் பதிவு தேவை')
        key=row['seed'],row['g'],row['case']
        check(key in want and key not in seen,('தவறான அல்லது நகல் வழக்கு',key))
        same(row,want[key],str(key))
        seen.add(key)
        a,b=row['legacy_parts'],row['production_parts']
        r={'r1':1,'rmid':row['g']//2,'rlast':row['g']-1}.get(row['case'])
        if r is None:
            check(a==b,('கட்டுப்பாட்டுப் பிழை',key))
        else:
            check(boundary(b,r),('உற்பத்தியில் எல்லை இல்லை',key))
            if not boundary(a,r):
                invalid.append(key)
        if a!=b:
            differences.append(key)
    check(seen==set(want),('விடுபட்ட வழக்குகள்',set(want)-seen))
    return dict(cases=len(seen),differences=len(differences),missing_boundary=len(invalid),
                changed_cases=differences,missing_cases=invalid,rejected_steps=rejected)

def review(file):
    with zipfile.ZipFile(file) as z:
        names=z.namelist()
        check(len(names)==len(set(names)),'நகல் கோப்பு')
        fx=z.read('fixtures.json')
        check(hashlib.sha256(fx).hexdigest()==FIXTURE,'உறைந்த உள்ளீடு மாறியது')
        a=ranks(z.read('rank.csv').decode(),parse(z.read('counterexample.json')))
        b=selections(z.read('selection.jsonl').decode(),parse(fx))
        return dict(rank=a,selection=b)

if __name__=='__main__':
    check(len(sys.argv)==2,'பயன்பாடு python -B review42.py stage42.zip')
    print(json.dumps(review(sys.argv[1]),ensure_ascii=False,sort_keys=True))
