#!/usr/bin/env python3
"""Independent transcription of the Hebrew Scroll, tablets I-XVIII, for c=F only.
No import or call of either calendar converter. Full candidate enumeration.
"""
import hashlib, itertools, json, pathlib, sys
M=2**127-1
F=-15055671

def save(x): return (x-1)%M+1

def stone_rows():
    a=[17,29,43,71,101]; rows=[None,a]
    for i in range(2,47):
        a=[save(a[0]**2+3*a[1]+i),save(a[1]**2+5*a[2]+a[0]),save(a[2]**2+7*a[3]+a[1]),save(a[3]**2+11*a[4]+a[2]),save(a[4]**2+13*a[0]+a[3])]
        rows.append(a)
    return rows
ST=stone_rows()
PERMS=list(itertools.permutations(range(6)))
GR=[(3,5,7,11),(5,7,11,13),(7,11,13,17),(11,13,17,19),(13,17,19,23),(17,19,23,29),(19,23,29,31),(23,29,31,37),(29,31,37,41),(31,37,41,43),(37,41,43,47)]

def tag(d): return 2*abs(d-F)+(d>=F)

def cook(t):
    a=1; b=tag(t); dist=abs(t-F)+1; link=a+b; direction=1 if t<F else 2 if t==F else 3
    drops={}
    for k in range(1,8):
        x=save(a+(2*k+1)*b+(3*k+1)*dist+(4*k+2)*link+(4*k+4)*direction+sum(ST[k]))
        for j in range(1,8): x=save(x*x+3*x+ST[k][(j-1)%5]+j)
        drops[1-k]=x
    bowls=[save((a+b*j+dist+link+direction+p*p)**2+j) for j,p in enumerate([17,19,23,29,31,37],1)]
    for i in range(1,47):
        s=ST[i]; p,q,r=(drops[i-j] for j in (1,3,7))
        x=save(sum(u*v for u,v in zip(s,(a,b,dist,link,direction)))+p+3*q+5*r+i)
        for j,(aa,bb,cc,dd) in enumerate(GR): x=save(x*x+aa*x+bb*p+cc*q+dd*r+s[j%5])
        drops[i]=x; order=PERMS[(x-1)%720]; old=bowls[:]; new=[0]*6
        for j,k in enumerate(order):
            prev=old[order[(j-1)%6]]; nxt=old[order[(j+1)%6]]
            pour=save(x*x+s[j]*old[k]+(3+2*j)*i) if j<3 else 0
            y=old[k]+2*prev+3*nxt+pour+x+s[j%5]
            new[k]=save(y*y+5*prev*nxt+i*(j+1))
        bowls=new
    latch=order
    for j in range(1,13):
        old=bowls[:]; total=save(sum(old)+149*j); order=PERMS[(total-1)%720]; new=[0]*6
        for pos,k in enumerate(order,1):
            prev=old[order[(pos-2)%6]]; nxt=old[order[pos%6]]
            y=old[k]+3*prev+5*nxt+total+j+pos*pos
            new[k]=save(y*y+7*prev*nxt)
        bowls=new
    return bowls,latch

def choice(t,seal,n):
    assert 1<=n<=M
    bowls,order=cook(t); following=order[(order.index(0)+1)%6]
    q=save((bowls[0]+seal+181)**2+179*bowls[following]+seal)
    direction=save((q+seal+1+193)**2+193*q+197*bowls[5])
    limit=M//n*n
    if q>limit: accepted=1 if direction%2 else limit
    else: accepted=q
    rank=(accepted-1)%n+1
    return rank,{'first_answer':str(q),'direction_number':str(direction),'acceptance_limit':str(limit),'accepted':str(accepted),'rank':rank,'choices':n,'last_drop_order':[x+1 for x in order],'final_bowls':[str(x) for x in bowls]}

def derive():
    gates={0:F}; witnesses={}
    for sign in (-1,1):
        n=0
        while abs(gates[sign*n]-F)<=5778:
            n+=1; assert n<=138
            rank,proof=choice(F+sign*n,1,922)
            gap=rank+41; assert 42<=gap<=963
            gates[sign*n]=gates[sign*(n-1)]+sign*gap
            witnesses[str(sign*n)]={'question_day':F+sign*n,'gap':gap,'gate':gates[sign*n],**proof}
    # Outside gates prove completeness: a qualifying year containing F cannot
    # have either endpoint beyond F +/- 5778; strict monotonicity excludes farther gates.
    candidates=sorted((gates[j]-gates[i],gates[i],i,j) for i in gates for j in gates if i<0<=j and j-i>=6 and 252<=gates[j]-gates[i]<=5778)
    rank,proof=choice(F,10,len(candidates)); length,opening,i,j=candidates[rank-1]
    return {'schema':'SOAK_V273_SCROLL_BOUNDARY_MODEL/1','calculation_day':F,'year':5000,'gates':gates,'gate_witnesses':witnesses,'candidate_count':len(candidates),'candidates':[{'length':l,'open_gate':o,'open_index':a,'close_index':b,'close_gate':gates[b]} for l,o,a,b in candidates],'year_selection':proof,'selected':{'open_index':i,'close_index':j,'first_target_day':opening+1,'last_target_day':gates[j],'days':length},'evidence_class':'INDEPENDENT_TRANSCRIPTION_MODEL_NOT_CONVERTER_F','native_date_calls':0,'whole_year_credit':0,'admitted_engines':0,'STOP_NEW_NATIVE_SOAK_DISPATCH':True}

if __name__=='__main__':
    authority=pathlib.Path(sys.argv[1]); output=pathlib.Path(sys.argv[2]); raw=authority.read_bytes()
    result=derive(); result['authority']={'filename':authority.name,'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'sections':'Tablets I-XVIII; note 13 fixes 5781 typo to 5778','source_version':'library file_00000000dd388210bb82857e93235e30 version 1'}
    result['model_sha256']=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()
    output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'selected':result['selected'],'candidate_count':result['candidate_count'],'rank':result['year_selection']['rank'],'gate_count':len(result['gates']),'outside':(min(result['gates'].values()),max(result['gates'].values())),'authority':result['authority'],'model_sha256':result['model_sha256']},ensure_ascii=False))
