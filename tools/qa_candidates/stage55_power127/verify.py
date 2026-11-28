#!/usr/bin/env python3
import hashlib,json,math,pathlib,statistics,subprocess,sys
root=pathlib.Path(sys.argv[1]).resolve()
out=root/'power-output'
def load(p): return json.loads(p.read_text(encoding='utf-8'))
def git(r,*args): return subprocess.check_output(['git','-C',str(r),*args],text=True).strip()
v=load(out/'vectors.json')
m=2**127-1
assert [x['expected'] for x in v['powers']]==[str(int(x['base'])**x['exponent']) for x in v['powers']]
assert [x['expected'] for x in v['remainders']]==[str(int(x['input'])%m) for x in v['remainders']]
manifest=load(out/'manifest.json')
reports={}
for name,lock in manifest.items():
    r=load(out/name/'report.json')
    w=load(out/name/'watch.json')
    assert w['reason'] is None and w['samples']>0 and 0<w['seconds']<=10000 and 0<w['peak_sampled_matlab_tree_rss_bytes']<=3*1024**3
    assert r['powers']==[x['expected'] for x in v['powers']]
    assert r['invalid_errors']==['Pastafari:BigInt:BadExponent']*7
    assert r['legacy_results']==[v['remainders'][j%len(v['remainders'])]['expected'] for j in range(4469)]
    assert r['legacy_counts']==[4469,4469]
    assert r['targets']==[-15055673,-15055672,-15055670]
    assert len(r['gaps'])==3 and len(r['gate_route_counts'])==9 and all(x>0 for x in r['gate_route_counts'])
    assert r['cache']=={'entries':4,'hits':3,'misses':4}
    for field in ['legacy_seconds','gate_miss_seconds','gate_hit_seconds']:
        assert len(r[field])==3 and all(math.isfinite(x) and x>0 for x in r[field])
    for p,key in [('BigInt.m','bigint_blob'),('LegacyRemainderAdapter.m','legacy_blob'),('GateQuestionEngine.m','gate_blob')]:
        assert git(root/name,'hash-object','src/+pastafari/'+p)==lock[key]
    assert hashlib.sha256((root/name/'src/+pastafari/BigInt.m').read_bytes()).hexdigest()==lock['bigint_sha256']
    reports[name]=r
for r in reports.values():
    assert r['gaps']==reports['cache_control']['gaps']
    assert r['gate_route_counts']==reports['cache_control']['gate_route_counts']
assert git(root/'source','status','--porcelain')==''
pairs={}
for name in ['cache','combined']:
    a,b=reports[name+'_control'],reports[name+'_power']
    pairs[name]={'control_median':statistics.median(a['legacy_seconds']),'power_median':statistics.median(b['legacy_seconds']),'control_miss_median':statistics.median(a['gate_miss_seconds']),'power_miss_median':statistics.median(b['gate_miss_seconds'])}
    p=pairs[name]
    p['legacy_speedup']=p['control_median']/p['power_median']
    p['gate_miss_speedup']=p['control_miss_median']/p['power_miss_median']
# Require both paired legacy improvements and no >10% gate-miss regression.
eligible=all(p['legacy_speedup']>=1.05 and p['gate_miss_speedup']>=1/1.10 for p in pairs.values())
summary={'pairs':pairs,'arithmetic_and_route_checks':True,'eligible_for_review_of_new_public_pilot':eligible,'stage55_accepted':False,'production_adopted':False,'full_soak_executed':False,'public_pilot_executed':False}
(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary))
assert eligible,'Paired warm diagnostic did not establish improvement'
