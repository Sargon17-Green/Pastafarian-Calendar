#!/usr/bin/env python3
"""Owner-approved QA-only PATCH24 interposition. Never edits checkout source."""
import hashlib, json, pathlib, shutil, subprocess, sys
ROOT=pathlib.Path(sys.argv[2]).resolve()
SOURCE=ROOT/'source'
OUT=ROOT/'tablet-output'
BASE='341927541dccc940bfc5e2b4073c21c647261278'
WRAP='src/+pastafari/MonthWeavingDPPatchWrapper.m'
LOCKS={WRAP:'add7a46e3b1320f8dd076a8cd144564e6394af15',
'src/+pastafari/WholeMonthWeavingFamily.m':'4aa94c632399fc73208adb1d9ef4c2a6d3927a0b',
'src/+pastafari/WholeMonthWeavingFamilyPolynomial.m':'d365ef6a03f2fccc8f42da3cd866abd66345bbde',
'src/+pastafari/unrankGeneralWeaveSuffixChunkAdjoint.m':'1302f173b77c31cd7cc886989c0155943747525f'}
def git(*args): return subprocess.check_output(['git','-C',str(SOURCE),*args],text=True).strip()
def blob(data): return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
def inventory(root): return {str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((root/'src').rglob('*')) if p.is_file()}
def overlay(before):
    a=b'family = pastafari.WholeMonthWeavingFamily(monthLengths);'
    b=b'family = pastafari.WholeMonthWeavingFamilyPolynomial(monthLengths);'
    c=b'            correct = family.itemAt1(rank);'
    d=br'''            qaTimer = tic;
            correct = family.itemAt1(rank);
            family.verifyWord(correct);
            if strcmp(getenv('PASTAFARI_STAGE54_DIAGNOSTICS'),'1')
                qaRoute = 'adjoint';
                if rank <= pastafari.BigInt(128) || familyCount-rank < pastafari.BigInt(128)
                    qaRoute = 'edge';
                end
                fprintf('QA_PATCH24_POLYNOMIAL_COMPLETE POSITION=%d/%d SECONDS=%.3f ROUTE=%s\n', ...
                    numel(correct),sum(monthLengths),toc(qaTimer),qaRoute);
            end'''
    assert before.count(a)==before.count(c)==1
    after=before.replace(a,b,1).replace(c,d,1)
    assert after.replace(d,c,1).replace(b,a,1)==before
    return after
def source_check():
    assert git('rev-parse','HEAD')==BASE and git('status','--porcelain')==''
    for p,h in LOCKS.items(): assert blob((SOURCE/p).read_bytes())==h,p
    base=inventory(SOURCE)
    assert len(base)==125 and all(p.endswith('.m') for p in base)
    return base
def prepare():
    base=source_check()
    OUT.mkdir()
    for name in ('baseline','candidate'):
        shutil.copytree(SOURCE/'src',ROOT/name/'src')
        (OUT/name).mkdir()
    (ROOT/'candidate'/WRAP).write_bytes(overlay((SOURCE/WRAP).read_bytes()))
    candidate=inventory(ROOT/'candidate')
    assert set(candidate)==set(base) and {p for p in base if base[p]!=candidate[p]}=={WRAP}
    assert inventory(ROOT/'baseline')==base and source_check()==base
    (OUT/'manifest.json').write_text(json.dumps({'source':BASE,'baseline':base,'candidate':candidate,'overlay':'PATCH24_POLYNOMIAL_ONLY','locks':LOCKS},indent=2)+'\n')
    print('PATCH24_QA_OVERLAY_PREPARED_ONLY')
def verify():
    base=source_check()
    m=json.loads((OUT/'manifest.json').read_text())
    assert m['source']==BASE and m['baseline']==base and m['locks']==LOCKS
    assert inventory(ROOT/'baseline')==base and inventory(ROOT/'candidate')==m['candidate']
    assert set(m['candidate'])==set(base) and {p for p in base if base[p]!=m['candidate'][p]}=={WRAP}
    assert (ROOT/'candidate'/WRAP).read_bytes()==overlay((SOURCE/WRAP).read_bytes())
    print('PATCH24_QA_OVERLAY_LOCKS_VERIFIED')
if __name__=='__main__': {'prepare':prepare,'verify':verify}[sys.argv[1]]()
