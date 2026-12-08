"""Fixed inert accounting observation; no compiler/calendar execution or acceptance."""
import ctypes as C
import json,os,pathlib,sys,time
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from win32_backend_v433 import Backend,D,S,ACCOUNT,H,B
from fixture_v433 import environment
from deadline_v435 import handle_count

class PID_LIST(C.Structure):
    _fields_=[('assigned',D),('listed',D),('ids',S*16)]


def decode_ids(value,returned):
    if not 0<=value.listed<=min(16,value.assigned):raise ValueError('process ID list bound')
    pids=list(value.ids)[:value.listed]
    if any(p<=0 for p in pids) or len(set(pids))!=len(pids):raise ValueError('invalid PID list')
    return {'assigned':value.assigned,'listed':value.listed,'pids':pids,'returned_bytes':returned}


def job_ids(backend):
    a=backend.api;value=PID_LIST();returned=D()
    a.check(a.QueryInformationJobObject(backend.handles['job'],3,C.byref(value),C.sizeof(value),C.byref(returned)),'Query job process ID list')
    return decode_ids(value,returned.value)


def image_name(backend,pid):
    a=backend.api;op=a.dll.OpenProcess;op.restype=H;op.argtypes=[D,B,D]
    query=a.dll.QueryFullProcessImageNameW;query.restype=B;query.argtypes=[H,D,C.c_wchar_p,C.POINTER(D)]
    h=op(0x1000,0,pid)
    if not h:return {'error':C.get_last_error(),'stage':'open'}
    try:
        buf=C.create_unicode_buffer(2048);n=D(len(buf))
        if not query(h,0,buf,C.byref(n)):return {'error':C.get_last_error(),'stage':'query'}
        return {'image':buf.value}
    finally:a.check(a.CloseHandle(h),'CloseHandle diagnostic process')


def probe(case,cwd):
    start=time.monotonic();result={'case':case,'status':'OBSERVATION_ONLY','samples':[],'phases':[],'images':{},'error':None,'compiler_executed':False,'native_calendar_executed':False}
    b=None;data=bytearray()
    def elapsed():return round((time.monotonic()-start)*1000,3)
    def phase(name):result['phases'].append({'name':name,'ms':elapsed(),'host_handle_count':handle_count(b),'registered_handles':dict(b.handles)})
    def sample(name):
        a=b._account();ids=job_ids(b);s=b.snapshot()
        row={'name':name,'ms':elapsed(),'account_bytes':bytes(a).hex(),'account_size':C.sizeof(ACCOUNT),'account_fields':{n:getattr(a,n) for n,_ in ACCOUNT._fields_},'job_ids':ids,'snapshot':vars(s)}
        result['samples'].append(row)
        for pid in ids['pids']:
            if str(pid) not in result['images']:result['images'][str(pid)]=image_name(b,pid)
        return s
    try:
        args=[sys.executable,'-I','-S','-B']
        if case=='fast':args += [str(pathlib.Path(__file__).with_name('deadline_v435.py')),'--worker','normal'];expected=b'NORMAL'
        elif case=='slow':args += ['-c',"import time;print('ACCOUNTING',flush=True);time.sleep(0.25)"];expected=b'ACCOUNTING'
        else:raise ValueError('case')
        b=Backend(args,cwd,environment(cwd))
        phase('before_create');phase('before_create_repeat');proof=b.create_suspended();result['proof']=vars(proof);result['root_pid']=b.pid;phase('after_create');sample('suspended')
        if not all(v is True for v in vars(proof).values()):raise RuntimeError('pre-resume proof')
        b.resume_once();phase('after_resume')
        while time.monotonic()-start<5 and len(result['samples'])<2048:
            data.extend(b.peek_read(min(4096,4096-len(data)+1)))
            if len(data)>4096:raise OverflowError('output budget')
            s=sample('poll')
            if s.root_exited and s.active==0 and s.pipe_eof:
                phase('settled');sample('settled');break
            time.sleep(.001)
        else:raise TimeoutError('diagnostic observation deadline')
        if s.root_exit_code!=0 or data.strip()!=expected:raise ValueError('fixture output')
    except Exception as e:
        result['status']='FAIL';result['error']=type(e).__name__+': '+str(e)
        if b is not None:
            try:b.terminate_job()
            except Exception as e:result['termination_error']=str(e)
    finally:
        if b is not None:
            try:
                b.close();phase('after_close');phase('after_close_repeat')
                if b.handles:raise RuntimeError('registered handles remain')
            except Exception as e:result['status']='FAIL';result['close_error']=str(e)
        result['elapsed_ms']=elapsed();result['output']=data.decode('ascii',errors='replace')
    return result

if __name__=='__main__':
    if os.name!='nt' or len(sys.argv)!=3 or sys.argv[1] not in ('fast','slow'):raise SystemExit('fixed Windows diagnostic only')
    result=probe(sys.argv[1],pathlib.Path(sys.argv[2]).resolve(strict=True));print(json.dumps(result,separators=(',',':')));raise SystemExit(0 if result['status']=='OBSERVATION_ONLY' else 1)
