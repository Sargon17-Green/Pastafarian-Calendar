"""Fixed inert tree observation; no compiler or calendar authority."""
import json,os,pathlib,subprocess,sys,time
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import win32_backend_v433 as w
from fixture_v433 import environment
from diagnose_accounting_v436 import job_ids,image_name
from deadline_v435 import handle_count

CASES=('original','detached')

def worker(case):
    kw={} if case=='original' else {'creationflags':0x8}
    child=subprocess.Popen([sys.executable,'-I','-S','-B','-c','import time;time.sleep(60)'],**kw)
    print('CHILD '+str(child.pid),flush=True)
    time.sleep(60)


def observe(case,cwd):
    start=time.monotonic();b=None;data=bytearray();old=w.CREATE_FLAGS
    r={'status':'FAIL','case':case,'error':None,'compiler_executed':False,'native_calendar_executed':False,'samples':[],'images':{}}
    def ms():return round((time.monotonic()-start)*1000,3)
    def sample():
        a=b._account();ids=job_ids(b);s=b.snapshot()
        row={'ms':ms(),'total':a.total,'active':a.active,'terminated':a.terminated,'ids':ids,'snapshot':vars(s)}
        r['samples'].append(row)
        for pid in ids['pids']:
            if str(pid) not in r['images']:r['images'][str(pid)]=image_name(b,pid)
        return s,a
    def drain():
        data.extend(b.peek_read(min(4096,4096-len(data)+1)))
        if len(data)>4096:raise OverflowError('output budget')
    try:
        if old!=0x08080404:raise ValueError('baseline flags')
        w.CREATE_FLAGS=0x0008040c
        b=w.Backend([sys.executable,'-I','-S','-B',str(pathlib.Path(__file__).resolve()),'--worker',case],cwd,environment(cwd))
        r['handles_before']=handle_count(b);proof=b.create_suspended();r['root_pid']=b.pid
        if not all(v is True for v in vars(proof).values()):raise ValueError('pre-resume proof')
        sample();b.resume_once()
        while ms()<1200 and len(r['samples'])<512:
            drain();sample();time.sleep(.005)
        r['terminate_ms']=ms();b.terminate_job()
        while ms()<5000 and len(r['samples'])<1024:
            drain();s,a=sample()
            if s.root_exited and s.active==0 and a.active==0 and s.pipe_eof:break
            time.sleep(.005)
        else:raise TimeoutError('cleanup unconfirmed')
        if s.root_exit_code!=0xE433:raise ValueError('termination exit')
        parts=data.decode('ascii').split()
        if len(parts)!=2 or parts[0]!='CHILD' or not parts[1].isdigit():raise ValueError('child marker')
        r['child_pid']=int(parts[1]);r['final_total']=a.total;r['settled_ms']=ms()
        if not {str(b.pid),parts[1]}.issubset(r['images']):raise ValueError('root or child not observed')
        r['status']='OBSERVATION_ONLY'
    except Exception as e:r['error']=type(e).__name__+': '+str(e)
    finally:
        if b is not None:
            try:
                if r['status']!='OBSERVATION_ONLY':b.terminate_job()
                b.close();r['registered_after']=len(b.handles);r['handles_after']=handle_count(b)
                if b.handles:raise ValueError('registered handle residue')
            except Exception as e:r['status']='FAIL';r['cleanup_error']=str(e)
        w.CREATE_FLAGS=old;r['elapsed_ms']=ms();r['output']=data.decode('ascii',errors='replace')
    return r

if __name__=='__main__':
    if os.name!='nt' or len(sys.argv) not in (3,4) or sys.argv[2] not in CASES:raise SystemExit('fixed Windows cases only')
    if sys.argv[1]=='--worker' and len(sys.argv)==3:worker(sys.argv[2]);raise SystemExit(99)
    if sys.argv[1]!='--outer' or len(sys.argv)!=4:raise SystemExit('fixed outer arguments')
    r=observe(sys.argv[2],pathlib.Path(sys.argv[3]).resolve(strict=True));print(json.dumps(r,separators=(',',':')));raise SystemExit(0 if r['status']=='OBSERVATION_ONLY' else 1)
