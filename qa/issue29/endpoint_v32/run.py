import hashlib,json,os,re,resource,signal,subprocess,sys,time,shutil
from pathlib import Path
P=Path(__file__).resolve().parent
ROOT=P.parents[2]
V=P.parent/'endpoint_v27'
E=P/'evidence'
O=V/'overlay'
PANEL=P.parent/'endpoint_v29'/'panel.json'
BASE='ed32f6aa05809d82e279eb163156dc02b42556e5'
BRANCH='qa/issue29-ada-endpoint-v32-four-20261204'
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
    need(sha(PANEL)=='5d1d7423be85d94a7460316498aeed1d037bd35245907690b305907df2d5a1fe','V28 frozen panel hash')
    p=json.loads(PANEL.read_text())
    cases=[x for x in p['cases'] if x['phase']==1]
    need(len(cases)==7 and len({(x['c'],x['t']) for x in cases})==7,'phase1 exact scope')
    need((cases[0]['c'],cases[0]['t'])==(-15055671,-15055671),'foundation order')
    scope=P/'scope.json'
    need(sha(scope)=='2e6b16b98be9b56ffc191db99f99c42b60b864dc66277e70fb633584b62f7fbb','exact approved V32 scope')
    s=json.loads(scope.read_text())
    selected=[cases[0]]+[x for x in p['cases'] if x['phase']==2]
    need(len(selected)==4 and len({(x['c'],x['t']) for x in selected})==4,'four unique')
    need([{k:v for k,v in x.items() if k!='purpose'} for x in s['sequence']]==selected,'scope versus panel')
    need(s['proposed_additional_calls_max']==4 and s['source_v31']==BASE,'scope ceiling and base')
    return selected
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
    need(os.getenv('GITHUB_ACTIONS')=='true' and os.getenv('GITHUB_RUN_ATTEMPT')=='1' and os.getenv('GITHUB_EVENT_NAME')=='push','one push attempt')
    need(os.getenv('GITHUB_REF')=='refs/heads/'+BRANCH and git('rev-parse','HEAD')==os.getenv('GITHUB_SHA'),'ref')
    need(git('rev-parse','HEAD^')==BASE,'parent')
    need(git('rev-parse','HEAD:src')=='60a1b7e10553d6bbe5113c7cdaceac57f9a1a505','source tree')
    allowed={'qa/issue29/endpoint_v32/'+x for x in ['v32_observer.adb','run.py','scope.json']}
    allowed.add('.github/workflows/issue29-endpoint-v32-four.yml')
    need(set(git('diff','--name-only',BASE,'HEAD').splitlines())==allowed,'scope')
    for path,h in {
      'qa/issue29/endpoint_v27/prepare_overlay.py':'565c8d429ec821c71597cda6d4a0e6ee9d0b44e2',
      'qa/issue29/endpoint_v27/endpoint_integration_v27.adb':'b07ee7d68eb6728be8a41b29bc551658da469579',
      'qa/issue29/endpoint_v27/endpoint_integration_v27.ads':'d19108c1961414a6b7028d78e8be61e410fbf221',
      'src/source_language_catalog.ads':'d01c19f3b623951880924789e462762d888d246e',
      'src/source_language_catalog.adb':'490eb22c4d212710cb2b253e6336f6656d466fc0',
      'tests/stage01_catalog_fixtures.ads':'e4a6a535408cf80bb59c44ec1255291257340509'}.items():
        need(git('hash-object',path)==h,'pin '+path)
    cases=panel()
    need(len(cases)==4,'authorized four only')
    names()
    shutil.copy2(PANEL,E/'panel.json')
    shutil.copy2(P/'scope.json',E/'scope.json')
    shutil.copy2(ROOT/'src/source_language_catalog.adb',E/'catalog.adb')
    shutil.copy2(ROOT/'tests/stage01_catalog_fixtures.ads',E/'catalog-fixture.ads')
    subprocess.run([sys.executable,'-B',str(V/'prepare_overlay.py')],check=True)
    need(sha(O/'src/normative_oracle.adb')=='f4f7a23931523ae1bb80c59146ca7ceb4119cf7f954cf7fa88d1dacff152f41e','overlay exact V27')
    for f in (V/'evidence').iterdir(): shutil.copy2(f,E/f.name)
    shutil.copy2(P/'v32_observer.adb',O/'tests/v32_observer.adb')
    gpr=O/'pastafari_calendar.gpr'
    s=gpr.read_text()
    need(s.count('stage01_tests.adb')==1,'GPR main anchor')
    gpr.write_text(s.replace('stage01_tests.adb','v32_observer.adb'))
    shutil.copy2(gpr,E/'pastafari_calendar.gpr')
    shutil.copy2(P/'v32_observer.adb',E/'v32_observer.adb')
    write('preflight.json',{'head':git('rev-parse','HEAD'),'base':BASE,'panel_sha256':sha(PANEL),'cases':len(cases),'catalog_match':True,'F_calls':0,'authorization':'https://github.com/Sargon17-Green/Pastafarian-Calendar/issues/29#issuecomment-7420198093'})
def limits():
    for k,v in [(resource.RLIMIT_AS,1073741824),(resource.RLIMIT_CPU,170),(resource.RLIMIT_FSIZE,2097152)]:
        resource.setrlimit(k,(v,v))
def invoke(tag,args,budget=175):
    b=E/'v32_observer'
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
    need(len(lines)==1 and re.fullmatch(r'V32(?: +-?[0-9]+){7}',lines[0]),'malformed output')
    x,y,*fields=map(int,lines[0].split()[1:])
    need((x,y)==(c,t),'input echo mismatch')
    need(fields==expected,'first numerical mismatch: '+repr({'expected':expected,'actual':fields}))
    need(name_bytes==('CUTLET='+cutlets[fields[1]]+'\nMONTH='+months[fields[3]]+'\n').encode('utf-8'),'raw name mismatch')
    return fields
def run():
    cases=panel(); cutlets,months=names()
    b=E/'v32_observer'
    h=sha(b)
    need(not (E/'verdict.json').exists(),'already started')
    v={'status':'INCOMPLETE','evidence_class':'QA_OVERLAY_F_NATIVE','head':git('rev-parse','HEAD'),'binary_sha256':h,'annual_credit':0,'historical_F_calls':0,'V29_foundation_attempted':1,'V29_foundation_name_failure':True,'prior_V31_full_matches':6,'attempted':0,'matched':0,'cases':[]}
    write('verdict.json',v)
    try:
        # Reject every V31 pair and an out-of-scope swapped pair before F.
        for j,args in enumerate([(x['c'],x['t']) for x in json.loads(PANEL.read_text())['cases'] if x['phase']==1 and (x['c'],x['t'])!=(-15055671,-15055671)]+[(cases[1]['t'],cases[1]['c'])],1):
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
        v['status']='PASS_FOUR_AUTHORIZED_QA_OVERLAY_F_NOT_YEAR'
    except BaseException as ex:
        v['status']='FAIL_STOP_FIRST';v['error']=str(ex)
        if v['cases'] and v['cases'][-1]['state']=='STARTED': v['cases'][-1]['state']='FAILED'
        raise
    finally: write('verdict.json',v)
if __name__=='__main__':
    if sys.argv[1:]==['preflight']: preflight()
    elif sys.argv[1:]==['run']: run()
    else: raise SystemExit('invalid mode')
