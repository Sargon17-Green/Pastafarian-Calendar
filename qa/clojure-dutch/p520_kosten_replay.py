import hashlib,json,re,zipfile,sys
from collections import Counter
from pathlib import Path
p=Path(sys.argv[1]); raw=p.read_bytes(); h=lambda b:hashlib.sha256(b).hexdigest()
assert h(raw)=='d20f9b49ab6f1b109a3fbd938a183dacdb54eaaf21a0abeb67d78e5f9f105e7d'
with zipfile.ZipFile(p) as z:
 assert z.testzip() is None and len(z.namelist())==3
 d=json.loads(z.read('discovery24_canonical_dp_input.json')); o=z.read('discovery24_p520_v2_oracle.edn').decode()
 assert h(z.read('discovery24_canonical_dp_input.json'))=='3c23ca964deaf3986f4a00fae711c3cb1281800902456bb132ebc700ad81259a'
 assert h(z.read('discovery24_p520_v2_oracle.edn'))=='b34fba84efcd44e5597309cb4ff32f01b0d623142170e2e9eed77df592deab47'
assert d['project_id']=='PC-BRANCH-CLOJURE-DUTCH' and d['source_sha']=='1c9fefa38e6c7cd8dc796fc9d5aadf22d320b59a'
profile=d['profile']; assert len(profile)==33 and sum(profile)==3569
assert h(','.join(map(str,profile)).encode())=='98310189ef3a442f6bfb35a632a736efbf5e5d4ba3ff78572740428238b5f9ff'
assert h(str(d['weaving_rank']).encode())=='a5ee76ac92a58289a3c518c7939ff0e50846db4260718778552b34e7f942fcd4'
prefix=list(map(int,re.findall(r'(\d+)N',re.search(r':minus-one\s+\{.*?:prefix\s+\[([^]]+)\]',o,re.S)[1])))
digest=lambda seq:h(','.join(map(str,seq)).encode())
assert len(prefix)==519 and digest(prefix)=='59fee843ef4586aa8401f06e0a762bbcddea15592f04fe6c417fc0f4341c5fc7'
prefix.append(10); assert digest(prefix)=='65c683810ee69f740e38334bbc67969d4ac429bc7d7943646a2a02aa14d8ae0b' and prefix.count(10)==18
counts=profile.copy(); opened=closed=0; A=B=0; aN=bN=0; costs=[]; first=None
for t,k in enumerate(prefix,1):
 i=k-1; assert 0<=i<min(len(counts),opened+1) and counts[i]>0 and (counts[i]!=1 or i==closed)
 if t>1:
  R=sum(counts); U=len(counts)-opened; active=any(counts[j]>0 and (counts[j]!=1 or j==closed) for j in range(opened))
  a=(1+U*R) if active else 0; b=(1+(U-1)*R) if k==opened+1 else 0
  for group,fee in [('ACTIVE',a),('NEW',b)]:
   if fee and first is None and A+B+fee>5000000: first=(t,group,A+B,fee,A+B+fee)
   if group=='ACTIVE':A+=fee;aN+=bool(fee)
   else:B+=fee;bN+=bool(fee)
  costs.append((t,k,opened,R,a,b,A+B))
 counts[i]-=1;opened=max(opened,k);closed+=int(counts[i]==0)
assert (A+B,aN,bN)==(5218257,519,32) and first==(82,'ACTIVE',4995675,6977,5002652)
print(json.dumps({'active_cost':A,'new_cost':B,'active_groups':aN,'new_groups':bN,'total':A+B,'first_refusal':first,'last_open_position':next(t for t,k,*_ in costs if k==33),'remaining_margin_if_new_derived':5000000-A,'new_group_charges_first_three':[v for v in costs if v[5]][:3],'prefix_sha256':digest(prefix),'after_p82_cost':sum(v[4]+v[5] for v in costs if v[0]>82),'new_groups_after_p82':sum(v[5] for v in costs if v[0]>82)},indent=2))
