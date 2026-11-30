#!/usr/bin/env python3
"""QA only: reversible interposition, source locks and independent integer oracle."""
import hashlib, json, pathlib, shutil, subprocess, sys, math, statistics
root=pathlib.Path(sys.argv[2]).resolve()
source=root/'source'
qa=root/'qa'
out=root/'tablet-output'
P='src/+pastafari/BigInt.m'
H='src/+pastafari/GreatNumberTabletPatch.m'
G='src/+pastafari/GateQuestionEngine.m'
L='src/+pastafari/LegacyRemainderAdapter.m'
BASE='341927541dccc940bfc5e2b4073c21c647261278'
def git(*args): return subprocess.check_output(['git','-C',str(source),*args],text=True).strip()
def blob(p):
    data=p.read_bytes()
    return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,o): p.write_text(json.dumps(o,indent=2)+'\n',encoding='utf-8')
def read(p): return json.loads(p.read_text(encoding='utf-8'))
def inventory(p): return {str(x.relative_to(p)):sha(x) for x in sorted((p/'src').rglob('*')) if x.is_file()}
needle='            base = a;\n            out = pastafari.BigInt(1);\n'
insert='''            % Post55 QA: indirect Tablet V interposition; retain old method below.
            if exponent == 127 && isscalar(a) && a.signValue == 1 && ...
                    isequal(a.limbs, 2)
                out = pastafari.GreatNumberTabletPatch.readPower();
                return
            end
'''
m=2**127-1
vectors={'powers':[{'base':str(b),'exponent':e,'expected':str(b**e)} for b in [-2,0,1,2,3] for e in [0,1,126,127,128]],
         'remainders':[{'input':str(v),'raw':str(v%m),'save':str(v%m or m)} for v in [0,1,-1,m-1,m,m+1,-m,-m-1,2**128-1,-2**128,10**80+17,-10**80-17]]}
def prepare():
    assert git('rev-parse','HEAD')==BASE and git('status','--porcelain')==''
    assert blob(source/P)=='86581532df7492a236283c5ee9410ca281e2e6f5'
    assert blob(source/G)=='4b774c90f9a2fcdccaa2baac3ef80b0e8e99489e'
    assert blob(source/L)=='bf7ec0147b9f3492d1e0db311f0f835a48775e85'
    out.mkdir()
    base=inventory(source)
    assert len(base)==125 and all(p.endswith('.m') for p in base)
    for variant in ['baseline','candidate']:
        d=root/variant; d.mkdir()
        shutil.copytree(source/'src',d/'src')
        (out/variant).mkdir()
    f=root/'candidate'/P
    before=f.read_text(encoding='utf-8')
    assert before.count(needle)==1
    after=before.replace(needle,insert+needle,1)
    assert after.replace(insert,'',1)==before
    f.write_text(after,encoding='utf-8',newline='\n')
    shutil.copyfile(qa/'tools/qa_candidates/post55_scroll_tablet/GreatNumberTabletPatch.m',root/'candidate'/H)
    candidate=inventory(root/'candidate')
    assert set(candidate)-set(base)=={H} and set(base)-set(candidate)==set()
    assert {p for p in base if base[p]!=candidate[p]}=={P}
    assert inventory(root/'baseline')==base and inventory(source)==base
    dump(out/'manifest.json',{'source':BASE,'baseline':base,'candidate':candidate})
    dump(out/'vectors.json',vectors)
    print('TABLET_OVERLAY_PREPARED_ONLY')
def verify():
    manifest=read(out/'manifest.json')
    assert manifest['source']==BASE and inventory(source)==manifest['baseline']
    assert read(out/'vectors.json')==vectors
    reports={}
    for variant in ['baseline','candidate']:
        d=out/variant
        assert inventory(root/variant)==manifest[variant]
        r=read(d/'report.json'); w=read(d/'watch.json')
        assert w['reason'] is None and w['samples']>0 and 0<w['peak_sampled_matlab_tree_rss_bytes']<=3*1024**3 and 0<w['seconds']<=10000
        assert r['powers']==[v['expected'] for v in vectors['powers']]
        assert r['raw']==[v['raw'] for v in vectors['remainders']]
        assert r['saved']==[v['save'] for v in vectors['remainders']]
        assert r['invalid_errors']==['Pastafari:BigInt:BadExponent']*7
        assert r['targets']==[-15055672,-15055670,-15055672,-15055670]
        assert r['gate_route_counts']==[4]*9
        assert r['gaps'][0]==r['gaps'][2] and r['gaps'][1]==r['gaps'][3]
        assert all(42<=int(g)<=963 for g in r['gaps'])
        assert all(math.isfinite(x) and x>0 for x in r['timing_seconds']) and len(r['timing_seconds'])==3
        assert r['save_scar_checks']==len(vectors['remainders'])
        assert r['tablet_calls']==(1 if variant=='candidate' else 0)
        reports[variant]=r
    a,b=reports['baseline'],reports['candidate']
    assert a['gaps']==b['gaps']
    speedup=statistics.median(a['timing_seconds'])/statistics.median(b['timing_seconds'])
    result={'arithmetic_and_scars_pass':True,'gate_reexecution_pass':True,'legacy_speedup':speedup,'eligible_for_further_review':speedup>=1.05,'production_adopted':False,'public_pilot_executed':False}
    dump(out/'summary.json',result)
    print(json.dumps(result))
    assert result['eligible_for_further_review'], 'No measured >=5% gain; do not adopt'
if __name__=='__main__':
    {'prepare':prepare,'verify':verify}[sys.argv[1]]()
