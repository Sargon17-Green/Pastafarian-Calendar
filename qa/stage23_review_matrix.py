#!/usr/bin/env python3
"""مراجعة مستقلة للدفتر وملفات الآثار. لا تستدعي المفسر أو مولّد الدفتر.
الوسائط بالتتابع: نسخة القفل، مجلد الأرشيفات والسجلات وmeta.json، مجلد الأدلة المحتوي على الدفتر ومسارات النموذج.
"""
import csv, hashlib, json, re, subprocess, sys, zipfile
from pathlib import Path

if not __debug__:
    raise RuntimeError('لا يجوز تعطيل التحققات')
src, arc, ev = map(Path, sys.argv[1:])
pin = '09b43bec1afab26d2a9c42dedfd50d73063fa7d4'
runtime = 'eb3135565a8670cced3f6bbca4dbf7b014c45634'
binary = 'a514687e12a8b400a678319b019edd59d98aa82ec3f41303ed67c3f2e78e2c0f'
corpus = '76eb0d4818237ce6dda4b44696762884ca5bbbe2c3924515dd71915a265f22be'
expanded = '6dcdb6bf4300f17f61d81a1ddcdc287b63a1af1eb51eef1f13b30dc22e9c95ba'
run = 48836145798
sha = lambda x: hashlib.sha256(x).hexdigest()
blob = lambda x: hashlib.sha1(b'blob %d\0'%len(x)+x).hexdigest()
git = lambda ref: subprocess.check_output(['git','-C',str(src),'rev-parse',ref],timeout=10).decode().strip()
assert git('HEAD') == pin
cache = {}
def locked(path):
    if path not in cache:
        cache[path] = (src/path).read_bytes()
        assert blob(cache[path]) == git(pin+':'+path)
    return cache[path]

for path in ('tools/stage23_measure.py','tools/stage23_differential.py','tools/stage23_leaf_lifetime.py'):
    locked(path)
sys.dont_write_bytecode = True
sys.path.insert(0, str(src.resolve()/'tools'))
import stage23_differential as d
import stage23_leaf_lifetime as leaf
ledger = (ev/'stage23_matrix_heap_20261212.csv').read_bytes()
profiles = (ev/'stage23_heap_profiles_20261212.json').read_bytes()
model = json.loads(profiles)
assert model['source_pin']==pin and model['corpus_sha256']==corpus
records = list(csv.reader(ledger.decode().splitlines()))[1:]
assert sha(ledger)=='ae60ca2c8bce9ebcb84028cec1655d4ba9995138175e40c39b448116cb2e8f8b'
assert sha(profiles)=='19ec025382f32d2a5d4d0b77a56eefa67331da96643b7897c7550664f1072215'
meta = json.loads((arc/'meta.json').read_bytes())
assert len(meta)==len(records)==len(set(m['job_id'] for m in meta))==len(set(m['id'] for m in meta))==110
meta = {m['id']:m for m in meta}
assert {int(f.stem) for f in arc.glob('*.zip')} == set(meta)
assert {int(f.stem) for f in arc.glob('*.log')} == {m['job_id'] for m in meta.values()}
assert [r['index'] for r in model['cases']] == list(range(55))
bits = lambda n: ('S23_HEAP_BITS_LSB='+format(n,'b')[::-1]+';S23_FULL_PATH_OK').encode()
big,boot = locked('src/bigint.false'),locked('src/monster_bootstrap.false')
assert sha(big)=='6f33aa5732ed20b5b783918b6910c83955684f531670ee7e692650ff588017f3'
guard = '§0=~["S23_NONEMPTY"0 0/]?\n'.encode()
extra = b'\n'.join([b'v;y;<["S23_FULL_BOWLS_FRESH"0 0/]?',b'u;y;<["S23_FULL_ORDER_FRESH"0 0/]?',
                   b'v;o;=["S23_FULL_BOWLS_ROOT_ALIAS"0 0/]?',b'u;o;=["S23_FULL_ORDER_ROOT_ALIAS"0 0/]?'])+b'\n'
logs, intervals, ncrc, nsum, scalars = [], [], 0, 0, 0
for j,fields in enumerate(records):
    i,mode = j//2, ('instrumented','original')[j%2]
    aid = int(fields[5])
    a = meta.pop(aid)
    wid, job = a['workflow_run'], a['job_id']
    assert (wid['id'],wid['head_sha'],wid['head_branch'],a['index'],a['mode']) == (run,pin,'FALSE+العربية',i,mode)
    gate = (i,mode)==(8,'instrumented')
    log = (arc/f'{job}.log').read_bytes()
    logs.append(f'{job} {sha(log)}\n')
    text = log.decode('utf-8-sig')
    start,end = text.splitlines()[0].split()[0],text.splitlines()[-1].split()[0]
    intervals.extend([(start,1),(end,-1)])
    if gate:
        assert (job,aid)==(150163325145,16550843368)
        gate_end = end
    assert 'Complete job name: '+('gate' if gate else f'{mode}-pair-{i}')+'\n' in text
    z = arc/f'{aid}.zip'
    digest = sha(z.read_bytes())
    assert a['size_in_bytes']==z.stat().st_size and a['digest']=='sha256:'+digest
    assert 'SHA256 digest of uploaded artifact zip is '+digest in text
    assert f'/actions/runs/{run}/artifacts/{aid}\n' in text
    assert f"{a['name']}.zip successfully finalized. Artifact ID {aid}\n" in text
    with zipfile.ZipFile(z) as f:
        assert len(f.namelist())==len(set(f.namelist()))
        files={k:f.read(k) for k in f.namelist()}  # القراءة الكاملة تتحقق من CRC
    crc=len(files)
    manifest=files.pop('NEW_SOURCE_SHA256SUMS').decode().splitlines()
    assert sorted(manifest)==sorted(sha(v)+'  '+k for k,v in files.items())
    ncrc+=crc
    nsum+=len(manifest)
    prefix=f'stage23_new_source/{mode}_{i:02}/'
    read=lambda name: files[prefix+name]
    r=json.loads(read('receipt.json'))
    assert [json.loads(l.split(' ',1)[1]) for l in text.splitlines() if ' {"additional_table_assertions":' in l]==[r]
    assert (r['source_lock'],r['runtime_pin'],r['github_run_id'],r['github_run_attempt'])==(pin,runtime,str(run),'1')
    assert r['project_id']=='PC-BRANCH-FALSE-ARABIC' and r['historical_oracle_lock']=='422874de123623dc262eecc80e3624fc9f02c281'
    assert (r['pair_index'],r['mode'])==(i,mode) and r['independent_math_agreement_pairs']==55
    assert sha(files['runtime_build/false_int'])==r['runtime_sha256']==binary
    assert files['runtime_build/runtime_observed.txt'].decode().strip()==runtime
    assert read('new-bigint.false')==big and r['new_bigint_sha256']==sha(big) and r['new_bigint_blob']==blob(big)
    assert len(r['qa_source_sha256'])==6
    for k,h in r['qa_source_sha256'].items():
        assert read('qa-source/'+k)==locked(k) and sha(locked(k))==h
    for k in ('src/monster_bootstrap.false','test/normative_reference.false','tools/stage23_measure.py',
              'tools/stage23_differential.py','tools/preintegration_op57_design_oracle.mjs'):
        assert read('source/'+k)==locked(k)
    old=read('source/src/bigint.false')
    assert blob(old)=='1e8de1147ba46cd0eb75a47f24673bbd9783946f'
    reverse=big
    changes=json.loads(read('reverse-diff.json'))
    assert [c['op'] for c in changes]==[1,2,3,4]
    for c in reversed(changes):
        assert reverse.count(c['new'].encode())==1
        reverse=reverse.replace(c['new'].encode(),c['old'].encode())
    assert reverse==old
    assert sha(read('corpus.json'))==r['corpus_sha256']==corpus
    assert sha(read('extended_input_only_oracle.mjs'))==r['extended_oracle_sha256']==expanded
    assert sha(read('original_oracle.json'))=='56362391fd13b8db95c4801c7a48e8046431627580c7c66f00dc42e08dacfcd5'
    if j==0:
        # التشغيل الحسابي وحده للقائمتين، دون تغيير إجراءات الحساب.
        js=locked('tools/preintegration_op57_design_oracle.mjs')
        extend=read('extended_input_only_oracle.mjs')
        assert re.sub(rb'^ pairs\.push\(\[.*?\);\n',b'',extend,flags=re.M)==js
        jsrows=json.loads(subprocess.check_output(['node','--input-type=module','-'],input=extend,timeout=30))
        assert jsrows['records'][:48]==json.loads(read('original_oracle.json'))['records']
        index={tuple(map(int,x['pair'])):{k:list(map(int,v)) for k,v in x.items() if k!='lastBatch'} for x in jsrows['records']}
        raw=json.loads(read('corpus.json'))
        rows,stones=raw['records'],d.stones()
        assert raw['stones']==list(map(list,stones))==[list(map(int,v)) for v in jsrows['stones']]
        assert len(index)==len(rows)==len({tuple(v['pair']) for v in rows})==55
        for v in rows:
            assert index[tuple(v['pair'])]==v==d.solve(*v['pair'],stones)
    row=rows[i]
    assert r['pair']==row['pair']
    body,outer=d.measure.fixture(row)
    body=body.encode()
    source,inside,count,additional=boot,0,0,0
    if mode=='instrumented':
        code,inside,count=d.instrument(boot.decode(),stones,row)
        source=code.encode()
        assert count==318
        addition=body.index(b'o;1+g;!v:o;2+g;!u:\n')+len(b'o;1+g;!v:o;2+g;!u:\n')
        body=body[:addition]+extra+body[addition:]
        additional=4
    scalars+=count
    assert (r['scalar_checkpoints'],r['inline_cell_assertions'],r['fixture_assertions'],r['additional_table_assertions'],r['outer_assertions'])==(count,inside,outer,additional,outer+additional+1)
    suffix=b'\n'+source+b'\n'+body
    prog=read('program.false')
    assert read('historical_program.false')==old+suffix and read('new_single_cleanup.false')==big+suffix+guard
    blocks=b'[z;31>]['+b'%'*32+b'z;32-z:]#'
    assert prog.endswith(blocks+b'[z;0>][%z;1-z:]#\n'+guard) and prog.replace(blocks,b'')==big+suffix+guard
    for k in ('program','historical_program','new_single_cleanup'):
        assert sha(read(k+'.false'))==r[k+'_sha256']
    assert r['cleanup_block']==32 and all(r[k] is True for k in ('native_executed','stack_empty_guard','reverse_diff_exact','modified_qa_cleanup','cleanup_reverse_diff_exact','new_source_native_coverage_credit','probe_pass'))
    assert all(r[k] is False for k in ('stage_acceptance','original_old_lock_coverage_credit','transitive_table_lifetime_proven','production_promotion'))
    for n in (0,1,2,511,512,65537,2147483647):
        name=f'framing_{n}.'
        assert read(name+'false')==(d.measure.heap_bits(str(n))+'\n').encode()
        assert (read(name+'stdout'),read(name+'stderr'),read(name+'exit'))==(bits(n),b'',b'0\n')
    if gate:
        def negative(name,ln,col):
            line=read(name+'.false').split(b'\n')[ln-1]
            assert line[col-1:col]==b'/'
            return (f"/home/runner/work/Pastafarian-Calendar/Pastafarian-Calendar/evidence/{prefix}{name}.false:{ln}:{col}: error: divide by zero\n".encode()
                    +line+b'\n'+b' '*(col-1)+b'^\n')
        pre=json.loads(read('preflight.json'))
        assert pre['pass'] and len(pre['leaf_checks'])==3 and len(pre['cleanup_checks'])==10
        for item,kind in zip(pre['leaf_checks'],('old-positive','new-positive','new-stale-negative')):
            before=kind=='old-positive'
            stale=kind=='new-stale-negative'
            test,checks,_=leaf.fixture(not before,stale)
            assert checks==49 and read(kind+'.false')==(old if before else big)+b'\n'+boot+b'\n'+test
            assert item==json.loads(read(kind+'.json')) and item['pass_control'] and item['exit_code']==int(stale)
            assert read(kind+'.stdout')==(b'LIFE_STALE_REFERENCE' if stale else b'LIFE_OK')
            assert read(kind+'.stderr')==(negative(kind,1237,33) if stale else b'')
            for ext,key in [('false','program'),('stdout','stdout'),('stderr','stderr')]:
                assert sha(read(kind+'.'+ext))==item[key+'_sha256']
        for x,n in zip(pre['cleanup_checks'],(0,1,31,32,33,63,64,65,262144,None)):
            assert (x.get('n'),x['stdout'],x['exit'])==(n,'BLOCK_OK' if n is not None else 'S23_NONEMPTY',int(n is None))
            testname='cleanup_'+(str(n) if n is not None else 'short_drop_mutant')
            assert sha(read(testname+'.false'))==x['sha256']
            assert x['stderr'].encode()==(negative(testname,1,108) if n is None else b'')
    p=model['cases'][i]
    heap,secs,rss=r['heap_cells'],r['elapsed_seconds'],r['peak_rss_kib']
    assert heap==p['heap']>0 and r['exit_code']==0 and read('exit_code.txt')==b'0\n'
    assert read('stdout.txt')==bits(heap) and not read('stderr.txt')
    for k in ('stdout','stderr'):
        assert sha(read(k+'.txt'))==r[k+'_sha256']
    assert 0<rss<=r['address_space_limit_bytes']/1024==2097152 and 0<secs<=r['timeout_seconds']==600
    time=read('time.txt').decode()
    assert prefix+'program.false"' in time and f'Maximum resident set size (kbytes): {rss}\n' in time and 'Exit status: 0\n' in time
    mn,sc=re.search(r'm:ss\): (\d+):([.\d]+)',time).groups()
    assert abs(secs-60*int(mn)-float(sc))<1
    # إعادة بناء البصمة من القيم المرجعية والسجلات، بلا تنفيذ نموذج الذاكرة.
    limbs=lambda v:[0,1,0] if not v else [1 if v>0 else -1,(abs(v).bit_length()+8)//9]+[(abs(v)>>b)&511 for b in range(0,abs(v).bit_length(),9)]
    base=43+sum(len(limbs(x)) for x in row['pair'])
    values=[limbs(x) for x in row['finalBowls']]
    roots=p['roots']
    live=[start+k for start,width in zip(roots,[3,7,7]+list(map(len,values)),strict=True) for k in range(width)]
    assert len(set(live))==len(live)==p['cells'] and min(live)>=base and max(live)==heap-2 and roots[0]==heap-4
    z=base
    trace=[['P',i,z]]
    for snap,line in zip(p['snapshots'],[670,671,672,673,674,675,677,678,679],strict=True):
        number,at,delta,kept,total,earlier,drops=snap
        assert line==number and at==z+delta and base+22<=kept<=at and 0<=earlier<=total and drops%23==0
        z=at
        trace.append(['S',*snap])
    assert z==heap-1 and p['shifted']==[3591,6889]
    trace += [['R',*roots,len(live),36,35,*p['shifted']],['V',*sum(values,[]),*row['returnOrder']]]
    assert sha(''.join(' '.join(map(str,line))+'\n' for line in trace).encode())==p['trace_sha256']
    assert fields==list(map(str,[i,mode,*row['pair'],job,aid,digest,crc,len(manifest),sha(read('receipt.json')),sha(prog),count,inside,outer,additional,heap,p['cells'],p['trace_sha256'],secs,rss]))
assert not meta and scalars==55*318
concurrency=peak=0
for n,(timestamp,change) in enumerate(sorted(intervals)):
    concurrency+=change
    peak=max(peak,concurrency)
    assert 0<=concurrency<=2 and (n<2 or timestamp>gate_end)
assert not concurrency
print(json.dumps(dict(project_id='PC-BRANCH-FALSE-ARABIC',source_pin=pin,runtime_pin=runtime,runtime_sha256=binary,
    run=run,attempt=1,ledger_sha256=sha(ledger),profiles_sha256=sha(profiles),corpus_sha256=corpus,extended_oracle_sha256=expanded,
    checker_sha256=sha(Path(__file__).read_bytes()),preflight_job=150163325145,preflight_artifact=16550843368,
    preflight_leaf_cases=49,preflight_stale_rejected=True,cleanup_positive_cases=9,short_drop_rejected=True,framing_cases=len(logs)*7,
    log_index_sha256=sha(''.join(logs).encode()),zip_crc_checked=ncrc,manifest_checked=nsum,receipt_log_matches=len(logs),
    paired_cells=len(records),independent_math_pairs=len(index),scalar_checkpoints=scalars,maximum_log_overlap=peak,
    max_seconds=max(float(r[18]) for r in records),max_rss_kib=max(int(r[19]) for r in records),
    raw_job_api_reviewed=False,new_native_execution=False,stage_acceptance=False),indent=2,sort_keys=True))
