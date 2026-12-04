import hashlib,json,re,sys,subprocess
from pathlib import Path
P=Path(__file__).resolve().parent
ROOT=P.parents[2]
E=P/'evidence'
def need(x,m):
    if not x: raise RuntimeError(m)
def sha(b): return hashlib.sha256(b).hexdigest()
def blob(b): return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def catalog(p,h):
    b=p.read_bytes()
    need(blob(b)==h,'catalog pin')
    groups=re.findall(r'\b(?:Cutlets|Months)\s*:\s*constant\s+\w+\s*:=\s*\((.*?)\);',b.decode('utf8'),re.S)
    need(len(groups)==2,'catalog groups')
    out=[]
    for tag,g,n in zip(('C','M'),groups,(17,47)):
        rows=re.findall(r'(\d+)\s*=>\s*To_Unbounded_Wide_Wide_String\s*\("([^"]+)"\)',g)
        need([int(i) for i,_ in rows]==list(range(1,n+1)),'catalog indices')
        out.extend(f'{tag} {int(i)}={s}' for i,s in rows)
    return ('\n'.join(out)+'\n').encode('utf8')
expected=catalog(ROOT/'tests/stage01_catalog_fixtures.ads','e4a6a535408cf80bb59c44ec1255291257340509')
need(expected==catalog(ROOT/'src/source_language_catalog.adb','490eb22c4d212710cb2b253e6336f6656d466fc0'),'catalog fixture differs')
need(blob((ROOT/'src/source_language_catalog.ads').read_bytes())=='d01c19f3b623951880924789e462762d888d246e','spec pin')
if sys.argv[1:]==['freeze']:
    E.mkdir(exist_ok=False)
    (E/'expected.raw').write_bytes(expected)
else:
    need(sys.argv[1:]==['audit'],'mode')
    need((E/'expected.raw').read_bytes()==expected,'expectations mutated')
    old=(E/'legacy.stdout').read_bytes()
    raw=(E/'names.raw').read_bytes()
    need((E/'run.exit').read_text().strip()=='0' and not (E/'legacy.stderr').read_bytes(),'run failure')
    need(raw==expected,'raw bytes differ')
    need(old==expected.decode('latin1').encode('utf8'),'legacy RED not reproduced')
    need(old!=expected,'legacy unexpectedly correct')
    need(len(raw.decode('utf8').splitlines())==64,'count')
    (E/'verdict.json').write_text(json.dumps({'status':'PASS_NAME_TRANSPORT_RED_GREEN_NO_F','names':64,'legacy_red':64,'raw_green':64,'expected_sha256':sha(expected),'raw_sha256':sha(raw),'legacy_sha256':sha(old),'F_calls':0,'annual_credit':0},indent=2)+'\n')
