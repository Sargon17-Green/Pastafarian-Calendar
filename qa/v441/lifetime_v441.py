"""Fixed inert nested Job lifetime fixtures. No compiler authority."""
import ctypes as C
import json,os,pathlib,sys,time
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import win32_backend_v433 as w
from fixture_v433 import environment
from diagnose_accounting_v436 import job_ids
from deadline_v435 import handle_count
from lifetime_gate_v440 import adjudicate,EvidenceError

CASES=('normal','stalled_supervisor_with_child')


def worker(case,cwd):
    w.CREATE_FLAGS=0x0008040c
    duration='1.5' if case=='normal' else '60'
    b=w.Backend([sys.executable,'-I','-S','-B','-c','import time;time.sleep('+duration+')'],cwd,environment(cwd))
    try:
        proof=b.create_suspended()
        if not all(v is True for v in vars(proof).values()):raise RuntimeError('inner membership')
        print('CHILD '+str(b.pid),flush=True)
        b.resume_once()
        if case!='normal':time.sleep(60);return 99
        end=time.monotonic()+5
        while time.monotonic()<end:
            s=b.snapshot()
            if s.root_exited and s.active==0 and s.pipe_eof:
                if s.root_exit_code!=0:raise RuntimeError('child exit')
                return 0
            time.sleep(.005)
        raise TimeoutError('inner normal deadline')
    finally:
        try:b.terminate_job()
        finally:b.close()


def retain(b,pid):
    a=b.api;op=a.dll.OpenProcess;op.restype=w.H;op.argtypes=[w.D,w.B,w.D]
    h=b._put('observed_child',a.check(op(0x101000,0,pid),'OpenProcess child'))
    member=w.B();a.check(a.IsProcessInJob(h,b.handles['job'],C.byref(member)),'child membership')
    if not member.value or b._inherit('observed_child'):raise RuntimeError('child membership or inheritance')
    return verify_image(b,h)


def verify_image(b,h):
    a=b.api;query=a.dll.QueryFullProcessImageNameW;query.restype=w.B;query.argtypes=[w.H,w.D,C.c_wchar_p,C.POINTER(w.D)]
    buf=C.create_unicode_buffer(2048);n=w.D(len(buf));a.check(query(h,0,buf,C.byref(n)),'process image')
    if buf.value.casefold()!=sys.executable.casefold():raise RuntimeError('unexpected process image')
    return buf.value


def exit_evidence(b,h):
    wait=b.api.WaitForSingleObject(h,0)
    if wait==w.WAIT_TIMEOUT:return False,None
    if wait!=w.WAIT_OBJECT_0:raise RuntimeError('unexpected process wait')
    code=w.D();b.api.check(b.api.GetExitCodeProcess(h,C.byref(code)),'process exit code')
    return True,code.value


def outer(case,cwd):
    start=time.monotonic();cutoff=start+28;end=start+30;b=None;out=bytearray();seen=set()
    r={'case':case,'status':'FAIL','error':None,'compiler_executed':False,'native_calendar_executed':False,'cold':True,'warmup':False,'controller_independent':True,'strict_v435_status':'FAIL','strict_v435_scope':'historical V439 cold receipts; not rerun here','termination_requested':False,'samples':[]}
    def ms():return round((time.monotonic()-start)*1000,3)
    def sample():
        data=b.peek_read(min(4096,4096-len(out)+1));out.extend(data)
        if len(out)>4096:raise OverflowError('fixture output budget')
        ids=job_ids(b)['pids'];seen.update(ids)
        if len(seen)>2:raise ValueError('unexpected process count')
        if 'observed_child' not in b.handles:
            for pid in ids:
                if pid!=b.pid:r['child_pid']=pid;r['child_image']=retain(b,pid);r['child_identity_verified']=True
        s=b.snapshot();a=b._account()
        row={'ms':ms(),'active':a.active,'total':a.total,'root_exited':s.root_exited,'pipe_eof':s.pipe_eof,'ids':ids}
        if len(r['samples'])>=7000:raise ValueError('sample budget')
        r['samples'].append(row)
        return s,a
    try:
        w.CREATE_FLAGS=0x0008040c
        b=w.Backend([sys.executable,'-I','-S','-B',str(pathlib.Path(__file__).resolve()),'--worker',case,str(cwd)],cwd,environment(cwd))
        r['outer_count_before']=handle_count(b);proof=b.create_suspended();a=b._account()
        r.update(outer_job_kill_on_close=b._limits()==w.KILL_ON_CLOSE,outer_job_noninheritable=not b._inherit('job'),membership_before_resume=all(v is True for v in vars(proof).values()),initial_active=a.active,initial_total=a.total,supervisor_pid=b.pid)
        r['supervisor_image']=verify_image(b,b.handles['process']);r['supervisor_identity_verified']=True
        if not r['membership_before_resume'] or a.active!=1 or a.total!=1:raise RuntimeError('outer creation proof')
        seen.add(b.pid);b.resume_once()
        while True:
            now=time.monotonic()
            if now>=end:raise TimeoutError('cleanup deadline')
            if now>=cutoff and not r['termination_requested']:
                r['termination_request_ms']=ms();r['termination_requested']=True;b.terminate_job()
            s,a=sample()
            if s.root_exited and s.active==0 and a.active==0 and s.pipe_eof:
                r.update(settled_ms=ms(),active_final=a.active,total_final=a.total,pipe_eof=s.pipe_eof,supervisor_signaled=s.root_exited,supervisor_exit_code=s.root_exit_code);break
            time.sleep(min(.005,max(0,(end if r['termination_requested'] else cutoff)-time.monotonic())))
        if 'observed_child' not in b.handles:raise RuntimeError('child handle not retained')
        sig,code=exit_evidence(b,b.handles['observed_child']);r.update(child_signaled=sig,child_exit_code=code,child_exit_verified=sig and code==0)
        if out.decode('ascii').split()!=['CHILD',str(r['child_pid'])]:raise ValueError('child marker mismatch')
        r['status']='OBSERVATION_ONLY'
    except Exception as e:r['error']=type(e).__name__+': '+str(e)
    finally:
        if b is not None:
            try:
                if r['status']!='OBSERVATION_ONLY':b.terminate_job()
                b.close();r['outer_registered_handles_after']=len(b.handles);r['outer_count_after']=handle_count(b)
            except Exception as e:r['status']='FAIL';r['close_error']=str(e)
        r['observed_pids']=sorted(seen);r['elapsed_ms']=ms();r['output']=out.decode('ascii',errors='replace')
        try:
            if r['status']!='OBSERVATION_ONLY':raise EvidenceError('observation failed')
            r['gate']=adjudicate(r)
        except EvidenceError as e:r['gate']={'status':'NOT_ACCEPTED','reason':str(e),'compiler_authority':False}
    return r

if __name__=='__main__':
    if os.name!='nt' or len(sys.argv)!=4 or sys.argv[2] not in CASES:raise SystemExit('fixed Windows cases only')
    cwd=pathlib.Path(sys.argv[3]).resolve(strict=True)
    if sys.argv[1]=='--worker':raise SystemExit(worker(sys.argv[2],cwd))
    if sys.argv[1]!='--outer':raise SystemExit('fixed arguments')
    r=outer(sys.argv[2],cwd);print(json.dumps(r,separators=(',',':')));raise SystemExit(0 if r['status']=='OBSERVATION_ONLY' else 1)
