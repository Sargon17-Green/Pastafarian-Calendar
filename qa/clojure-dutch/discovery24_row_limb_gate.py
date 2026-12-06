"""QA-only row materialization audit, not a production billing model.
Pinned canonical profile: run 47535165384, job 145720842719,
artifact 15939077678, source f7bdac4b655942e05a240c2f3277403f0862e675.
One logical unit per 64-bit magnitude word of each materialized row value.
This is a proposed representation-dependent lower bound, not CPU time,
physical stores, or equivalence to legacy raming. No admission is emitted.
"""
import json
from math import comb

PROFILE = (103,119,108,107,112,95,116,113,117,70,85,120,111,122,110,75,116,107,121,122,100,93,119,106,80,114,123,117,113,114,117,102,122)
CAP = 5_000_000

def audit(profile, cap=None, independent_weights=False):
    assert 2 <= len(profile) <= 47 and all(type(k) is int and 2 <= k <= 123 for k in profile)
    sums = [0]
    for k in profile:
        sums.append(sums[-1] + k)
    prev = None
    units = bits = cells = max_bits = 0
    # Conservative recurrence bound, including weight multiplication numerator.
    bound = 1
    upper_payload_bits = 0
    max_transient_bound = 1
    for i in range(len(profile)-1, 0, -1):
        k, T = profile[i], sums[i]
        bound += T+k-2 + T.bit_length()
        upper_payload_bits += (T+1)*bound
        max_transient_bound = max(max_transient_bound, bound, T+k-2+(T+k).bit_length())
    for i in range(len(profile)-1, 0, -1):
        k, T = profile[i], sums[i]
        row, w, acc = [], 1, 0
        for t in range(T+1):
            if independent_weights:
                w = comb(t+k-2,k-2)
            elif t:
                w = w*(t+k-2)//t
            acc += w*(1 if prev is None else prev[t+k-1])
            b = acc.bit_length()
            cost = (b+63)//64
            # Refuse BEFORE insertion, not before computing the temporary.
            if cap is not None and units+cost > cap:
                return dict(status='ROW_LIMB_REFUSED',i=i,t=t,before=units,cost=cost,required=units+cost,cap=cap)
            units += cost
            bits += b
            cells += 1
            max_bits = max(max_bits,b)
            row.append(acc)
        prev = row
    return dict(status='ROW_LIMB_AUDIT_ONLY',units=units,bits=bits,cells=cells,max_bits=max_bits,root_bits=prev[profile[0]-1].bit_length(),upper_payload_bits=upper_payload_bits,max_transient_bound=max_transient_bound)

def main():
    for p in [(2,2),(2,3,2),(4,5),(3,3,2)]:
        a=audit(p)
        assert a==audit(p,independent_weights=True)==audit(p,a['units'])
        assert audit(p,a['units']-1)['status']=='ROW_LIMB_REFUSED'
    a=audit(PROFILE)
    assert a==audit(PROFILE,independent_weights=True)==audit(PROFILE,a['units'])
    assert (a['cells'],a['bits'],a['units'],a['max_bits'])==(56502,363661375,5709929,17570)
    under=audit(PROFILE,a['units']-1)
    refused=audit(PROFILE,CAP)
    assert under['status']=='ROW_LIMB_REFUSED' and under['required']==a['units']
    assert refused==dict(status='ROW_LIMB_REFUSED',i=7,t=131,before=4999948,cost=213,required=5000161,cap=CAP)
    print(json.dumps(dict(project_id='PC-BRANCH-CLOJURE-DUTCH',audit=a,exact=True,one_under=under,fixed_cap=refused,small_profiles=4,independent_weight_formula=True,whole_call_proven=False,production_admission=False,stage2_accepted=False),sort_keys=True))

if __name__=='__main__':
    main()
