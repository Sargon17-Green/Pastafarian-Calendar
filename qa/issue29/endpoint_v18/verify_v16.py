"""Strict independent expected-output adjudicator; never reports a mock as Ada."""
from pathlib import Path
import argparse, hashlib, json, os, resource, signal, subprocess, sys, time
P=Path(__file__).resolve().parent

def csv(a): return ','.join(map(str,a))
def contract(c):
    inputs=[csv(c['lengths'])]; outputs=['C '+c['count']]
    for x in c['checks']:
        inputs += ['R '+csv(x['word']), 'U '+x['rank']]
        outputs += ['R '+x['rank'], 'U '+csv(x['word'])]
    return ('\n'.join(inputs)+'\n').encode(), ('\n'.join(outputs)+'\n').encode()
def verify(actual, expected, stderr, code):
    if code!=0 or stderr or actual!=expected: raise ValueError('exit/stderr/byte-exact output mismatch')
def selftest():
    sample={'lengths':[2,2],'count':'2','checks':[{'rank':'1','word':[1,1,2,2]}]}
    _,expected=contract(sample); verify(expected,expected,b'',0)
    lines=expected.splitlines(keepends=True)
    mutations=[(b'',b'',0),(expected+b'\n',b'',0),(expected,b'warning',0),(expected,b'',1),(b''.join(reversed(lines)),b'',0),(expected.replace(b'C 2',b'C 3'),b'',0),(expected.replace(b'R 1',b'R 2'),b'',0),(expected.replace(b'U 1,1,2,2',b'U 1,2,1,2'),b'',0),(expected+lines[-1],b'',0),(b''.join(lines[:-1]),b'',0)]
    for i,(a,e,c) in enumerate(mutations):
        try: verify(a,expected,e,c)
        except ValueError: continue
        raise AssertionError(f'mutant {i} accepted')
    print(f'COMPARATOR_SYNTHETIC_PASS positive=1 rejected={len(mutations)}')
def limit():
    resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824))
    resource.setrlimit(resource.RLIMIT_CPU,(170,170))
def run_one(binary, args, data, expected, folder, timeout):
    folder.mkdir(); (folder/'input.txt').write_bytes(data); (folder/'expected.txt').write_bytes(expected)
    start=time.monotonic(); status='NOT_ACCEPTED'; code=None
    # GNU time measures the child; each invocation owns a distinct process group.
    command=['/usr/bin/time','-f','wall=%e rss_kib=%M exit=%x','-o',str(folder/'resource.txt'),str(binary),*args]
    child=None
    try:
        with (folder/'stdout.txt').open('wb') as o,(folder/'stderr.txt').open('wb') as e, (folder/'input.txt').open('rb') as inp:
            child=subprocess.Popen(command,stdin=inp,stdout=o,stderr=e,preexec_fn=limit,start_new_session=True)
            try:
                code=child.wait(timeout=timeout)
            except BaseException:
                try: os.killpg(child.pid,signal.SIGTERM)
                except ProcessLookupError: pass
                try: child.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    try: os.killpg(child.pid,signal.SIGKILL)
                    except ProcessLookupError: pass
                    child.wait()
                # The time wrapper may have exited on TERM before the worker.
                try: os.killpg(child.pid,signal.SIGKILL)
                except ProcessLookupError: pass
                code=child.returncode
                raise
        verify((folder/'stdout.txt').read_bytes(),expected,(folder/'stderr.txt').read_bytes(),code); status='PASS'
    finally:
        receipt={'status':status,'exit':code,'wall_s':time.monotonic()-start,'input_sha256':hashlib.sha256(data).hexdigest(),'expected_sha256':hashlib.sha256(expected).hexdigest(),'stdout_sha256':hashlib.sha256((folder/'stdout.txt').read_bytes()).hexdigest() if (folder/'stdout.txt').exists() else None}
        (folder/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(folder.name,status,flush=True)
def main():
    p=argparse.ArgumentParser(); p.add_argument('--selftest',action='store_true'); p.add_argument('--binary'); p.add_argument('--evidence'); p.add_argument('--phase',choices=['small','historical','maximum']); a=p.parse_args()
    selftest()
    if a.selftest: return
    if not (a.binary and a.evidence and a.phase): p.error('binary/evidence/phase required')
    binary=Path(a.binary).resolve(); folder=Path(a.evidence).resolve(); folder.mkdir(parents=True,exist_ok=False)
    fixture=json.loads((P/'fixtures.json').read_text()); selected=[c for c in fixture if c['kind']==a.phase]
    deadline=time.monotonic()+1200
    def budget(max_s):
        left=deadline-time.monotonic()-5
        if left<=0: raise TimeoutError('phase deadline exhausted; no new child')
        return min(max_s,left)
    def terminate(signum, frame): raise InterruptedError(f'runner interrupted by signal {signum}')
    signal.signal(signal.SIGTERM,terminate)
    if a.phase=='small': run_one(binary,['--selftest'],b'',b'SELFTEST_PASS 22\n',folder/'api_selftest',budget(60))
    for c in selected:
        i,o=contract(c); run_one(binary,[],i,o,folder/c['id'],budget(175))
    print(f'ADA_COMPONENT_PHASE_PASS {a.phase} families={len(selected)} rank_unrank_pairs={sum(len(c["checks"]) for c in selected)}',flush=True)
if __name__=='__main__': main()
