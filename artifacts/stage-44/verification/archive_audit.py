"""அடையாளம், சான்றுகள், பூட்டுகள் மற்றும் தனிமையை மூலக் காப்பகத்திலிருந்து மீளாய்வு செய்க."""
import sys,json,subprocess,os,hashlib,io
from pathlib import Path
from tempfile import TemporaryDirectory
sys.path.insert(0,'artifacts/stage-42/verification')
from receipt_check import digest,git,checked_zip
n,sha,run,checksum=sys.argv[1:]
d=checked_zip('stage'+n+'.zip',checksum)
def txt(k):return d[k].decode().strip()
v=txt('versions.txt').splitlines()
assert v[:5]==['PROJECT_ID=PC-BRANCH-SQL-TAMIL','BRANCH=SQL+தமிழ்','TESTED_SHA='+sha,'RUN_ID='+run,'ATTEMPT=1']
assert any(x.startswith('17.12 ') for x in v)
assert txt('limits.txt')=='none 2000000000 2147483648 2147483648'
assert txt('summary.txt')==f'STAGE{n}_SQL_AUDIT=PASS'
assert d['checked-locks.txt']==d['locks.txt']
for l in txt('locks.txt').splitlines():
 h,path=l.split()
 assert git(Path(path).read_bytes())==h,path
for l in txt('test-tree.txt').splitlines():
 meta,name=l.split('\t')
 assert git(Path(name).read_bytes())==meta.split()[-1],name
 if not name.startswith('.github'):
  assert Path(name).read_bytes()==d[Path(name).name]
  if Path(name).name.startswith('audit') and name.endswith('.py'):audit=name
assert d['fixtures.json']==Path('artifacts/stage-42/canonical-discovery21/fixtures.json').read_bytes()
assert len({d[f'{db}-{phase}-pastafari_sql_tamil.sql'] for phase in ['before','after'] for db in ['candidate_prod','isolated_qa']})==1
rs=list(map(json.loads,txt('receipts.jsonl').splitlines()))
tags={r['tag']:r for r in rs}
assert len(rs)==len(tags)
for r in rs:
 k=r['tag']
 assert r['exit_code']==0 and 0<=r['elapsed_ms']<125000,(k,r['exit_code'])
 assert not r['stderr'] or (k.startswith('load-') and 'NOTICE:' in r['stderr'] and 'ERROR:' not in r['stderr']),r
 assert r['stdout_sha256']==digest(d[r['file']] if r['file'] else r['stdout'].encode())
 if k.endswith('-schemas'):
  db,pg,limit,schemas=json.loads(r['stdout'])
  assert db==r['db'] and pg=='170012' and limit=='120000'
  if db=='candidate_prod' or '-before-' in k:assert schemas==[]
  else:assert len(schemas)>0 and all(s.startswith('stage') for s in schemas)
assert 'ERROR:' not in txt('postgres.log')
assert {r['file'] for r in rs if r['db']=='isolated_qa'}>={'ranks.csv','actual.jsonl'}
with TemporaryDirectory() as tmp:
 args=[]
 for key in ('fixtures.json','ranks.csv','actual.jsonl'):
  p=Path(tmp)/key
  p.write_bytes(d[key])
  args.append(str(p))
 raw=subprocess.check_output(['python3','-B',audit,*args],timeout=120)
 assert json.loads(raw)==json.loads(d['audit.json'])
print('பூட்டுகள்',len(txt('locks.txt').splitlines()),'அழைப்புகள்',len(rs),'அதிகபட்சம்',max(r['elapsed_ms'] for r in rs))
print('வரையறைகள்',d['candidate_prod-before-pastafari_sql_tamil.sql'].count(b'CREATE OR REPLACE FUNCTION'),digest(d['candidate_prod-before-pastafari_sql_tamil.sql']))
print(txt('audit.json')[:650])
