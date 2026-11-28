#!/usr/bin/env python3
"""QA only: four disposable overlays; no production source modification."""
import hashlib, json, pathlib, shutil, subprocess, sys
ROOT=pathlib.Path(sys.argv[1]).resolve()
OUT=ROOT/'power-output'
SRC=ROOT/'source'
QA=ROOT/'qa'
P='src/+pastafari/BigInt.m'
G='src/+pastafari/GateQuestionEngine.m'
L='src/+pastafari/LegacyRemainderAdapter.m'
BASE='341927541dccc940bfc5e2b4073c21c647261278'
ORIG='86581532df7492a236283c5ee9410ca281e2e6f5'
MERS='aa00d1e0aa711dccceb53ff482b6a7ac7553448f'
CACHE='e266f95127e39d21633794a1aaa22a54e8e137a3'
LEGACY='bf7ec0147b9f3492d1e0db311f0f835a48775e85'
def git(r,*args):
    return subprocess.check_output(['git','-C',str(r),*args],text=True).strip()
def blob(r,p):
    return git(r,'hash-object',p)
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):
    p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
assert git(SRC,'rev-parse','HEAD')==BASE
assert git(SRC,'status','--porcelain')==''
assert blob(SRC,P)==ORIG and blob(SRC,L)==LEGACY
cache=QA/'tools/qa_candidates/stage55_gate_cache/GateQuestionEngine.m'
assert blob(QA,str(cache))==CACHE
OUT.mkdir()
n=2**127
limbs=[]
while n:
    n,r=divmod(n,10**7)
    limbs.append(r)
assert limbs==[4105728,371588,7316873,469231,4118346,1701]
needle='            base = a;\n            out = pastafari.BigInt(1);\n'
insert='''            % QA-only exact constant after historical exponent validation.
            if exponent == 127 && isscalar(a) && a.signValue == 1 && ...
                    isequal(a.limbs, 2)
                out = pastafari.BigInt.fromParts(1, ...
                    [4105728 371588 7316873 469231 4118346 1701]);
                return
            end
'''
manifest={}
for name,mers,fast in [('cache_control',False,False),('cache_power',False,True),('combined_power',True,True),('combined_control',True,False)]:
    root=ROOT/name
    shutil.copytree(SRC,root)
    dest=OUT/name
    dest.mkdir()
    if mers:
        subprocess.run([sys.executable,str(QA/'tools/qa_candidates/stage55_gate_mersenne127/apply_mersenne127.py'),str(root),str(dest/'mersenne.json')],check=True)
    assert blob(root,P)==(MERS if mers else ORIG)
    before=(root/P).read_text(encoding='utf-8')
    if fast:
        assert before.count(needle)==1
        after=before.replace(needle,insert+needle,1)
        assert after.count(insert)==1 and after.replace(insert,'',1)==before
        (root/P).write_text(after,encoding='utf-8',newline='\n')
    shutil.copyfile(cache,root/G)
    assert blob(root,G)==CACHE and blob(root,L)==LEGACY
    assert set(git(root,'diff','--name-only').splitlines())==({G,P} if mers or fast else {G})
    manifest[name]={'bigint_blob':blob(root,P),'bigint_sha256':sha(root/P),'legacy_blob':blob(root,L),'gate_blob':blob(root,G),'fast':fast,'mersenne':mers}
    dump(dest/'lock.json',manifest[name])
assert git(SRC,'status','--porcelain')==''
dump(OUT/'manifest.json',manifest)
powers=[{'base':str(b),'exponent':e,'expected':str(b**e)} for b in [-2,0,1,2,3] for e in [0,1,126,127,128]]
m=2**127-1
values=[0,1,-1,m-1,m,m+1,-m,-m-1,2**128-1,-2**128,10**80+17,-10**80-17]
dump(OUT/'vectors.json',{'powers':powers,'remainders':[{'input':str(v),'expected':str(v%m)} for v in values]})
print('POWER127_QA_OVERLAYS_PREPARED_ONLY')
