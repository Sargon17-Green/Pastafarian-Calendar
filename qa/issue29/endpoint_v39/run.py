import hashlib,json,os,re,resource,subprocess
from pathlib import Path
P=Path(__file__).resolve().parent
R=P.parents[2]
E=P/'evidence'
def h(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
    if not x:raise RuntimeError(m)
def git(*args):return subprocess.check_output(['git','-C',str(R),*args],text=True).strip()
def catalog(path):
    groups=re.findall(r'\b(?:Cutlets|Months)\s*:\s*constant\s+\w+\s*:=\s*\((.*?)\);',path.read_text(encoding='utf-8'),re.S)
    a=[{int(i):s for i,s in re.findall(r'(\d+)\s*=>\s*To_Unbounded_Wide_Wide_String\s*\("([^"]+)"\)',g)} for g in groups]
    need(len(a)==2 and set(a[0])==set(range(1,18)) and set(a[1])==set(range(1,48)),'catalog')
    return a
def limits():
    for k,v in [(resource.RLIMIT_AS,268435456),(resource.RLIMIT_CPU,5),(resource.RLIMIT_FSIZE,1048576)]:resource.setrlimit(k,(v,v))
def main():
    need(git('rev-parse','HEAD^')=='7d4f52026108d2e00d4f36e47f725bb5f7af3515' and git('rev-parse','HEAD:src')=='50c200657d1c8f150c7a4a6c3ddcfae7a9291c47','source lock')
    need(git('hash-object','tests/stage01_catalog_fixtures.ads')=='e4a6a535408cf80bb59c44ec1255291257340509','fixture')
    c,m=catalog(R/'tests/stage01_catalog_fixtures.ads')
    need([c,m]==catalog(R/'src/source_language_catalog.adb'),'catalog equality')
    scope=(P.parent/'endpoint_v38'/'scope.json').read_bytes()
    need(h(scope)=='1bcc589b958820d46f7677f2c6a21a9c832790ec086ef0136c872ba3ea7ede6a','scope')
    rows=json.loads(scope)['cases']
    cases=[[x['c'],x['t'],*x['expected']] for x in rows]
    cases += [[-10**100+1,10**100-1,-10**60,1,1,47,1],[0,-1,0,17,123,1,123]]
    # All catalog indexes through independent fixtures, not calendar F.
    cases += [[-1,2,5000,i,1,1,1] for i in range(1,18)]
    cases += [[2,-1,5000,1,1,i,1] for i in range(1,48)]
    invalid=[]
    for s in ('','+1','-0','00','-01',' 1','1 ','1e2','1_2','1.0','--1','１２','-','1\n2'):
        for slot in (0,1):
            v=['-1','2','5000','1','1','1','1'];v[slot]=s;invalid.append(v)
    for slot,s in [(3,'0'),(3,'18'),(3,'-1'),(4,'0'),(4,'-1'),(5,'0'),(5,'48'),(5,'-1'),(6,'0'),(6,'-1')]:
        v=['-1','2','5000','1','1','1','1'];v[slot]=s;invalid.append(v)
    invalid += [[],['-1','2'],['-1','2','5000','1','1','1','1','extra']]
    results=[]
    binary=E/'v39_probe'
    bh=h(binary.read_bytes())
    for i,(args,valid) in enumerate([(list(map(str,x)),True) for x in cases]+[(x,False) for x in invalid],1):
        d=E/f'case-{i:03}';d.mkdir()
        need(h(binary.read_bytes())==bh,'binary drift')
        p=subprocess.run([str(binary),*args],cwd=d,capture_output=True,timeout=10,preexec_fn=limits)
        (d/'stdout').write_bytes(p.stdout);(d/'stderr').write_bytes(p.stderr)
        raw=d/'wire.raw'
        rec={'args':args,'exit':p.returncode,'valid':valid,'binary_sha256':bh,'raw_sha256':h(raw.read_bytes()) if raw.exists() else None}
        (d/'receipt.json').write_text(json.dumps(rec,ensure_ascii=False)+'\n',encoding='utf-8')
        need(not p.stdout and not p.stderr,'unexpected console output')
        if valid:
            v=list(map(int,args));k=['C','T','YEAR','CUTLET_INDEX','DAY_IN_CUTLET','MONTH_INDEX','DAY_IN_MONTH']
            expected=('V39\n'+''.join(f'{key}={n}\n' for key,n in zip(k,v))+'CUTLET='+c[v[3]]+'\nMONTH='+m[v[5]]+'\n').encode('utf-8')
            (d/'expected.raw').write_bytes(expected)
            need(p.returncode==0 and raw.is_file() and raw.read_bytes()==expected,'raw mismatch')
        else:need(p.returncode==1 and not raw.exists(),'invalid admitted')
        results.append(rec)
    (E/'verdict.json').write_text(json.dumps({'status':'PASS_WIRE_COMPONENT_NO_F','valid':len(cases),'rejected':len(invalid),'F_calls':0,'annual_credit':0,'binary_sha256':bh,'results':results},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':main()
