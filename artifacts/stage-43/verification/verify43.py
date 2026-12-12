import sys
sys.path.insert(0,'artifacts/stage-42/verification')
from receipt_check import checked_zip,git,digest
import json,sys,io,csv,zipfile,hashlib,collections
from pathlib import Path
import review42 as independent
d=checked_zip("stage43.zip",sys.argv[1])
def txt(k):return d[k].decode().strip()
v=txt('versions.txt').splitlines()
assert v[:5]==['PROJECT_ID=PC-BRANCH-SQL-TAMIL','BRANCH=SQL+தமிழ்','TESTED_SHA='+sys.argv[2],'RUN_ID='+sys.argv[3],'ATTEMPT=1']
assert any(x.startswith('17.12 ') for x in v) and txt('limits.txt')=='none 2000000000 2147483648 2147483648'
assert txt('summary.txt')=='STAGE43_SQL_AUDIT=PASS'
base=Path('artifacts/stage-43/canonical-patch21')
for line in txt('test-tree.txt').splitlines():
    h,p=line.split('\t')
    assert git(Path(p).read_bytes())==h.split()[-1],p
    if p.startswith('artifacts/'):assert d[Path(p).name]==Path(p).read_bytes()
with zipfile.ZipFile('stage42.zip') as z:
    assert d['checked-locks.txt']==z.read('checked-locks.txt')==d['stage42/source-locks.txt']
    for k,b in d.items():
        if k.startswith('stage42/'):assert b==z.read(k[8:])
    assert all(d[db+'-'+phase+'.sql']==z.read('candidate_prod-before.sql') for db in ['candidate_prod','isolated_qa'] for phase in ['before','after'])
assert d['legacy-before.sql']==d['legacy-after.sql'] and d['legacy-after.sql'].count(b'CREATE OR REPLACE FUNCTION')==3
for l in txt('checked-locks.txt').splitlines():
    h,p=l.split()
    assert git(Path(p).read_bytes())==h
rc=list(map(json.loads,txt('receipts.jsonl').splitlines()))
rr={r['tag']:r for r in rc}
assert len(rc)==len(rr)==67
for k,r in rr.items():
    assert r['exit_code']==0 and 0<=r['elapsed_ms']<125000 and (not r['stderr'] or ('NOTICE:' in r['stderr'] and k.startswith('load-')))
    assert r['stdout_sha256']==digest(d[r['file']] if r['file'] else r['stdout'].encode())
    if k.startswith('choice-'):assert r['sql_sha256']==digest(d['test_choice43.sql']) and r['db']=='isolated_qa'
for k in ('qa-initial','qa-installed','qa-final','prod-initial','prod-final'):
    assert json.loads(rr[k]['stdout'])==([True,2,2] if k in ['qa-installed','qa-final'] else [False,0,0])
for k in ['candidate_prod-before','candidate_prod-after','isolated_qa-before','isolated_qa-after']:
    t=k=='isolated_qa-after'
    assert json.loads(rr[k+'-properties']['stdout'])==[k.split('-')[0],'170012','120000',True,t,3 if t else 0,7,0]
assert rr['ranks43']['sql_sha256']==digest(d['test_rank43.sql']) and rr['patch21']['sql_sha256']==digest(d['patch21.sql'])
ref,_=independent.expectations(json.loads(txt('stage42/fixtures.json')))
choices=[json.loads(l) for l in txt('choices43.jsonl').splitlines()]
assert len(choices)==24
for i,x in enumerate(choices):
    r=rr[f'choice-{i:02}']
    assert x==json.loads(r['stdout']) and r['params']=={'i':i}
    e=ref.pop((x['seed'],x['g'],x['case']))
    independent.same(x,dict(seed=e['seed'],g=e['g'],case=e['case'],day=e['day'],k=e['k'],family_size=e['corrected_count'],chosen_rank=e['corrected_rank'],parts=e['production_parts']))
assert not ref
exp={}
for g in range(6,13):
    for k in range(6,g+1):
        for r in [*range(g+1),None]:
            parts=[p for p in independent.compositions(g,k) if r in [None,0,g] or independent.boundary(p,r)]
            for q,p in enumerate(parts,1):exp[g,k,r,q]=(len(parts),p)
assert len(exp)==22852
for row in csv.DictReader(io.StringIO(txt('rank43.csv'))):
    key=tuple(int(row[c]) if row[c] else None for c in ['g','k','r','q'])
    assert exp.pop(key)==(int(row['family_size']),tuple(map(int,row['parts'].split(':'))))
assert not exp
print(txt('audit43.json'))
print('67/67',max(r['elapsed_ms'] for r in rc),digest(d['legacy-before.sql']),digest(d['candidate_prod-before.sql']))
