from pathlib import Path
import hashlib, json, sys, zipfile, math, collections, re

def digest(b):
    return hashlib.sha256(b).hexdigest()
def git(b):
    return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()

def checked_zip(path, checksum):
    raw = Path(path).read_bytes()
    assert digest(raw)==checksum
    with zipfile.ZipFile(path) as z:
        assert len(set(z.namelist()))==len(z.namelist())
        assert not z.testzip()
        data={s:z.read(s) for s in z.namelist()}
    print('ZIP',len(raw),digest(raw),'CRC',len(data))
    name='artifact-sha256.txt'
    if name in data:
        lines=data[name].decode().splitlines()
        ix={p.removeprefix('./'):h for h,p in (l.split(maxsplit=1) for l in lines)}
        assert len(lines)==len(ix)==len(data)-1 and ix=={s:digest(b) for s,b in data.items() if s!=name}
        print('பட்டியல்',len(lines))
    return data

def measure(data,sha,run,dirname):
    base=Path(dirname)
    def txt(key):return data[key].decode().strip()
    assert txt('summary.txt')=='STAGE42_SQL_AUDIT=PASS'
    v=txt('versions.txt').splitlines()
    assert v[:5]==['PROJECT_ID=PC-BRANCH-SQL-TAMIL','BRANCH=SQL+தமிழ்','TESTED_SHA='+sha,'RUN_ID='+run,'ATTEMPT=1']
    assert any(s.startswith('17.12 ') for s in v)
    assert txt('limits.txt')=='none 2000000000 2147483648 2147483648'
    assert data['checked-locks.txt']==data['source-locks.txt']==(base/'source-locks.txt').read_bytes()
    locks=txt('source-locks.txt').splitlines()
    assert len(set(locks))==len(locks)==35
    for lock in locks:
        h,p=lock.split()
        assert git(Path(p).read_bytes())==h
    for line in txt('test-tree.txt').splitlines():
        left,path=line.split('\t',1)
        assert git(Path(path).read_bytes())==left.split()[-1],path
    for p in base.iterdir():
        if p.name in data:assert data[p.name]==p.read_bytes()
    assert len(set(data[f'{db}-{phase}.sql'] for db in ('candidate_prod','isolated_qa') for phase in ('before','after')))==1
    snap=data['candidate_prod-before.sql']
    assert b'stage42_legacy' not in snap and b'pastafari_sql_tamil_test' not in snap
    print('வரையறைகள்',snap.count(b'CREATE OR REPLACE FUNCTION'),digest(snap))
    print('பூட்டுகள்',len(locks),'கோப்புகள்',len(txt('test-tree.txt').splitlines()))
    rows=list(map(json.loads,txt('receipts.jsonl').splitlines()))
    tags={r['tag']:r for r in rows}
    inputs={'foundation','sauce-offset','sauce-foundation',*('gap'+str(i) for i in range(-19,5) if i)}
    setup={*(f'load-{i}' for i in range(23)),'restore-patch01'}
    variants={f'{s}-{i:02}' for s in ('gate','legacy','production') for i in range(12 if s=='gate' else 24)}
    snaps={f'{d}-{p}-{t}' for d in ['candidate_prod','isolated_qa'] for p in ['before','after'] for t in ['properties','definitions']}
    assert len(tags)==len(rows)==121 and set(tags)==inputs|setup|variants|snaps|{'rank','clone','legacy-schema'}
    for r in rows:
        k=r['tag']
        assert type(r['exit_code']) is int and r['exit_code']==0 and 0<=r['elapsed_ms']<125000,k
        b=data[r['file']] if r['file'] else r['stdout'].encode()
        assert digest(b)==r['stdout_sha256']
        assert not r['stderr'] or (k in setup and 'NOTICE:' in r['stderr'] and 'ERROR:' not in r['stderr']),r
        expected='postgres' if k=='clone' else ('candidate_prod' if k in inputs|setup or k.startswith('candidate_prod-') else 'isolated_qa')
        assert r['db']==expected,k
        if k in variants:assert r['sql_sha256']==digest(data['test_selection.sql'])
        if k.endswith('-properties'):
            test=k=='isolated_qa-after-properties'
            assert json.loads(b)==[expected,'170012','120000',True,test,3 if test else 0,7,0]
    print('அழைப்புகள்',len(rows),'அதிகபட்சம்',max(r['elapsed_ms'] for r in rows))
    for key,f in [('rank','test_rank.sql'),('legacy-schema','legacy_partition.sql')]:
        assert tags[key]['sql_sha256']==digest(data[f])
    for i,s in enumerate(locks[:21]+locks[29:31]):
        assert tags[f'load-{i}']['sql_sha256']==digest(Path(s.split()[1]).read_bytes())
    def obs(t):return json.loads(tags[t]['stdout'])
    fx=json.loads(data['fixtures.json'])
    for s in fx['sauces']:
        assert obs('sauce-'+s['id'])==[s['bowls'],s['order']]
    days={0:int(tags['foundation']['stdout'])}
    assert days[0]==-15055671
    for sign,n in ((-1,19),(1,4)):
        for i in range(1,n+1):
            gap=int(tags['gap'+str(sign*i)]['stdout'])
            assert 42<=gap<=963
            days[sign*i]=days[sign*(i-1)]+sign*gap
    assert days=={int(i):d for i,d in json.loads(data['measured-days.json']).items()}
    for y in fx['years']:
        assert y['gate_days']==[days[y['open_gate_index']+i] for i in range(y['g']+1)]
    print('சாறுகள் 2, இடைவெளிகள் 23, வாயில்கள் 17')
    actual=list(map(json.loads,txt('selection.jsonl').splitlines()))
    unique={}
    fields={'g','day','case','seed'}
    for i in range(24):
        key=f'{i%12:02d}'
        g=obs('gate-'+key)
        a=obs(f'legacy-{i:02d}')
        b=obs(f'production-{i:02d}')
        assert set(g)==fields|{'gate'} and set(a)&set(b)==fields
        assert all(a[x]==b[x] for x in fields)
        assert all(g[x]==a[x] for x in fields-{'seed'}) and g['seed']==fx['sauces'][0]['id']
        assert a['seed']==fx['sauces'][i//12]['id']
        assert tags['gate-'+key]['params']==dict(i=i%12,phase='gate')
        for phase in ('legacy','production'):
            assert tags[f'{phase}-{i:02d}']['params']==dict(i=i,phase=phase,gate='NULL' if g['gate'] is None else str(g['gate']))
        unique[(a['seed'],a['g'],a['case'])]=dict(a|b,gate=g['gate'])
    assert len(actual)==len(unique)==24 and unique=={(r['seed'],r['g'],r['case']):r for r in actual}
    print(txt('rank-audit.txt'),txt('selection-audit.json'),txt('counterexample.json'))
    assert 'STAGE42_RANK_AUDIT=PASS' in txt('rank-audit.txt')
    assert 'ERROR:' not in txt('postgres.log')
if __name__=='__main__':
    measure(checked_zip(*sys.argv[1:3]),*sys.argv[3:6])
