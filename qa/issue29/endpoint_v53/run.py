import hashlib,json,os,re,resource,signal,stat,subprocess,time,uuid,shutil
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'endpoint_v42'))
from wire_host import Request,validate,sha,require
P=Path(__file__).resolve().parent
ROOT=P.parents[2]
E=P/'evidence'
A=P/'v40-archive'
BASE='51e395fcbce0a7a6574981dca1bafe393ead012e'
PARENT='0751179fc754c6c2a1f4b9f93a2042a0477c125a'
SRC='20418df70252cf9ebaec67733025406bb1231064'
BH='e1eebcc31cd081907d269c72fa7472fcc25b33a9fe4ac925dad182a41c17434d'
def git(*a):return subprocess.check_output(['git','-C',str(ROOT),*a],text=True).strip()
def digest(p):return sha(p.read_bytes())
def save(p,x):
    tmp=p.with_suffix('.tmp')
    with tmp.open('x',encoding='utf-8') as f:
        json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
def manifest(d):
    f=d/'SHA256SUMS.txt'
    require(digest(f)=='8ba785d2aa3cc564efd38b730acad4b975c075d35ff1ca69da6ce5533656eb3d','artifact manifest pin')
    rows={}
    for line in f.read_text().splitlines():
        h,n=line.split('  ',1);n=n.removeprefix('./')
        require(n not in rows and '/' not in n and n not in ('.','..'),'unsafe manifest')
        rows[n]=h
    require(len(rows)==30 and set(rows)=={x.name for x in d.iterdir()}-{'SHA256SUMS.txt'},'archive membership')
    for n,h in rows.items():
        q=d/n;require(q.is_file() and not q.is_symlink() and digest(q)==h,'artifact bytes '+n)
def libraries():
    require(digest(A/'runtime-library.sha256')=='7b9706af8551a9e358c6b45c0dc0a029721a94766b5439b7a16c331d22eb19cf','runtime manifest')
    for line in (A/'runtime-library.sha256').read_text().splitlines():
        h,n=line.split('  ',1);require(digest(Path(n))==h,'runtime drift '+n)
def catalog(path):
    groups=re.findall(r'\b(?:Cutlets|Months)\s*:\s*constant\s+\w+\s*:=\s*\((.*?)\);',path.read_text(encoding='utf-8'),re.S)
    a=[{int(i):s for i,s in re.findall(r'(\d+)\s*=>\s*To_Unbounded_Wide_Wide_String\s*\("([^"]+)"\)',g)} for g in groups]
    require(len(a)==2 and set(a[0])==set(range(1,18)) and set(a[1])==set(range(1,48)),'catalog')
    return a
def limits():
    for k,v in [(resource.RLIMIT_AS,1073741824),(resource.RLIMIT_CPU,170),(resource.RLIMIT_FSIZE,2097152)]:
        resource.setrlimit(k,(v,v))
def preflight():
    require(os.getenv('GITHUB_ACTIONS')=='true' and os.getenv('GITHUB_RUN_ATTEMPT')=='1' and os.getenv('GITHUB_EVENT_NAME')=='push','one push')
    require(os.getenv('GITHUB_REF')=='refs/heads/qa/issue29-ada-endpoint-v53-single-witness-20261210','branch')
    require(git('rev-parse','HEAD')==os.getenv('GITHUB_SHA') and git('rev-parse','HEAD^')==PARENT,'head')
    require(git('rev-parse','HEAD:src')=='50c200657d1c8f150c7a4a6c3ddcfae7a9291c47','source')
    require(git('rev-parse','HEAD:tests')=='b52ccf85d53af2a2e376e6359f16da2074b0d9d8','tests')
    require(git('diff','--name-only',PARENT,'HEAD').splitlines()==['.github/workflows/issue29-endpoint-v53-single-witness.yml','qa/issue29/endpoint_v53/run.py','qa/issue29/endpoint_v53/scope.json'],'QA only')
    require(git('hash-object',str(P/'scope.json'))=='dd7b51cfd6a355affbf095583bd77b4aa090a35d','approved scope')
    require(digest(P.parent/'endpoint_v42'/'wire_host.py')=='a1f7d8910b1ffc59475c57867b8972549ae439d592ce0813eb23eac248c900a6','accepted validator')
    manifest(A)
    require(digest(A/'v40_adapter')==BH and (A/'head.txt').read_text().strip()==BASE and (A/'source-tree.txt').read_text().strip()=='50c200657d1c8f150c7a4a6c3ddcfae7a9291c47','archived binary identity')
    libraries()
    c,m=catalog(ROOT/'tests/stage01_catalog_fixtures.ads')
    require([c,m]==catalog(ROOT/'src/source_language_catalog.adb'),'catalog agreement')
    q=json.loads((P/'scope.json').read_bytes())
    rows=q['cases'];require(q['source_commit']==SRC and q['adapter_qa_commit']==BASE and q['linux_binary_sha256']==BH and q['max_new_F_calls']==1 and len(rows)==1 and rows[0]['c']==rows[0]['t']==-15055671 and rows[0]['expected']==[5000,10,503,20,56],'scope')
    for x in rows:
        raw=P.parent/'endpoint_v38'/'reference'/x['reference_member']
        require(digest(raw)==x['reference_raw_sha256'],'reference hash')
        if x['reference_archive']=='V101-native.zip':
            a=json.loads(raw.read_bytes());d=a['native_date_ids']
            got=[int(a['calculation_day']),int(a['target_day']),int(d['year_number']),d['cutlet_name_index'],d['day_in_cutlet'],d['month_name_index'],d['day_in_month']]
        else:
            b=raw.read_bytes();require(b.startswith(b'ISSUE29_V193 '),'reference prefix');got=list(map(int,b.split()[1:]))
        require(got==[x['c'],x['t'],*x['expected']] and x['expected_names']==[c[x['expected'][1]],m[x['expected'][3]]],'reference')
    return rows,c,m
def main():
    rows,c,m=preflight()
    require(not (E/'verdict.json').exists(),'already started')
    for name in ('scope.json','run.py'):shutil.copy2(P/name,E/name)
    shutil.copy2(P.parent/'endpoint_v42'/'wire_host.py',E/'wire_host.py')
    shutil.copytree(P.parent/'endpoint_v38'/'reference',E/'reference')
    shutil.copy2(ROOT/'tests/stage01_catalog_fixtures.ads',E/'catalog-fixture.ads')
    shutil.copy2(ROOT/'src/source_language_catalog.adb',E/'catalog.adb')
    shutil.copytree(A,E/'archived-v40')
    b=E/'archived-v40'/'v40_adapter';b.chmod(0o500)
    v={'status':'INCOMPLETE','evidence_class':'VERSIONED_ORIGINAL_SOURCE_ADAPTER_NATIVE','head':git('rev-parse','HEAD'),'source_commit':SRC,'binary_sha256':BH,'authorization':'7579061356','attempted':0,'matched':0,'annual_credit':0,'cases':[]}
    save(E/'verdict.json',v)
    seen=set()
    try:
        for i,x in enumerate(rows,1):
            require(v['matched']==i-1,'first failure halt')
            libraries();require(digest(b)==BH,'binary drift')
            rid=f"{os.environ['GITHUB_RUN_ID']}-case-{i:02}-{uuid.uuid4().hex}"
            d=E/rid;d.mkdir(mode=0o700,exist_ok=False)
            require(not list(d.iterdir()) and d.stat().st_uid==os.getuid(),'fresh directory')
            req=Request(rid,x['c'],x['t'],SRC,BH,tuple(x['expected']))
            save(d/'request.json',{'request_id':rid,'c':req.c,'t':req.t,'expected':req.expected,'source_commit':SRC,'binary_sha256':BH,'reference_raw_sha256':x['reference_raw_sha256']})
            v['attempted']+=1;v['cases'].append({'request_id':rid,'state':'STARTED','c':req.c,'t':req.t});save(E/'verdict.json',v)
            env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','LC_ALL':'C.UTF-8','HOME':str(d)}
            cmd=['/usr/bin/time','-v','-o',str(d/'time.txt'),str(b),str(req.c),str(req.t)]
            start=time.monotonic();timeout=False
            with (d/'stdout').open('xb') as out,(d/'stderr').open('xb') as err:
                proc=subprocess.Popen(cmd,cwd=d,env=env,stdout=out,stderr=err,start_new_session=True,preexec_fn=limits)
                save(d/'process.json',{'supervisor_pid':os.getpid(),'time_wrapper_pid':proc.pid,'command':cmd,'cwd':str(d),'start_monotonic':start})
                try:code=proc.wait(timeout=175)
                except subprocess.TimeoutExpired:
                    timeout=True
                    try:os.killpg(proc.pid,signal.SIGTERM)
                    except ProcessLookupError:pass
                    try:proc.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        try:os.killpg(proc.pid,signal.SIGKILL)
                        except ProcessLookupError:pass
                        proc.wait()
                    code=124
                finally:
                    if proc.poll() is None:
                        os.killpg(proc.pid,signal.SIGKILL);proc.wait()
            wall=time.monotonic()-start
            rawp=d/'wire.raw'
            raw=None
            if rawp.is_file() and not rawp.is_symlink() and rawp.stat().st_size<=2097152:raw=rawp.read_bytes()
            out=(d/'stdout').read_bytes();err=(d/'stderr').read_bytes()
            rec={'request_id':rid,'source_commit':SRC,'binary_sha256':digest(b),'exit':code,'timeout':timeout,'fresh_exclusive_directory':True,'stdout_sha256':sha(out),'stderr_sha256':sha(err),'raw_sha256':sha(raw) if raw is not None else None,'wall':wall,'wrapper_pid':proc.pid,'limits':{'AS':1073741824,'CPU':170,'FSIZE':2097152,'wall':175}}
            save(d/'receipt.json',rec)
            require(rec['binary_sha256']==BH,'post-execution binary drift');libraries()
            vals=validate(req,rec,raw,out,err,c,m,seen)
            v['cases'][-1].update(state='MATCH',actual=list(vals),receipt=rec)
            v['matched']+=1;save(E/'verdict.json',v)
        v['status']='PASS_SINGLE_ORIGINAL_WITNESS_NOT_YEAR'
    except BaseException as e:
        v['status']='FAIL_STOP_FIRST';v['error']=repr(e)
        if v['cases'] and v['cases'][-1]['state']=='STARTED':v['cases'][-1]['state']='FAILED'
        raise
    finally:save(E/'verdict.json',v)
if __name__=='__main__':main()
