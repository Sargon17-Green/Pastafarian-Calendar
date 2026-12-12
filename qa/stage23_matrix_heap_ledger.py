#!/usr/bin/env python3
"""مطابقة الأرشيفات والسجلات مع نموذج الكومة وإعادة اشتقاق البرامج دون تنفيذها."""
import argparse, csv, hashlib, json, re, subprocess, sys
from pathlib import Path
from zipfile import ZipFile
import stage23_heap_model as model

RT = 'eb3135565a8670cced3f6bbca4dbf7b014c45634'
BINARY = 'a514687e12a8b400a678319b019edd59d98aa82ec3f41303ed67c3f2e78e2c0f'
RUN = 48836145798
CLEAN = b'[z;0>][%z;1-z:]#'
BLOCK = b'[z;31>]['+b'%'*32+b'z;32-z:]#'+CLEAN
GUARD = '§0=~["S23_NONEMPTY"0 0/]?\n'.encode()
sha = model.sha


def blob(b):
    return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()


def preflight(read,src,old,big,boot):
    import stage23_leaf_lifetime as leaf
    assert Path(leaf.__file__).resolve()==src.resolve()/'tools/stage23_leaf_lifetime.py'
    assert blob((src/'tools/stage23_leaf_lifetime.py').read_bytes())=='3b21e5f95d7ce835752218cbed4a25198beeb8d9'
    for label,base,use,stale in [('old-positive',old,False,False),('new-positive',big,True,False),
                                ('new-stale-negative',big,True,True)]:
        body,count,_=leaf.fixture(use,stale)
        assert count==49 and read(label+'.false')==base+b'\n'+boot+b'\n'+body
    excerpt=read('new-stale-negative.false').splitlines()[1236]
    assert excerpt==b'y;z;<~["LIFE_STALE_REFERENCE"0 0/]?'
    assert read('new-stale-negative.stderr').endswith(b'/new-stale-negative.false:1237:33: error: divide by zero\n'+excerpt+b'\n'+b' '*32+b'^\n')
    tests=json.loads(read('preflight.json'))
    assert tests['pass'] and len(tests['cleanup_checks'])==10 and len(tests['leaf_checks'])==3
    for n,c in zip([0,1,31,32,33,63,64,65,262144,None],tests['cleanup_checks'],strict=True):
        path=f'cleanup_{n}.false' if n is not None else 'cleanup_short_drop_mutant.false'
        assert sha(read(path))==c['sha256']
        if n is None:
            assert c['mutant'] and c['exit']==1 and c['stdout']=='S23_NONEMPTY'
            assert 'error: divide by zero' in c['stderr']
        else:
            assert c['n']==n and c['exit']==0 and c['stdout']=='BLOCK_OK' and not c['stderr']
    for c,tag in zip(tests['leaf_checks'],['old-positive','new-positive','new-stale-negative'],strict=True):
        assert c['name']==tag and c['pass_control'] and c['exit_code']==int('negative' in tag)
        assert c['expected_stdout']==('LIFE_STALE_REFERENCE' if 'negative' in tag else 'LIFE_OK')
        assert read(tag+'.stdout')==c['expected_stdout'].encode()
        assert sha(read(tag+'.false'))==c['program_sha256']
        for suffix in ('stdout','stderr'):
            assert sha(read(tag+'.'+suffix))==c[suffix+'_sha256']


def inspect(a,folder,src,corpus,m,d):
    mode,idx=a['mode'],a['index']
    wr=a['workflow_run']
    assert wr['id']==RUN and wr['head_branch']=='FALSE+العربية' and wr['head_sha']==model.PIN
    gate=(mode,idx)==('instrumented',8)
    assert a['name']==f"false-arabic-stage23-new-source-{mode}-{idx}"+('-gate' if gate else '')+f'-{RUN}'
    log=(folder/f"{a['job_id']}.log").read_text()
    assert model.PIN in log and f"Artifact ID {a['id']}" in log
    data=folder/f"{a['id']}.zip"
    digest=sha(data.read_bytes())
    assert 'sha256:'+digest==a['digest'] and data.stat().st_size==a['size_in_bytes']
    assert 'SHA256 digest of uploaded artifact zip is '+digest in log
    with ZipFile(data) as z:
        names=z.namelist()
        assert len(names)==len(set(names)) and z.testzip() is None
        manifest='NEW_SOURCE_SHA256SUMS'
        lines=z.read(manifest).decode().splitlines()
        hashes={k:h for h,k in (line.split('  ',1) for line in lines)}
        assert len(lines)==len(hashes)==len(names)-1 and set(hashes)==set(names)-{manifest}
        for k,h in hashes.items():
            assert sha(z.read(k))==h
        assert sha(z.read('runtime_build/false_int'))==BINARY
        assert z.read('runtime_build/runtime_observed.txt').decode().strip()==RT
        def read(f):
            return z.read(f'stage23_new_source/{mode}_{idx:02d}/'+f)
        receipt=read('receipt.json')
        r=json.loads(receipt)
        assert r['project_id']=='PC-BRANCH-FALSE-ARABIC' and r['source_lock']==model.PIN
        assert r['github_run_id']==str(RUN) and r['github_run_attempt']=='1'
        assert r['runtime_pin']==RT and r['runtime_sha256']==BINARY
        assert r['mode']==mode and r['pair_index']==idx and r['pair']==corpus['records'][idx]['pair']
        assert r['native_executed'] and r['new_source_native_coverage_credit'] and r['probe_pass']
        assert not r['stage_acceptance'] and not r['original_old_lock_coverage_credit']
        assert r['cleanup_reverse_diff_exact'] and r['cleanup_block']==32 and r['stack_empty_guard']
        assert r['corpus_sha256']==sha(read('corpus.json'))==model.CORPUS
        assert r['independent_math_agreement_pairs']==55
        assert r['extended_oracle_sha256']==sha(read('extended_input_only_oracle.mjs'))=='6dcdb6bf4300f17f61d81a1ddcdc287b63a1af1eb51eef1f13b30dc22e9c95ba'
        assert len(r['qa_source_sha256'])==6
        for k,h in r['qa_source_sha256'].items():
            assert sha(read('qa-source/'+k))==h and read('qa-source/'+k)==(src/k).read_bytes()
        for k in ('tools/stage23_differential.py','tools/stage23_measure.py','tools/preintegration_op57_design_oracle.mjs','test/normative_reference.false'):
            assert read('source/'+k)==(src/k).read_bytes()
        for n in (0,1,2,511,512,65537,2147483647):
            assert read(f'framing_{n}.exit').strip()==b'0' and not read(f'framing_{n}.stderr')
            assert d.measure.parse_heap(read(f'framing_{n}.stdout'))==n
        big=read('new-bigint.false')
        boot=read('source/src/monster_bootstrap.false')
        assert sha(big)==model.BIG and sha(boot)==model.BOOT
        assert big==(src/'src/bigint.false').read_bytes() and boot==(src/'src/monster_bootstrap.false').read_bytes()
        old=read('source/src/bigint.false')
        assert hashlib.sha1(f'blob {len(old)}\0'.encode()+old).hexdigest()=='1e8de1147ba46cd0eb75a47f24673bbd9783946f'
        if gate:
            preflight(read,src,old,big,boot)
        changes=json.loads(read('reverse-diff.json'))
        assert [c['op'] for c in changes]==[1,2,3,4]
        reverse=big.decode()
        for c in reversed(changes):
            assert reverse.count(c['new'])==1
            reverse=reverse.replace(c['new'],c['old'],1)
        assert reverse.encode()==old
        row=corpus['records'][idx]
        body,outer=d.measure.fixture(row)
        extra=inline=points=0
        if mode=='instrumented':
            code,inline,points=d.instrument(boot.decode(),corpus['stones'],row)
            assert points==318
            boot=code.encode()
            anchor='o;1+g;!v:o;2+g;!u:\n'
            assert body.count(anchor)==1
            add=['v;y;<["S23_FULL_BOWLS_FRESH"0 0/]?','u;y;<["S23_FULL_ORDER_FRESH"0 0/]?',
                 'v;o;=["S23_FULL_BOWLS_ROOT_ALIAS"0 0/]?','u;o;=["S23_FULL_ORDER_ROOT_ALIAS"0 0/]?']
            body=body.replace(anchor,anchor+'\n'.join(add)+'\n')
            extra=len(add)
        assert [r[k] for k in ('scalar_checkpoints','inline_cell_assertions','fixture_assertions','additional_table_assertions','outer_assertions')]==[points,inline,outer,extra,outer+extra+1]
        suffix=b'\n'+boot+b'\n'+body.encode()
        single=big+suffix+GUARD
        program=single.replace(CLEAN,BLOCK,1)
        assert program.count(BLOCK)==1 and program.replace(BLOCK,CLEAN,1)==single
        for name,content in [('program',program),('historical_program',old+suffix),('new_single_cleanup',single)]:
            assert content==read(name+'.false') and sha(content)==r[name+'_sha256']
        assert int(read('exit_code.txt'))==r['exit_code']==0 and not read('stderr.txt')
        for f in ('stdout','stderr'):
            assert sha(read(f+'.txt'))==r[f+'_sha256']
        assert d.measure.parse_heap(read('stdout.txt'))==r['heap_cells']==m['heap']
        assert r['address_space_limit_bytes']==2**31 and r['timeout_seconds']==600
        t=read('time.txt').decode()
        rss=int(re.search(r'Maximum resident set size \(kbytes\):\s*(\d+)',t)[1])
        time_field=re.search(r'Elapsed \(wall clock\).*: ([0-9.:]+)',t)[1]
        seconds=sum(float(v)*60**k for k,v in enumerate(time_field.split(':')[::-1]))
        assert rss==r['peak_rss_kib'] and 0<rss<=2**21 and 'Exit status: 0' in t
        assert abs(seconds-r['elapsed_seconds'])<1 and 0<r['elapsed_seconds']<=600
        return [idx,mode,*r['pair'],a['job_id'],a['id'],digest,len(names),len(hashes),sha(receipt),
                sha(program),points,inline,outer,extra,r['heap_cells'],m['cells'],m['trace_sha256'],r['elapsed_seconds'],rss]


def main():
    if not __debug__:
        raise RuntimeError('يلزم تفعيل التأكيدات')
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('source','corpus','archives','output'):
        p.add_argument(arg,type=Path)
    p.add_argument('reports',nargs='+',type=Path)
    a=p.parse_args()
    assert subprocess.check_output(['git','-C',str(a.source),'rev-parse','HEAD']).decode().strip()==model.PIN
    files=['tools/stage23_differential.py','tools/stage23_measure.py','tools/preintegration_op57_design_oracle.mjs',
           'test/normative_reference.false','tools/stage23_leaf_lifetime.py','tools/stage23_new_source_matrix.py',
           'tools/stage23_full_differential.py','tools/stage23_full_differential_batch.py',
           'qa/STAGE23_NEW_SOURCE_CONTRACT_20261211.md','.github/workflows/false-arabic-stage23-new-source-matrix.yml']
    for k in files:
        assert blob((a.source/k).read_bytes())==subprocess.check_output(['git','-C',str(a.source),'rev-parse',model.PIN+':'+k]).decode().strip()
    sys.path.insert(0,str(a.source.resolve()/'tools'))
    import stage23_differential as d
    assert Path(d.__file__).resolve().parent==a.source.resolve()/'tools'
    assert sha(a.corpus.read_bytes())==model.CORPUS
    corpus=json.loads(a.corpus.read_bytes())
    models={}
    for f in a.reports:
        report=json.loads(f.read_bytes())
        assert report['source_pin']==model.PIN and report['corpus_sha256']==model.CORPUS
        assert report['model_sha256']==sha((model.HERE/'stage23_heap_model.cpp').read_bytes())
        assert report['generator_sha256']==sha(Path(model.__file__).read_bytes())
        for item in report['cases']:
            assert item['index'] not in models and item['shifted']==[3591,6889]
            models[item['index']]=item
    assert set(models)==set(range(55))
    arts=json.loads((a.archives/'meta.json').read_bytes())
    assert len(arts)==len({r['id'] for r in arts})==len({r['job_id'] for r in arts})==110
    assert {(r['mode'],r['index']) for r in arts}=={(m,i) for m in ['original','instrumented'] for i in range(55)}
    rows=sorted(inspect(r,a.archives,a.source,corpus,models[r['index']],d) for r in arts)
    with a.output.open('x',newline='',encoding='utf-8') as out:
        w=csv.writer(out,lineterminator='\n')
        w.writerow('الفهرس النمط الحساب الهدف الوظيفة الأثر SHA256_ZIP CRC البيان SHA256_الإيصال SHA256_البرنامج النقاط الداخلية الخارجية الإضافية الكومة الخلايا_الباقية SHA256_المسار الثواني RSS_KiB'.split())
        w.writerows(rows)
    print(len(rows),sum(r[7] for r in rows),sum(r[8] for r in rows),max(r[-2] for r in rows),max(r[-1] for r in rows))


if __name__=='__main__':
    main()
