#!/usr/bin/env python3
"""مسار اختباري مستقل ذو تراكب حسابي مؤقت، لا يستبدل اختبار المصدر الأصلي."""
import json
import os
from pathlib import Path
import re
import resource
import signal
import subprocess
import time

import stage23_new_source_replay as qa
import stage23_guarded_programs as guard

E=qa.E
SINGLE=3208021
DOUBLE=6415885
GUARD_PIN='377a993a9f7257ad88fddc3cb0e52e9d659c05fcd506a1e00dae30a8122cd62f'


def limits():
    resource.setrlimit(resource.RLIMIT_AS,(qa.LIMIT,qa.LIMIT))
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))


def measure(label,program,expected,timeout,heap=None):
    case=E/label
    case.mkdir()
    path=case/'program.false'
    path.write_bytes(program)
    (case/'expected.stdout').write_bytes(expected)
    cmd=['/usr/bin/time','-v','-o',str(case/'time.txt'),'stdbuf','-o0','-e0','upstream/false_int','-e',str(path)]
    start=time.monotonic()
    samples=[]
    with (case/'stdout.txt').open('wb') as out,(case/'stderr.txt').open('wb') as err:
        with subprocess.Popen(cmd,stdout=out,stderr=err,start_new_session=True,preexec_fn=limits) as proc:
            root=Path('/proc')/str(proc.pid)
            while proc.poll() is None:
                elapsed=time.monotonic()-start
                if elapsed>=timeout:
                    try:
                        os.killpg(proc.pid,signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    proc.wait(timeout=5)
                    code=124
                    break
                if heap is not None:
                    try:
                        for child in (root/'task'/str(proc.pid)/'children').read_text().split():
                            info=(Path('/proc')/child/'status').read_text()
                            val=re.search(r'^VmPeak:\s*(\d+)\s+kB$',info,re.M)
                            if val and re.search(r'^Name:\s*false_int$',info,re.M):
                                samples.append([round(elapsed,4),int(val[1])])
                    except (FileNotFoundError,ProcessLookupError):
                        pass
                time.sleep(min(0.05,timeout-elapsed))
            else:
                code=proc.returncode
    elapsed=time.monotonic()-start
    (case/'exit_code.txt').write_text(str(code)+'\n')
    qa.dump(case/'vm.json',samples)
    peak=max([v for _,v in samples],default=0)
    out=(case/'stdout.txt').read_bytes()
    err=(case/'stderr.txt').read_bytes()
    time_path=case/'time.txt'
    raw=time_path.read_text() if time_path.exists() else ''
    rss=re.search(r'Maximum resident set size \(kbytes\):\s*(\d+)',raw)
    rss=int(rss[1]) if rss else 0
    valid=code==0 and out==expected and not err and 0<elapsed<=timeout and 0<rss<=qa.LIMIT//1024
    if heap is not None:
        valid=valid and 0<peak<=qa.LIMIT//1024
    result=dict(label=label,pid=proc.pid,exit_code=code,elapsed_seconds=elapsed,peak_rss_kib=rss,
                peak_vm_kib=peak,timeout_seconds=timeout,address_space_limit_bytes=qa.LIMIT,
                program_sha256=qa.sha(program),stdout_sha256=qa.sha(out),stderr_sha256=qa.sha(err),
                heap_cells=heap if valid else None,passed=valid)
    qa.dump(case/'receipt.json',result)
    print(json.dumps(result),flush=True)
    assert valid,label
    return result


def run(report,prepared):
    size=(E/'token_size.txt').read_text().split()
    assert size==['24','16']
    src=prepared/'guarded'
    assert qa.sha((src/'receipt.json').read_bytes())==GUARD_PIN
    g=json.loads((src/'receipt.json').read_bytes())
    manifest=(src/'overlay/manifest.json').read_bytes()
    assert qa.sha(manifest)==guard.MANIFEST
    report.update(qa_overlay_only=True,original_source_credit=False,token_bytes=int(size[0]))
    for t in json.loads(manifest)['tests']:
        data=(src/'overlay/programs'/t['file']).read_bytes()
        assert qa.sha(data)==t['sha256']
        rec=measure(Path(t['file']).stem,data,t['expectedStdout'].encode(),15)
        report['results'].append(rec)
        qa.dump(E/'receipt.json',report)
    assert len(report['results'])==11
    for name,n in [('single',SINGLE),('double',DOUBLE)]:
        data=(src/(name+'.false')).read_bytes()
        assert qa.sha(data)==g[name+'_sha256']
        expected=b'S23_HEAP_BITS_LSB='+format(n,'b')[::-1].encode()+b';S23_FULL_PATH_OK'
        if name=='double':
            first=report['results'][-1]
            assert first['heap_cells']==SINGLE and 2*SINGLE-157==DOUBLE
            estimate=max(2*SINGLE*24,first['peak_vm_kib']*1024+SINGLE*24)
            seconds=2*first['elapsed_seconds']
            safe=estimate<=qa.LIMIT-256*1024**2 and seconds<=570
            report['projection']=dict(estimated_bytes=estimate,estimated_seconds=seconds,safe=safe)
            qa.dump(E/'receipt.json',report)
            assert safe
            report['double_full_executed']=True
        report['results'].append(measure(name,data,expected,600,n))
        qa.dump(E/'receipt.json',report)
    report['passed']=True
    qa.dump(E/'receipt.json',report)
