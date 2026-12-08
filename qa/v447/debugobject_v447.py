"""Focused same-controller DebugObject observation, no compiler authority."""
import ctypes as C,json,os,pathlib,sys,time
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import integrated_v447 as i
from query_type_v439 import Observer,TypeQuery
from residual_gate_v442 import indexed
def need(v,m):
    if not v:raise ValueError(m)
def observe(root):
    start=time.monotonic();r={'status':'FAIL','error':None,'pid':os.getpid(),'compiler_executed':False,'native_executed':False,'snapshots':{},'runs':[],'calls':[]}
    oldb=i.w.Backend;oldm=i.d.Monitor
    def guard():need(time.monotonic()-start<12,'diagnostic budget')
    def snap(label):
        guard();s=o.snapshot();r['snapshots'][label]=s;return indexed(s)
    def hook(fn,name):
        def f(*args):
            guard();n=len(r['calls']);before='call'+str(n)+'_before';after='call'+str(n)+'_after'
            old=C.get_last_error()
            try:snap(before)
            finally:C.set_last_error(old)
            try:return fn(*args)
            finally:
                error=C.get_last_error()
                try:
                    snap(after);r['calls'].append({'name':name,'before':before,'after':after,'last_error':error})
                finally:C.set_last_error(error)
        return f
    class TraceBackend(oldb):
        def __init__(self,*a):
            super().__init__(*a);self.api.CreateProcessW=hook(self.api.CreateProcessW,'CreateProcessW')
    class TraceMonitor(oldm):
        def __init__(self,*a):
            super().__init__(*a);self.kill_on_exit=hook(self.kill_on_exit,'DebugSetProcessKillOnExit')
            first=self.wait;traced=hook(first,'WaitForDebugEvent:first')
            def once(*args):
                self.wait=first;return traced(*args)
            self.wait=once
    try:
        o=Observer();q=TypeQuery();a=snap('baseline1');b=snap('baseline2');need(a==b,'baseline drift')
        i.w.Backend=TraceBackend;i.d.Monitor=TraceMonitor
        for n,case in enumerate(('normal','unknown'),1):
            guard();cwd=root/str(n);cwd.mkdir()
            w=i.worker(case,cwd);r['runs'].append(w)
            need(w['status']==('OBSERVED_NORMAL' if n==1 else 'OBSERVED_UNKNOWN_REJECTION'),'worker observation')
            t=snap('after'+str(n));added=set(t)-set(b)
            need(len(added)<=16,'residual budget')
            r['queries'+str(n)]=[q.type(h) for h in sorted(added)]
            need(t==snap('after_query'+str(n)),'observer drift')
        r['status']='OBSERVATION_ONLY'
    except Exception as e:r['error']=type(e).__name__+': '+str(e)
    finally:i.w.Backend=oldb;i.d.Monitor=oldm
    r['elapsed_ms']=round((time.monotonic()-start)*1000,3);return r
if __name__=='__main__':
    if os.name!='nt' or len(sys.argv)!=2:raise SystemExit('fixed Windows observation only')
    r=observe(pathlib.Path(sys.argv[1]).resolve(strict=True));print(json.dumps(r,separators=(',',':')));raise SystemExit(0 if r['status']=='OBSERVATION_ONLY' else 1)
