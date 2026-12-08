"""Fixed inert external deadline fixtures; no compiler or calendar execution."""
import ctypes as C
import json
import os
import pathlib
import subprocess
import sys
import time

sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from win32_backend_v433 import Backend,D,H,B,WAIT_OBJECT_0
from fixture_v433 import environment

CASES=('normal','stalled_worker','stalled_tree')
CUTOFF=28.0
LIMIT=30.0


def worker(case):
    if case=='normal':
        print('NORMAL',flush=True)
        return 0
    if case=='stalled_tree':
        p=subprocess.Popen([sys.executable,'-I','-S','-B','-c','import time;time.sleep(60)'])
        print('CHILD '+str(p.pid),flush=True)
    else:
        print('STALL',flush=True)
    time.sleep(60)
    return 99


def handle_count(backend):
    a=backend.api
    a.dll.GetCurrentProcess.restype=H
    a.dll.GetCurrentProcess.argtypes=[]
    f=a.dll.GetProcessHandleCount
    f.restype=B;f.argtypes=[H,C.POINTER(D)]
    count=D();a.check(f(a.dll.GetCurrentProcess(),C.byref(count)),'GetProcessHandleCount')
    return count.value


def outer(case,cwd):
    start=time.monotonic();cutoff=start+CUTOFF;deadline=start+LIMIT
    receipt={'case':case,'status':'FAIL','compiler_executed':False,'native_calendar_executed':False,'cutoff_ms':28000,'deadline_ms':30000,'samples':{},'error':None}
    backend=None;output=bytearray();terminated=False
    def stamp():return round((time.monotonic()-start)*1000,3)
    def sample(name):
        s=backend.snapshot();a=backend._account()
        receipt['samples'][name]={'ms':stamp(),'root_exited':s.root_exited,'root_exit_code':s.root_exit_code,'pipe_eof':s.pipe_eof,'snapshot_active':s.active,'active':a.active,'total':a.total,'terminated':a.terminated}
        return s,a
    def drain():
        data=backend.peek_read(min(4096,4096-len(output)+1))
        if len(output)+len(data)>4096:raise OverflowError('fixture output cap')
        output.extend(data)
    def settled(s,a):return s.root_exited and s.active==0 and a.active==0 and s.pipe_eof
    try:
        backend=Backend([sys.executable,'-I','-S','-B',str(pathlib.Path(__file__).resolve()),'--worker',case],cwd,environment(cwd))
        receipt['handles_before']=handle_count(backend)
        proof=backend.create_suspended()
        if not all(v is True for v in vars(proof).values()):raise RuntimeError('pre-resume proof')
        s,a=sample('suspended')
        if a.total!=1 or a.active!=1 or s.root_exited or time.monotonic()>=cutoff:raise RuntimeError('suspended state')
        receipt['root_pid']=backend.pid;backend.resume_once();receipt['resume_ms']=stamp()
        while time.monotonic()<cutoff:
            drain();s,a=sample('last_before_cutoff')
            if settled(s,a):
                if case!='normal' or s.root_exit_code!=0 or output!=b'NORMAL\n' and output!=b'NORMAL\r\n':raise RuntimeError('unexpected early exit')
                sample('settled');break
            time.sleep(min(.005,max(0,cutoff-time.monotonic())))
        else:
            receipt['termination_request_ms']=stamp();backend.terminate_job();terminated=True;receipt['termination_return_ms']=stamp()
            while time.monotonic()<deadline:
                drain();s,a=sample('last_cleanup')
                if settled(s,a):sample('settled');break
                time.sleep(min(.005,max(0,deadline-time.monotonic())))
        final=receipt['samples'].get('settled')
        if not final or final['ms']>=30000 or time.monotonic()>=deadline:raise TimeoutError('cleanup not confirmed before deadline')
        if case=='normal':
            if terminated or final['root_exit_code']!=0 or final['total']!=1:raise RuntimeError('normal accounting')
        else:
            if not terminated or final['root_exit_code']!=0xE433 or final['total']!=(2 if case=='stalled_tree' else 1):raise RuntimeError('termination accounting')
            if case=='stalled_tree' and not output.startswith(b'CHILD '):raise RuntimeError('child marker absent')
            if case=='stalled_worker' and output.strip()!=b'STALL':raise RuntimeError('stall marker absent')
        receipt['status']='FIXTURE_PASS_ONLY'
    except Exception as e:
        receipt['error']=type(e).__name__+': '+str(e)
    finally:
        if backend is not None:
            if receipt['status']!='FIXTURE_PASS_ONLY':
                try:backend.terminate_job()
                except Exception as e:receipt['cleanup_error']=str(e)
            try:
                backend.close();receipt['registered_handles_after']=len(backend.handles);receipt['handles_after']=handle_count(backend)
                if receipt['handles_after']!=receipt.get('handles_before') or receipt['registered_handles_after']!=0:raise RuntimeError('handle count drift')
            except Exception as e:receipt['status']='FAIL';receipt['close_error']=str(e)
        receipt['elapsed_ms']=stamp();receipt['output']=output.decode('ascii',errors='replace')
        if receipt['elapsed_ms']>=30000:receipt['status']='FAIL'
    return receipt


if __name__=='__main__':
    if os.name!='nt' or len(sys.argv) not in (3,4) or sys.argv[2] not in CASES:raise SystemExit('fixed Windows fixtures only')
    if sys.argv[1]=='--worker' and len(sys.argv)==3:raise SystemExit(worker(sys.argv[2]))
    if sys.argv[1]!='--outer' or len(sys.argv)!=4:raise SystemExit('fixed outer arguments only')
    cwd=pathlib.Path(sys.argv[3]).resolve(strict=True)
    result=outer(sys.argv[2],cwd);print(json.dumps(result));raise SystemExit(0 if result['status']=='FIXTURE_PASS_ONLY' else 1)
