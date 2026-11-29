#!/usr/bin/env python3
"""Full public soak: independent audit projection, strict replay and watchdog."""
import collections, hashlib, json, os, pathlib, signal, subprocess, sys, time
SHA='341927541dccc940bfc5e2b4073c21c647261278'
FIXTURE='a1383b111a88203b0d652b8f0a0e9af1a8b75f25'
ARTIFACT='66a1b65e47f24bb3e20c45c4fb3b7c69c6d92c056a89f18e809b16f52a9d6504'
WORD='76396b8dc72b209c9f273d7ebbab3c6a09b3424eff8ee71acd1566680641786e'
COUNT='c0c08ac89c8faaaf589d1b3e076fe1e96405f2ad7172a15efa9d028fb43fb6f8'
def sha(x): return hashlib.sha256(x).hexdigest()
def dump(x): return json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n'
def prepare():
    import zipfile
    root,artifact,out=map(lambda p:pathlib.Path(p).resolve(),sys.argv[2:])
    out.mkdir(parents=True,exist_ok=False)
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()==SHA
    assert not subprocess.check_output(['git','status','--porcelain','--untracked-files=no'],cwd=root,text=True).strip()
    raw=(root/'tests/fixtures/stage55_year5000_appendix_a_metadata.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==FIXTURE
    assert sha(artifact.read_bytes())==ARTIFACT
    with zipfile.ZipFile(artifact) as z:
        assert z.testzip() is None
        r=json.loads(z.read('stage55_forward_worker/preflight/source.response.json'))
    w=r['word']; f=json.loads(raw)
    assert r['operation']=='unrank' and r['positions']==4244 and sha(r['count'].encode())==COUNT and sha(dump(w).encode())==WORD
    lo,hi=f['first_day'],f['last_day']
    assert (f['calculation_day'],lo,hi)==(-15055671,-15057702,-15053459)
    assert len(w)==4244 and len(f['month_lengths'])==45 and all(type(j) is int and 1<=j<=45 for j in w)
    assert [w.count(j) for j in range(1,46)]==f['month_lengths']
    assert sorted(range(1,46),key=w.index)==list(range(1,46))
    assert sorted(range(1,46),key=lambda j:len(w)-1-w[::-1].index(j))==list(range(1,46))
    assert len(f['month_name_indices'])==len(set(f['month_name_indices']))==45
    assert len(f['cutlet_name_indices'])==len(f['cutlet_day_lengths'])==6 and sum(f['cutlet_day_lengths'])==4244 and all(n>0 for n in f['cutlet_day_lengths'])
    seen=collections.Counter(); rows=[]; pos=0
    for cutlet,length in zip(f['cutlet_name_indices'],f['cutlet_day_lengths']):
        for day in range(1,length+1):
            j=w[pos]; seen[j]+=1; pos+=1
            rows.append(dict(cutlet_index=cutlet,cutlet_day=day,month_index=f['month_name_indices'][j-1],month_day=seen[j]))
    assert len(rows)==4244
    exp=out/'expected.json'; exp.write_text(dump(dict(calculation_day=f['calculation_day'],first_day=lo,last_day=hi,rows=rows)),encoding='utf-8')
    summary=dict(source_sha=SHA,artifact_sha256=ARTIFACT,fixture_blob=FIXTURE,word_sha256=WORD,expected_sha256=sha(exp.read_bytes()),mode='full',stage55_accepted=False)
    sf=out/'summary.json'; sf.write_text(dump(summary))
def atomic(path, value):
    tmp=path.with_suffix('.tmp')
    tmp.write_text(dump(value),encoding='utf-8')
    tmp.replace(path)
def processes():
    result={}
    for p in pathlib.Path('/proc').iterdir():
        if not p.name.isdigit(): continue
        try:
            s=(p/'stat').read_text().rsplit(')',1)[1].split()
            result[int(p.name)]=(int(s[1]),int(s[19]),int(s[21])*os.sysconf('SC_PAGE_SIZE'))
        except (OSError,ValueError,IndexError): pass
    return result
def tree(procs, pid):
    found={pid}
    while True:
        more={p for p,v in procs.items() if v[0] in found}
        if more<=found: return found & procs.keys()
        found |= more
def watch(out):
    start=time.monotonic(); peak=0; samples=0; pid=None; identity=None; reason=None
    atomic(out/'watch_started.json',dict(limit_seconds=10000,limit_bytes=3*1024**3))
    try:
        while True:
            procs=processes()
            marker=out/'matlab.pid'
            if pid is None and marker.exists():
                try: candidate=int(marker.read_text().strip())
                except (ValueError,OSError): candidate=None
                if candidate in procs:
                    pid=candidate; identity=procs[pid][1]
            active=pid is not None and pid in procs and procs[pid][1]==identity
            members=tree(procs,pid) if active else set()
            if members:
                samples+=1
                peak=max(peak,sum(procs[p][2] for p in members))
            if peak>3*1024**3: reason='RSS_LIMIT'
            if time.monotonic()-start>10000: reason=reason or 'TIME_LIMIT'
            if reason:
                for p in sorted(members,key=lambda p:p==pid):
                    try:
                        current=processes().get(p)
                        if current and current[1]==procs[p][1]: os.kill(p,signal.SIGKILL)
                    except ProcessLookupError: pass
                break
            if (out/'watch.stop').exists(): break
            time.sleep(.5)
    except BaseException as exc:
        reason='WATCHDOG_ERROR:'+repr(exc)
        raise
    finally:
        atomic(out/'watch.json',dict(reason=reason,samples=samples,peak_sampled_matlab_tree_rss_bytes=peak,seconds=time.monotonic()-start,pid=pid,pid_start_ticks=identity))

import math, re, tempfile, copy
PROJECT='PC-BRANCH-MATLAB-POLSKI'
LO,HI=-15057702,-15053459
TARGETS=[LO,*range(LO,HI+1),LO+2121,HI,LO+2121,LO]
LIMIT=3*1024**3

def require(ok, message):
    if not ok: raise ValueError(message)

def finite_nonnegative(x):
    return type(x) in (int,float) and math.isfinite(x) and x>=0

def identity_check(out, qa_sha):
    require(re.fullmatch(r'[0-9a-f]{40}',qa_sha) is not None,'invalid expected QA SHA')
    require((out/'qa_commit.txt').read_text().strip()==qa_sha,'stale QA SHA')
    require((out/'project_id.txt').read_text().strip()==PROJECT,'wrong project')

def expected_fields(source, expected):
    catalog=(source/'src/+pastafari/sourceLanguageCatalog.m').read_text(encoding='utf-8')
    names=[]
    for key,size in [('cutletText',17),('monthText',47)]:
        match=re.search(r'\b'+key+r'\s*=\s*\{(.*?)\};',catalog,re.S)
        require(match is not None,'missing catalog '+key)
        rows=re.findall(r"'([^']*)'",match.group(1))
        require(len(rows)==size and len(set(rows))==size,'invalid catalog '+key)
        names.append(rows)
    require((expected['calculation_day'],expected['first_day'],expected['last_day'])==(-15055671,LO,HI),'date bounds')
    require(len(expected['rows'])==4244,'expected row count')
    return [['5000',names[0][r['cutlet_index']-1],str(r['cutlet_day']),names[1][r['month_index']-1],str(r['month_day'])] for r in expected['rows']]

def validate_records(records, fields):
    require(len(records)==4249,'record count')
    distinct=set(); seen={}; elapsed=0
    for i,(r,t) in enumerate(zip(records,TARGETS),1):
        target=r['target']
        target_is_integer = type(target) is int or (type(target) is float and math.isfinite(target) and target.is_integer())
        require(type(r['session']) is int and r['session']==1 and type(r['index']) is int and r['index']==i and target_is_integer and int(target)==t,f'order/index {i}')
        want=fields[t-LO]
        require(r['actual']==want and r['expected']==want and r['equal'] is True,f'five fields {i}')
        require(finite_nonnegative(r['seconds']),f'timing {i}')
        require(t not in seen or seen[t]==r['actual'],f'repeat {i}')
        distinct.add(t); seen[t]=r['actual']; elapsed+=r['seconds']
    require(distinct==set(range(LO,HI+1)),'coverage')
    require(finite_nonnegative(elapsed) and elapsed<=10000,'cumulative time')
    return elapsed

def validate_monitor(m, started, pid):
    require(started=={'limit_seconds':10000,'limit_bytes':LIMIT},'watchdog limits')
    require(m['reason'] is None and type(m['samples']) is int and m['samples']>0,'watchdog samples/reason')
    require(type(m['pid']) is int and m['pid']==pid and type(m['pid_start_ticks']) is int and m['pid_start_ticks']>0,'watchdog PID identity')
    require(type(m['peak_sampled_matlab_tree_rss_bytes']) is int and 0<m['peak_sampled_matlab_tree_rss_bytes']<=LIMIT,'watchdog RSS')
    require(finite_nonnegative(m['seconds']) and 0<m['seconds']<=10000,'watchdog elapsed')

def validate_trace(log):
    marks=re.findall(r'PUBLIC_CALL_BEGIN session=1 index=(\d+) target=(-?\d+)|STAGE_54_YEAR_CHAIN_READY GATES=(\d+)|PUBLIC_CALL_END session=1 index=(\d+) seconds=[0-9.]+ equal=(\d+)',log)
    require(len(marks)==3*4249,'trace event count')
    for i,t in enumerate(TARGETS,1):
        require(marks[(i-1)*3:(i-1)*3+3]==[(str(i),str(t),'','',''),('','','22','',''),('','','',str(i),'1')],f'route trace {i}')
    require(log.count('PUBLIC_SOAK_PASS mode=full session=1 calls=4249')==1,'missing/duplicate final marker')
    return 22*2*4249

def selftest():
    fields=[['5000','Akad',str(i+1),'wielbłąd','1'] for i in range(4244)]
    records=[dict(session=1,index=i,target=t,seconds=.1,actual=fields[t-LO][:],expected=fields[t-LO][:],equal=True) for i,t in enumerate(TARGETS,1)]
    validate_records(records,fields)
    # MATLAB jsonencode emits these exact integral day numbers as JSON floating-point tokens.
    matlab_json_records=copy.deepcopy(records)
    for record in matlab_json_records: record['target']=float(record['target'])
    validate_records(matlab_json_records,fields)
    rejected=[]
    def reject(label, f):
        try: f()
        except (ValueError,KeyError,FileNotFoundError): rejected.append(label)
        else: raise AssertionError('accepted mutation '+label)
    reject('missing',lambda:validate_records(records[:-1],fields))
    reject('duplicate',lambda:validate_records(records[:2]+[records[1]]+records[3:],fields))
    reject('reordered',lambda:validate_records(records[:2]+[records[3],records[2]]+records[4:],fields))
    for field,index,value in [('name',1,'wrong'),('ordinal',2,'0')]:
        changed=copy.deepcopy(records)
        changed[0]['actual'][index]=value; changed[0]['expected'][index]=value
        reject(field,lambda:validate_records(changed,fields))
    changed=copy.deepcopy(records); changed[0]['target']=float(changed[0]['target'])+0.5
    reject('fractional-target',lambda:validate_records(changed,fields))
    changed=copy.deepcopy(records); changed[0]['seconds']=float('nan')
    reject('nan',lambda:validate_records(changed,fields))
    monitor=dict(reason=None,samples=10,pid=42,pid_start_ticks=123,peak_sampled_matlab_tree_rss_bytes=1234,seconds=500)
    started=dict(limit_seconds=10000,limit_bytes=LIMIT)
    validate_monitor(monitor,started,42)
    reject('missing-watchdog',lambda:validate_monitor({},started,42))
    reject('wrong-pid',lambda:validate_monitor(monitor,started,43))
    reject('rss-limit',lambda:validate_monitor(dict(monitor,peak_sampled_matlab_tree_rss_bytes=LIMIT+1),started,42))
    reject('time-limit',lambda:validate_monitor(dict(monitor,seconds=10001),started,42))
    with tempfile.TemporaryDirectory() as d:
        out=pathlib.Path(d); (out/'qa_commit.txt').write_text('a'*40); (out/'project_id.txt').write_text(PROJECT)
        identity_check(out,'a'*40)
        reject('stale-sha',lambda:identity_check(out,'b'*40))
    trace=''.join(f'PUBLIC_CALL_BEGIN session=1 index={i} target={t}\nSTAGE_54_YEAR_CHAIN_READY GATES=22 SECONDS=0.1\nPUBLIC_CALL_END session=1 index={i} seconds=0.1 equal=1\n' for i,t in enumerate(TARGETS,1))+'PUBLIC_SOAK_PASS mode=full session=1 calls=4249\n'
    validate_trace(trace)
    reject('wrong-route',lambda:validate_trace(trace.replace('GATES=22','GATES=21',1)))
    print('FULL_SOAK_VERIFIER_SELFTEST_PASS '+','.join(rejected))

def verify(out, outcome, source, audit, qa_sha):
    (out/'watch.stop').touch()
    for _ in range(40):
        if (out/'watch.json').exists(): break
        time.sleep(.5)
    require(outcome=='success','native outcome '+outcome)
    identity_check(out,qa_sha)
    # Rebuild expected.json from the locked audit/fixture, not the native log.
    with tempfile.TemporaryDirectory() as d:
        reconstructed=pathlib.Path(d)/'reconstructed'
        subprocess.run([sys.executable,str(pathlib.Path(__file__).resolve()),'prepare',str(source),str(audit),str(reconstructed)],check=True)
        require((out/'expected.json').read_bytes()==(reconstructed/'expected.json').read_bytes(),'expected reconstruction mismatch')
    expected=json.loads((out/'expected.json').read_text())
    fields=expected_fields(source,expected)
    log=out/'session1.jsonl'
    records=[json.loads(x) for x in log.read_text(encoding='utf-8').splitlines()]
    elapsed=validate_records(records,fields)
    gate_queries=validate_trace((out/'session1.log').read_text(encoding='utf-8'))
    cache=json.loads((out/'gate_cache_stats.json').read_text())
    require(cache==dict(entries=24,misses=24,hits=gate_queries-24),'cache count')
    monitor=json.loads((out/'watch.json').read_text())
    validate_monitor(monitor,json.loads((out/'watch_started.json').read_text()),int((out/'matlab.pid').read_text()))
    require(elapsed<=monitor['seconds'],'calls exceed monitored time')
    summary=json.loads((out/'summary.json').read_text())
    require(summary['source_sha']==SHA and summary['artifact_sha256']==ARTIFACT and summary['fixture_blob']==FIXTURE and summary['expected_sha256']==sha((out/'expected.json').read_bytes()),'summary locks')
    summary.update(qa_sha=qa_sha,verified_calls=4249,distinct_days=4244,repeated_calls=5,actual_cold_seconds=records[0]['seconds'],actual_warm_max_seconds=max(r['seconds'] for r in records[1:]),cumulative_call_seconds=elapsed,monitor=monitor,cache_stats=cache,log_sha256=sha(log.read_bytes()),candidate_full_soak_ci_pass=True,independent_postrun_review_pending=True,production_adopted=False,stage55_accepted=False)
    atomic(out/'summary.json',summary)
    print('FULL_PUBLIC_SOAK_CI_EVIDENCE_ONLY '+dump(summary))

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='prepare': prepare()
    elif mode=='watch': watch(pathlib.Path(sys.argv[2]).resolve())
    elif mode=='selftest': selftest()
    elif mode=='verify': verify(pathlib.Path(sys.argv[2]).resolve(),sys.argv[3],pathlib.Path(sys.argv[4]).resolve(),pathlib.Path(sys.argv[5]).resolve(),sys.argv[6])
    else: raise SystemExit('unknown mode')
