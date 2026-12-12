#!/usr/bin/env python3
"""مراجعة سجل التشغيل وآثاره بعد التوليد المستقل دون تنفيذ المفسّر."""
import tempfile
import json,hashlib,re,zipfile,sys,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import stage23_new_source_witness_gate as w
import stage23_new_source_replay as gate

def sha(b):
    return hashlib.sha256(b).hexdigest()

def read(f):
    return json.loads(f.read_bytes())

def check_numbers(ref):
    manifest=read(ref/'guarded/overlay/manifest.json')
    assert manifest['reverse_diff_exact'] and manifest['total_cell_limit_per_call']==184
    tests=manifest['tests']
    assert len(tests)==11
    modulus=2**127-1
    counts=[]
    for t in tests[:8]:
        assert t['kind']=='guard_pair' and len(t['rows'])==2
        for item in t['rows']:
            value=int(item['input'])
            assert 0<=value<512**32
            expected=0 if value==0 else 1+(value-1)%modulus
            assert expected==int(item['expected'])
            count=item['total_cells_per_call_excluding_caller_argument']
            assert count==item['fold_cells']+24<=184
            assert count==item['heap_end']-item['caller_argument_handle']-1
            counts.append(count)
    for t in tests[8:]:
        assert t['kind']=='fallback_matches_unchanged_op25'
        v=int(t['input'])
        assert v<0 or v>=512**32
    return dict(rows=len(counts),max_cells=max(counts),limit=184,fallback=3)


def audit(folder,ref,prior):
    meta=read(ROOT/'evidence/stage23_witness_jobs_20261212.json')
    r=meta['run']
    assert r['attempt']==1 and r['head_branch']=='FALSE+العربية'
    assert r['id']==48990582810 and r['head_sha']=='c7b359ee3f06938a83519719f8c5b478ae2c0615'
    assert r['status']=='completed' and r['conclusion']=='success'
    artifacts=meta['artifacts']
    assert len(artifacts)==len(meta['jobs'])==8
    assert len(set(a['id'] for a in artifacts))==len(artifacts)
    numbers=check_numbers(ref)
    reports=[]
    for j in meta['jobs']:
        assert j['run_id']==r['id'] and j['head_sha']==r['head_sha']
        assert j['status']=='completed' and j['conclusion']=='success'
        assert all(s['conclusion']=='success' for s in j['steps'])
        log=(folder/f"{j['id']}.log").read_text()
        a,=[a for a in artifacts if f"Artifact ID {a['id']}" in log]
        wr=a['workflow_run']
        assert wr['id']==r['id'] and wr['head_branch']==r['head_branch'] and wr['head_sha']==r['head_sha']
        assert not a['expired'] and r['head_sha'] in log and gate.LOCK in log
        zfile=folder/(str(a['id'])+'.zip')
        zroot=folder/str(a['id'])
        assert a['size_in_bytes']==zfile.stat().st_size and 'sha256:'+sha(zfile.read_bytes())==a['digest']
        assert 'SHA256 digest of uploaded artifact zip is '+a['digest'][7:] in log
        with zipfile.ZipFile(zfile) as z:
            assert len(z.infolist())==len(set(z.namelist())) and z.testzip() is None
            n=len(z.infolist())
            manifest=(zroot/'SHA256SUMS').read_text().splitlines()
            assert n==len(manifest)+1 and z.read('SHA256SUMS')==(zroot/'SHA256SUMS').read_bytes()
            listing={s:h for h,s in (line.split('  ./') for line in manifest)}
            assert set(listing)==set(z.namelist())-{'SHA256SUMS'}
            for p,h in listing.items():
                assert sha(z.read(p))==h and z.read(p)==(zroot/p).read_bytes()
        assert (zroot/'source_lock.txt').read_text().splitlines()==[gate.LOCK,gate.TREE]
        assert (zroot/'run_identity.txt').read_text().splitlines()==[r['head_sha'],str(r['id']),'1']
        assert (zroot/'runtime_observed.txt').read_text().strip()==gate.RT
        assert sha((zroot/'false_int').read_bytes())==gate.BINARY
        assert (zroot/'false_int').read_bytes()==(prior/'false_int').read_bytes()
        assert (zroot/Path(r['path']).name).read_bytes()==(ROOT/r['path']).read_bytes()
        assert (zroot/'stage23_new_source_replay.py').read_bytes()==Path(gate.__file__).read_bytes()
        for tool in ('guarded_checks','guarded_programs','new_source_replay','new_source_witness_gate',
                     'retained_recheck','design_witnesses','design_programs'):
            filename='stage23_'+tool+'.py'
            assert (zroot/filename).read_bytes()==(ROOT/'tools'/filename).read_bytes()
        rep=read(zroot/'receipt.json')
        name=rep["case"]
        assert name in j["name"] and name in a["name"]
        assert rep['passed'] and rep['stage_acceptance'] is False and not rep["production_promotion"]
        assert rep["source_pin"]==gate.LOCK and rep["workflow_head"]==r["head_sha"]
        assert rep["run_id"]==str(r['id']) and rep['attempt']=='1' and rep['runtime_pin']==gate.RT
        assert rep["runtime_sha256"]==gate.BINARY and rep["double_full_executed"]==(name=="guarded")
        assert rep["witness_sha256"]==sha((ref/'witnesses.json').read_bytes())
        assert rep["preparation_sha256"]==sha((ref/'programs/preparation.json').read_bytes())
        if name=='gate':
            for f in ref.rglob('*'):
                if f.is_file(): assert f.read_bytes()==(zroot/'prepared'/f.relative_to(ref)).read_bytes()
        else:
            assert (ref/'programs/preparation.json').read_bytes()==(zroot/'preparation.json').read_bytes()
        results=rep['results']
        assert (zroot/'token_size.txt').read_text().strip()=='24 16' if name!='gate' else True
        if name=='guarded':
            assert rep['qa_overlay_only'] and rep['original_source_credit'] is False and rep['token_bytes']==24
            labels=[f'guard_pair_{i:02d}' for i in range(8)]+[f'guard_fallback_{i:02d}' for i in range(3)]+['single','double']
            first=results[-2]
            est=max(2*3208021*24,first['peak_vm_kib']*1024+3208021*24)
            sec=first['elapsed_seconds']*2
            assert est<=2**31-256*1024**2 and sec<=570
            assert rep['projection']==dict(estimated_bytes=est,estimated_seconds=sec,safe=True)
        else:
            labels=["old_epoch","old_direction"] if name=="gate" else [name]
        assert [x["label"] for x in results]==labels
        assert len(set(x['pid'] for x in results))==len(results)
        for x in results:
            c=zroot/x['label']
            assert x==read(c/'receipt.json') and x['passed'] and not x.get('timed_out',name!='guarded')
            assert json.dumps(x) in log
            code=int((c/'exit_code.txt').read_text())
            data=(c/'program.false').read_bytes()
            out=(c/'stdout.txt').read_bytes()
            err=(c/'stderr.txt').read_bytes()
            assert sha(data)==x['program_sha256'] and sha(out)==x['stdout_sha256'] and sha(err)==x['stderr_sha256']
            assert code==x['exit_code']
            timing=(c/'time.txt').read_text()
            rss=int(re.search(r'Maximum resident set size \(kbytes\):\s*(\d+)',timing)[1])
            assert rss==x['peak_rss_kib'] and 0<rss<=2**21 and x['address_space_limit_bytes']==2**31
            elapsed=re.search(r'Elapsed \(wall clock\).*: ([0-9.:]+)',timing)[1]
            seconds=sum(float(v)*60**k for k,v in enumerate(elapsed.split(':')[::-1]))
            assert abs(seconds-x['elapsed_seconds'])<1 and 0<x['elapsed_seconds']<=x['timeout_seconds']<=600
            path=Path('evidence/native')/x['label']/'program.false'
            assert f'stdbuf -o0 -e0 upstream/false_int -e {path}' in timing and f'Exit status: {code}' in timing
            label=x['label']
            assert (c/'expected.stdout').read_bytes()==out and ((c/'expected.stderr').read_bytes()==err if name!='guarded' else err==b'')
            if name=='guarded':
                assert code==0
                vm=read(c/'vm.json')
                if label in ('single','double'):
                    assert data==(ref/'guarded'/(label+'.false')).read_bytes()
                    heap=3208021 if label=='single' else 6415885
                    assert out==b'S23_HEAP_BITS_LSB='+format(heap,'b')[::-1].encode()+b';S23_FULL_PATH_OK'
                    assert heap==x['heap_cells'] and x['timeout_seconds']==600
                    assert vm and 0<max(v for _,v in vm)==x['peak_vm_kib']<=2**21
                    assert all(0<=t<x['elapsed_seconds'] for t,_ in vm)
                else:
                    assert not vm and x['timeout_seconds']==15 and x['heap_cells'] is None
                    assert data==(ref/'guarded/overlay/programs'/(label+'.false')).read_bytes()
                    assert out==(b'S23_GUARD_PAIR_OK\n' if 'pair' in label else b'S23_GUARD_FALLBACK_OK\n')
                continue
            if label=='retained':
                assert data==(ref/'retained.false').read_bytes() and code==0 and not err
                assert out==(prior/'1/stdout.txt').read_bytes()
                assert x['heap_cells']==int(out.split(b'=')[1].split(b';')[0][::-1],2)==73235522
                assert rep['retained_rechecks']==192 and rep['final_stack_guard'] and rep['cheap_delta']==62
            else:
                assert data==(ref/'programs'/(label+'.false')).read_bytes()
                spec=read(ref/'programs/preparation.json')['cases'][label]
                witness=read(ref/'witnesses.json')['cases'][label]
                assert spec['first_checkpoint']==witness['first_checkpoint']
                tag=spec['first_checkpoint']['marker'].encode()
                token=b'"'+tag+b'"0 0/'
                (k,line),=[(k,line) for k,line in enumerate(data.splitlines(),1) if token in line]
                col=line.index(token)+len(token)
                assert (k,col)==(spec['line'],spec['column'])
                assert code==1 and out==spec['stdout_expected'].encode() and out.endswith(tag)
                assert err==str(path).encode()+b':%d:%d: error: divide by zero\n'%(k,col)+line+b'\n'+b' '*(col-1)+b'^\n'
                assert x['timeout_seconds']==(30 if label in ('old_epoch','old_direction') else 600)
        row=dict(job=j['id'],case=name,artifact=a['id'],bytes=a['size_in_bytes'],digest=a['digest'],crc=n,manifest=n-1,
                 results=results)
        row.update(receipt_sha256=sha((zroot/'receipt.json').read_bytes()),log_sha256=sha((folder/f"{j['id']}.log").read_bytes()))
        if name=="guarded": row.update(projection=rep["projection"],qa_overlay_only=True,original_source_credit=False)
        print(name,n,n-1)
        reports.append(row)
    if r['status']=='completed' and r['conclusion']=='success':
        assert len(reports)==8 and {a['case'] for a in reports}=={'gate','retained','guarded','old_aux','old_rank','old_offset','truncated_rank','wrong_order'}
    return dict(project_id='PC-BRANCH-FALSE-ARABIC',run=r,source_lock=gate.LOCK,runtime_pin=gate.RT,
                runtime_sha256=gate.BINARY,guard_checks=numbers,reports=reports,stage_acceptance=False,production_promotion=False)


def main():
    if not __debug__:
        raise RuntimeError('يلزم تفعيل التأكيدات')
    src,prior,folder,out=[Path(v).resolve() for v in sys.argv[1:]]
    with tempfile.TemporaryDirectory() as temp:
        ref=Path(temp)/'prepared'
        os.chdir(src)
        w.prepare(ref,prior)
        data=audit(folder,ref,prior)
    with out.open("x",encoding="utf-8") as target:
        json.dump(data,target,sort_keys=True,indent=2,ensure_ascii=False)
        target.write("\n")


if __name__=='__main__':
    main()
