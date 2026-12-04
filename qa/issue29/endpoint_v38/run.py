import hashlib,json,os,re,resource,signal,subprocess,sys,time,shutil
from pathlib import Path
P=Path(__file__).resolve().parent
ROOT=P.parents[2]
E=P/'evidence'
O=ROOT
PANEL=P/'panel.json'
BASE='20418df70252cf9ebaec67733025406bb1231064'
BRANCH='qa/issue29-ada-endpoint-v38-original-source-20261204'
def need(x,m):
    if not x: raise RuntimeError(m)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def git(*a): return subprocess.check_output(['git','-C',str(ROOT),*a],text=True).strip()
def write(n,x):
    f=E/n
    tmp=f.with_suffix('.tmp')
    tmp.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    os.replace(tmp,f)
def panel():
    need(sha(PANEL)=='5d1d7423be85d94a7460316498aeed1d037bd35245907690b305907df2d5a1fe','frozen panel')
    s=P/'scope.json'
    need(sha(s)=='1bcc589b958820d46f7677f2c6a21a9c832790ec086ef0136c872ba3ea7ede6a','approved scope')
    q=json.loads(s.read_text())
    need(q['source_commit']==BASE and q['max_new_F_calls']==4,'scope')
    rows=q['cases']; p=json.loads(PANEL.read_text())
    need(len(rows)==4 and [{k:v for k,v in x.items() if k not in ('reason','expected_names')} for x in rows]==[p['cases'][i] for i in (0,2,3,4)],'ordered panel')
    for x in rows:
        raw=P/'reference'/x['reference_member']
        need(sha(raw)==x['reference_raw_sha256'],'raw reference hash')
        if x['reference_archive']=='V101-native.zip':
            v=json.loads(raw.read_bytes()); d=v['native_date_ids']
            got=[int(v['calculation_day']),int(v['target_day']),int(d['year_number']),d['cutlet_name_index'],d['day_in_cutlet'],d['month_name_index'],d['day_in_month']]
        else:
            b=raw.read_bytes()
            need(b.startswith(b'ISSUE29_V193 '),'reference prefix')
            got=list(map(int,b.split()[1:]))
        need(got==[x['c'],x['t'],*x['expected']],'reference values')
    return rows
def names():
    def parse(p):
        s=p.read_text(encoding='utf-8')
        groups=re.findall(r'\b(?:Cutlets|Months)\s*:\s*constant\s+\w+\s*:=\s*\((.*?)\);',s,re.S)
        need(len(groups)==2,'catalog blocks')
        out=[{int(i):n for i,n in re.findall(r'(\d+)\s*=>\s*To_Unbounded_Wide_Wide_String\s*\("([^"]+)"\)',g)} for g in groups]
        need(set(out[0])==set(range(1,18)) and set(out[1])==set(range(1,48)),'catalog indices')
        return out
    a=parse(ROOT/'src/source_language_catalog.adb')
    b=parse(ROOT/'tests/stage01_catalog_fixtures.ads')
    need(a==b,'catalog mismatch')
    return a
def preflight():
    E.mkdir(exist_ok=False)
    need(os.getenv('GITHUB_ACTIONS')=='true' and os.getenv('GITHUB_RUN_ATTEMPT')=='1' and os.getenv('GITHUB_EVENT_NAME')=='push','one push')
    need(os.getenv('GITHUB_REF')=='refs/heads/'+BRANCH and git('rev-parse','HEAD')==os.getenv('GITHUB_SHA'),'ref')
    need(git('rev-parse','HEAD^')==BASE,'exact admitted parent')
    need(git('rev-parse','HEAD:src')=='50c200657d1c8f150c7a4a6c3ddcfae7a9291c47','exact admitted source')
    need(git('rev-parse','HEAD:tests')=='b52ccf85d53af2a2e376e6359f16da2074b0d9d8','tests pin')
    need(git('rev-parse','HEAD:pastafari_calendar.gpr')=='eb8ac4b64f8f1fddb22087a51c5f4ccd508684d7','GPR pin')
    need(sha(P/'v38_observer.adb')=='51f15fcd74c828973dd33bfe3561db080f499ed010a74a2ec3fcd239d63dc7e6','observer pin')
    allowed={str(x.relative_to(ROOT)) for x in P.rglob('*') if x.is_file() and E not in x.parents}
    allowed.add('.github/workflows/issue29-endpoint-v38-original-source.yml')
    need(set(git('diff','--name-only',BASE,'HEAD').splitlines())==allowed,'only QA additions')
    for path,h in {'src/source_language_catalog.ads':'d01c19f3b623951880924789e462762d888d246e','src/source_language_catalog.adb':'490eb22c4d212710cb2b253e6336f6656d466fc0','tests/stage01_catalog_fixtures.ads':'e4a6a535408cf80bb59c44ec1255291257340509'}.items():
        need(git('hash-object',path)==h,'catalog pin '+path)
    cut,mon=names()
    for x in panel(): need(x['expected_names']==[cut[x['expected'][1]],mon[x['expected'][3]]],'scope names')
    for f in (PANEL,P/'scope.json',P/'v38_observer.adb'): shutil.copy2(f,E/f.name)
    shutil.copytree(P/'reference',E/'reference')
    shutil.copy2(ROOT/'src/source_language_catalog.adb',E/'catalog.adb')
    shutil.copy2(ROOT/'tests/stage01_catalog_fixtures.ads',E/'catalog-fixture.ads')
    shutil.copy2(ROOT/'src/normative_oracle.adb',E/'normative_oracle.adb')
    # Separate project: same switches and original source, no edits to tracked source or GPR.
    gpr=(ROOT/'pastafari_calendar.gpr').read_text()
    need(gpr.count('stage01_tests.adb')==1,'main anchor')
    need(gpr.count('"src", "tests"')==1,'source dirs anchor')
    gpr=gpr.replace('stage01_tests.adb','v38_observer.adb').replace('"src", "tests"','"../../..'+ '/src", "../../../tests", "."')
    (P/'v38.gpr').write_text(gpr)
    shutil.copy2(P/'v38.gpr',E/'v38.gpr')
    write('preflight.json',{'source_commit':BASE,'head':git('rev-parse','HEAD'),'source_tree':git('rev-parse','HEAD:src'),'overlay':False,'F_calls':0,'authorization':'https://github.com/Sargon17-Green/Pastafarian-Calendar/issues/29#issuecomment-7421325469'})
def limits():
    for k,v in [(resource.RLIMIT_AS,1073741824),(resource.RLIMIT_CPU,170),(resource.RLIMIT_FSIZE,2097152)]:
        resource.setrlimit(k,(v,v))
def invoke(tag,args,budget=175):
    b=E/'v38_observer'
    env=dict(os.environ)
    env.pop('PC_STAGE13_DIAGNOSTIC',None)
    start=time.monotonic()
    work=E/(tag+'-raw')
    work.mkdir(exist_ok=False)
    with (E/(tag+'.stdout')).open('xb') as out,(E/(tag+'.stderr')).open('xb') as err:
        p=subprocess.Popen(['/usr/bin/time','-v','-o',str(E/(tag+'.time')),str(b),*map(str,args)],stdout=out,stderr=err,start_new_session=True,preexec_fn=limits,env=env,cwd=work)
        timeout=False
        try: code=p.wait(timeout=budget)
        except subprocess.TimeoutExpired:
            timeout=True
            try: os.killpg(p.pid,signal.SIGTERM)
            except ProcessLookupError: pass
            try: p.wait(timeout=5)
            except subprocess.TimeoutExpired:
                try: os.killpg(p.pid,signal.SIGKILL)
                except ProcessLookupError: pass
                p.wait()
            code=124
    receipt={'exit':code,'timeout':timeout,'wall':time.monotonic()-start,'stdout_sha256':sha(E/(tag+'.stdout')),'stderr_sha256':sha(E/(tag+'.stderr')),'binary_sha256':sha(b)}
    raw=work/'names.raw'
    receipt['names_sha256']=sha(raw) if raw.is_file() else None
    write(tag+'.json',receipt)
    return receipt,(E/(tag+'.stdout')).read_bytes(),(E/(tag+'.stderr')).read_bytes(),raw.read_bytes() if raw.is_file() else None
def parse(raw,name_bytes,c,t,expected,cutlets,months):
    lines=raw.decode('utf-8',errors='strict').splitlines()
    need(len(lines)==1 and re.fullmatch(r'V38(?: +-?[0-9]+){7}',lines[0]),'malformed output')
    x,y,*fields=map(int,lines[0].split()[1:])
    need((x,y)==(c,t),'input echo mismatch')
    need(fields==expected,'first numerical mismatch: '+repr({'expected':expected,'actual':fields}))
    need(name_bytes==('CUTLET='+cutlets[fields[1]]+'\nMONTH='+months[fields[3]]+'\n').encode('utf-8'),'raw name mismatch')
    return fields
def run():
    cases=panel(); cutlets,months=names()
    b=E/'v38_observer'
    h=sha(b)
    need(not (E/'verdict.json').exists(),'already started')
    v={'status':'INCOMPLETE','evidence_class':'VERSIONED_ORIGINAL_SOURCE_F_NATIVE','head':git('rev-parse','HEAD'),'binary_sha256':h,'annual_credit':0,'historical_F_calls':0,'V29_foundation_attempted':1,'V29_foundation_name_failure':True,'prior_V31_full_matches':6,'attempted':0,'matched':0,'cases':[]}
    write('verdict.json',v)
    try:
        # Reject every V31 pair and an out-of-scope swapped pair before F.
        for j,args in enumerate([(x['c'],x['t']) for x in json.loads(PANEL.read_text())['cases'] if (x['c'],x['t']) not in {(q['c'],q['t']) for q in cases}]+[(cases[1]['t'],cases[1]['c']),(cases[3]['t'],cases[3]['c'])],1):
            r,out,err,raw=invoke('reject-%02d'%j,args,10)
            need(r['exit']==1 and not r['timeout'] and out==b'REJECTED\n' and not err and raw is None,'whitelist control')
        for j,row in enumerate(cases,1):
            need(j==1 or (v['matched']==j-1 and v['cases'][0]['state']=='MATCH'),'foundation/previous case gate')
            need(sha(b)==h,'binary drift')
            c,t=row['c'],row['t']; tag='case-%02d'%j
            v['attempted']+=1
            v['cases'].append({'c':c,'t':t,'expected':row['expected'],'state':'STARTED'})
            write('verdict.json',v)
            r,out,err,raw=invoke(tag,(c,t))
            v['cases'][-1]['receipt']=r
            need(r['exit']==0 and not r['timeout'] and not err,'process failure '+tag)
            fields=parse(out,raw,c,t,row['expected'],cutlets,months)
            v['cases'][-1].update(state='MATCH',actual=fields)
            v['matched']+=1
            write('verdict.json',v)
        v['status']='PASS_FOUR_VERSIONED_ORIGINAL_SOURCE_F_NOT_YEAR'
    except BaseException as ex:
        v['status']='FAIL_STOP_FIRST';v['error']=str(ex)
        if v['cases'] and v['cases'][-1]['state']=='STARTED': v['cases'][-1]['state']='FAILED'
        raise
    finally: write('verdict.json',v)
if __name__=='__main__':
    if sys.argv[1:]==['preflight']: preflight()
    elif sys.argv[1:]==['run']: run()
    else: raise SystemExit('invalid mode')
