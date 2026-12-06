"""QA only: rank-independent dependency closure for the reverse aggregate.
Not a production-equivalent ledger, admission, or native regression.
Pinned run 47535165384 / job 145720842719 / artifact 15939077678.
"""
import json
from itertools import accumulate
from math import comb

PROFILE = (103,119,108,107,112,95,116,113,117,70,85,120,111,122,110,75,116,107,121,122,100,93,119,106,80,114,123,117,113,114,117,102,122)
CAP = 5_000_000

def closure(profile):
    # Root F_1(k_0-1). F_i(t) depends on all F_i(0..t) via
    # running sum, and F_(i+1)(k_i-1..t+k_i-1).
    # Running sums have positive terms; no zero-weight branch can be skipped.
    tops = [profile[0]-1]
    for k in profile[1:-1]:
        tops.append(tops[-1]+k-1)
    return tops

def explicit_closure(profile):
    # Independent graph walk for tiny profiles, not the closed formula.
    todo = [(1, profile[0]-1)]
    seen = set()
    while todo:
        i,t = todo.pop()
        if (i,t) in seen:
            continue
        seen.add((i,t))
        if t:
            todo.append((i,t-1))
        if i+1 < len(profile):
            todo.append((i+1,t+profile[i]-1))
    return seen

def reverse(profile, cap=None):
    tops=closure(profile)
    prev=None
    words=bits=cells=0
    for i in range(len(profile)-1,0,-1):
        k=profile[i]
        row=[]
        acc=0
        for t in range(tops[i-1]+1):
            acc += comb(t+k-2,k-2)*(1 if prev is None else prev[t+k-1])
            b=acc.bit_length()
            w=(b+63)//64
            if cap is not None and words+w>cap:
                return {'status':'REFUSED','i':i,'t':t,'spent':words,'next':w,'required':words+w}
            # The diagnostic charges before row insertion only, not before arithmetic.
            row.append(acc)
            words+=w
            bits+=b
            cells+=1
        prev=row
    return {'status':'QA_ONLY','root':prev[-1], 'cells':cells,'bits':bits,'words':words}

def forward(profile):
    # Independent forward insertion-gap decomposition, no reverse-row reuse.
    n=profile[0]
    hist=[0,1]
    for k in profile[1:]:
        nxt=[0]*(n+k+1)
        running=0
        for gap in range(n+1):
            if gap<len(hist):
                running+=hist[gap]
            nxt[gap+1]=running*comb(n-gap+k-2,k-2)
        hist=nxt
        n+=k
    return sum(hist)

def main():
    tiny=0
    for p in [(2,2),(2,3),(3,2),(3,3),(4,5),(2,2,2),(3,3,2),(2,2,2,2)]:
        a=reverse(p)
        assert explicit_closure(p)=={(i,t) for i,top in enumerate(closure(p),1) for t in range(top+1)}
        assert a['root']==forward(p)
        assert reverse(p,a['words'])==a
        assert reverse(p,a['words']-1)['status']=='REFUSED'
        tiny+=1
    a=reverse(PROFILE)
    assert a['root']==forward(PROFILE)
    dense=sum(s+1 for s in list(accumulate(PROFILE))[:-1])
    assert a['cells']==sum(t+1 for t in closure(PROFILE))
    assert reverse(PROFILE,a['words'])==a
    under=reverse(PROFILE,a['words']-1)
    assert under['status']=='REFUSED'
    fixed=reverse(PROFILE,CAP)
    assert fixed['status']=='REFUSED'
    del a['root']
    print(json.dumps({'status':'LAZY_RECURRENCE_ROOT_REJECTED_QA_ONLY','tiny_profiles':tiny,'dense_cells':dense,'root_closure':a,'fixed_cap':fixed,'one_under':under,'exact_cap_pass':True,'independent_forward_root_equal':True,'production_admission':False,'stage2_accepted':False},sort_keys=True))

if __name__=='__main__':
    main()
