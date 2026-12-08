"""Fixed integrated inert debugger/Job fixtures. No compiler entry point."""
import ctypes as C, hashlib, json, os, pathlib, sys, time
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import debug_adapter_v446 as d
import win32_backend_v433 as w
from fixture_v433 import environment
from query_type_v439 import Observer,TypeQuery
from residual_gate_v442 import ALLOW,FIELDS,indexed
from diagnose_accounting_v436 import job_ids
from lifetime_v441 import verify_image,exit_evidence
CASES=('normal','unknown','overflow','stall')
LIMIT=262144
PINS={
'python.exe':(104952,d.PYHASH),
'vcruntime140.dll':(120400,'052ad6a20d375957e82aa6a3c441ea548d89be0981516ca7eb306e063d5027f4'),
'python312.dll':(6945272,'9a0e3435aaa680d868150f87ab3e388ad2eebc22f87e036155c7b4eda8cd2120'),
'ntdll.dll':(2141680,'a0e40b2c09fc47964f7802bebfcd0b2136bfb80b9f833a62b68651b44b003380'),
'kernel32.dll':(807832,'0e4ee4797cf4cf19999be4ee4dd89c1fc928c8641c76db37a3340be57ebede00'),
'kernelbase.dll':(3679592,'45fed3fc0b4073c037e80ff26757138ffd249a6df2000867e234e3bf860d4e8b'),
'ucrtbase.dll':(1149616,'d06d0a421398fb663c6c49586e09774143460fdb1dce489aa9844846b9398555'),
'ws2_32.dll':(524416,'51b6bf808e617f9532459305bc958da43e5b4ce3c1b32ce3cabf7c37fb307ea4'),
'rpcrt4.dll':(1216304,'d5a1939f68a42eb012e4e08f71afcb48d76ccee6228eab6b2efb345849eb4ca8'),
'version.dll':(51152,'554de4c9c64cba19bb3437ede1d3688f3d020285a182161658779b8b34614306'),
'bcrypt.dll':(182640,'0e326cfcb99600eedaa8ce4282f76b6b4c239b17726a8e55a821b0e875142e5b'),
'msvcrt.dll':(691128,'dde047f12a6b954773284e058631d9939ed1ef1d0f853d4343c320774129ab6e'),
'advapi32.dll':(757768,'cb059b6986e8bb6dea28c189c24be1f52435636e36d2616155b775d914e1a9b8'),
'sechost.dll':(711968,'6758dbbde6b79d55e76943764dc051302f1effcd56bef158bcbc55cd2dcd2978'),
'bcryptprimitives.dll':(549424,'d1367e86521a6688172bc12776c5a404d0f2e9b11e0f97f3c98240970e0a2b8e'),
'kernel.appcore.dll':(104784,'2dc22b4427bd7d73ebbe8f065c6be888c2b4c8557bb4e28f557232058803c6bf')}
PY_NAMES={'python.exe','vcruntime140.dll','python312.dll'}
def need(ok,msg):
    if not ok:raise ValueError(msg)
def pin(row,case):
    p=pathlib.PureWindowsPath(row['path']);name=p.name.casefold()
    root=pathlib.PureWindowsPath(d.PYTHON).parent if name in PY_NAMES else pathlib.PureWindowsPath(r'C:\Windows\System32')
    need(p.parent==root and name in PINS,'UNKNOWN_IMAGE')
    need(row['file_handle_evidence'] and row['file_identity_stable'] and (row['size'],row['sha256'])==PINS[name],'PIN_DRIFT')
    if case=='unknown' and name=='ntdll.dll':raise ValueError('UNKNOWN_IMAGE')
def residual(o,q,base):
    after=o.snapshot();a=indexed(base);b=indexed(after)
    queries=[q.type(h) for h in sorted(b.keys()-a.keys())]
    again=o.snapshot();ok=(b==indexed(again) and a.keys()<=b.keys() and all(a[k]==b[k] for k in a) and len(queries)==3 and {x['type'] for x in queries}==set(ALLOW))
    if ok:ok=all(x['ntstatus']=='00000000' and tuple(b[x['handle']][k] for k in FIELDS)+(x['returned'],)==ALLOW[x['type']] for x in queries)
    return {'after':after,'queries':queries,'after_query':again,'profile_match':ok}
def worker(case,cwd):
    start=time.monotonic();b=None;m=None;pending=None;data=bytearray();old=w.CREATE_FLAGS
    r={'case':case,'status':'FAIL','error':None,'events':[],'continues':[],'cleanup_events':[],'compiler_executed':False,'native_executed':False}
    def drain():
        chunk=b.peek_read(min(4096,LIMIT-len(data)+1))
        if len(chunk)+len(data)>LIMIT:
            data.extend(chunk[:LIMIT-len(data)]);r['overflow_observed']=True;r['overflow_active']=not b.snapshot().root_exited
            raise ValueError('OUTPUT_OVERFLOW')
        data.extend(chunk)
    def cont(e,status):
        b.api.check(m.cont(e.pid,e.tid,status),'ContinueDebugEvent');r['continues'].append([e.code,e.pid,e.tid,status])
    try:
        o=Observer();q=TypeQuery();r['baseline1']=o.snapshot();r['baseline2']=o.snapshot();need(indexed(r['baseline1'])==indexed(r['baseline2']),'baseline drift')
        w.CREATE_FLAGS=0x0008040d
        src="import time;print('DEBUG_FIXTURE',flush=True);time.sleep(.5)" if case!='overflow' else "import sys,time;sys.stdout.buffer.write(b'x'*262145);sys.stdout.buffer.flush();time.sleep(60)"
        b=w.Backend([d.PYTHON,'-I','-S','-B','-c',src],cwd,environment(cwd));m=d.Monitor(b,start+23)
        proof=b.create_suspended();need(all(vars(proof).values()),'creation proof');r['pid']=b.pid
        b.api.check(m.kill_on_exit(1),'debugger kill-on-exit');seq=d.Sequence(b.pid);b.resume_once()
        while time.monotonic()<start+23 and len(r['events'])<512:
            drain();e=d.Event()
            if not m.wait(C.byref(e),5):
                need(C.get_last_error()==121,'debug wait failure');continue
            pending=e;row=m.observe(e);r['events'].append(row)
            if e.code in (3,6):pin(row,case)
            seq.accept(row)
            if case=='stall' and e.code==1:
                print('STALL '+str(b.pid),flush=True);time.sleep(60);raise RuntimeError('stall escaped')
            cont(e,0x10002);pending=None
            if seq.exit is not None:break
        else:raise TimeoutError('stream bound')
        need(seq.exit==0 and case=='normal','unexpected normal exit')
        while time.monotonic()<start+24:
            drain();s=b.snapshot()
            if s.root_exited and s.active==0 and s.pipe_eof:break
            time.sleep(.002)
        else:raise TimeoutError('normal cleanup')
        need(s.root_exit_code==0 and data.strip()==b'DEBUG_FIXTURE','normal output')
        r['status']='OBSERVED_NORMAL'
    except Exception as ex:
        r['error']=type(ex).__name__+': '+str(ex)
        if b is not None and m is not None:
            try:
                b.terminate_job()
                if pending is not None:cont(pending,0x80010001 if pending.code==1 else 0x10002);pending=None
                end=min(start+25,time.monotonic()+2)
                while time.monotonic()<end:
                    e=d.Event()
                    if m.wait(C.byref(e),5):
                        if e.code in (3,6) and e.data[0]:b.api.check(b.api.CloseHandle(e.data[0]),'cleanup image close');m.closed.append(e.data[0])
                        cont(e,0x80010001 if e.code==1 else 0x10002);r['cleanup_events'].append([e.code,e.pid,e.tid])
                    # Discard excess only during failure cleanup; never admit it as output.
                    b.peek_read(4096);s=b.snapshot()
                    if s.root_exited and s.active==0 and s.pipe_eof:break
                else:raise TimeoutError('reject cleanup')
                need(any(x[0]==5 and x[1]==b.pid for x in r['cleanup_events']) and s.root_exit_code!=0,'terminal event or forced exit')
                if case=='unknown' and r['error']=='ValueError: UNKNOWN_IMAGE' and not data:r['status']='OBSERVED_UNKNOWN_REJECTION'
                if case=='overflow' and r['error']=='ValueError: OUTPUT_OVERFLOW' and r.get('overflow_active') and len(data)==LIMIT:r['status']='OBSERVED_ACTIVE_OVERFLOW'
            except Exception as e:r['cleanup_error']=str(e)
    finally:
        if b is not None:
            try:r['final']=vars(b.snapshot());b.close();r['owned_after']=len(b.handles)
            except Exception as e:r['status']='FAIL';r['close_error']=str(e)
        w.CREATE_FLAGS=old
        r['elapsed_ms']=round((time.monotonic()-start)*1000,3);r['output_bytes']=len(data);r['output_sha256']=hashlib.sha256(data).hexdigest();r['file_closes']=len(m.closed) if m else 0
        if 'baseline2' in r:
            try:r['residual']=residual(o,q,r['baseline2'])
            except Exception as e:r['residual_error']=str(e)
    return r
def outer(case,cwd):
    start=time.monotonic();b=None;old=w.CREATE_FLAGS;out=bytearray();members={};r={'case':case,'status':'FAIL','error':None,'compiler_executed':False,'native_executed':False,'pid':os.getpid(),'observed':{},'exits':{},'ledger':[]}
    def ms():return round((time.monotonic()-start)*1000,3)
    class Tracked(w.Backend):
        def _put(self,n,h):
            v=super()._put(n,h);r['ledger'].append(['put',n,v]);return v
        def _close(self,n):
            h=self.handles.get(n);super()._close(n)
            if h is not None:r['ledger'].append(['close',n,h])
    try:
        o=Observer();q=TypeQuery();r['baseline1']=o.snapshot();r['baseline2']=o.snapshot();need(indexed(r['baseline1'])==indexed(r['baseline2']),'baseline drift')
        w.CREATE_FLAGS=0x0008040c
        b=Tracked([d.PYTHON,'-I','-S','-B',str(pathlib.Path(__file__).resolve()),'--worker',case,str(cwd)],cwd,environment(cwd))
        proof=b.create_suspended();need(all(vars(proof).values()) and b._limits()==0x2000 and not b._inherit('job'),'outer creation')
        members[b.pid]=b.handles['process'];r['observed'][str(b.pid)]=verify_image(b,members[b.pid]);b.resume_once()
        while ms()<28000:
            if ms()>=25000 and 'kill_ms' not in r:r['kill_ms']=ms();b.terminate_job()
            out.extend(b.peek_read(min(4096,131072-len(out)+1)));need(len(out)<=131072,'receipt cap')
            for pid in job_ids(b)['pids']:
                if pid in members:continue
                need(len(members)<2,'unexpected child')
                a=b.api;op=a.dll.OpenProcess;op.restype=w.H;op.argtypes=[w.D,w.B,w.D]
                h=b._put('member',a.check(op(0x101000,0,pid),'OpenProcess'));member=w.B();a.check(a.IsProcessInJob(h,b.handles['job'],C.byref(member)),'member check');need(member.value and not b._inherit('member'),'member proof')
                members[pid]=h;r['observed'][str(pid)]=verify_image(b,h)
            s=b.snapshot();a=b._account()
            if s.root_exited and s.active==0 and a.active==0 and s.pipe_eof:
                r.update(final=vars(s),total=a.total,settled_ms=ms());break
            time.sleep(.002)
        else:raise TimeoutError('outer cleanup')
        r['exits']={str(p):list(exit_evidence(b,h)) for p,h in members.items()};need(all(v[0] for v in r['exits'].values()),'retained process wait')
        need(a.total==2 and len(members)==2,'exact process coverage')
        if case=='stall':
            parts=out.decode('ascii').split();need(len(parts)==2 and parts[0]=='STALL' and int(parts[1]) in members and int(parts[1])!=b.pid,'stall marker')
            need(25000<=r['kill_ms']<=25050 and all(v[1]!=0 for v in r['exits'].values()),'stall termination')
            r['marker']=parts;r['status']='OBSERVED_STALL'
        else:
            need('kill_ms' not in r and s.root_exit_code==0,'worker failure')
            r['worker']=json.loads(out)
            expected={'normal':'OBSERVED_NORMAL','unknown':'OBSERVED_UNKNOWN_REJECTION','overflow':'OBSERVED_ACTIVE_OVERFLOW'}[case]
            need(r['worker']['status']==expected and r['worker']['pid'] in members and r['worker']['owned_after']==0,'worker receipt')
            r['status']='OBSERVATION_ONLY'
    except Exception as e:r['status']='FAIL';r['error']=type(e).__name__+': '+str(e);r['partial_output']=out.decode('ascii',errors='replace')[:131072]
    finally:
        if b is not None:
            try:
                if r['status']=='FAIL':b.terminate_job()
                b.close();r['owned_after']=len(b.handles)
            except Exception as e:r['status']='FAIL';r['close_error']=str(e)
        w.CREATE_FLAGS=old
        if 'baseline2' in r:
            try:r['residual']=residual(o,q,r['baseline2'])
            except Exception as e:r['residual_error']=str(e)
        r['elapsed_ms']=ms()
    return r
if __name__=='__main__':
    if os.name!='nt' or len(sys.argv)!=4 or sys.argv[2] not in CASES:raise SystemExit('fixed inert fixtures only')
    mode,case,root=sys.argv[1:];cwd=pathlib.Path(root).resolve(strict=True)
    if mode=='--worker':
        result=worker(case,cwd);print(json.dumps(result,separators=(',',':')));raise SystemExit(0 if result['status'].startswith('OBSERVED_') else 1)
    if mode!='--outer':raise SystemExit('fixed mode')
    result=outer(case,cwd);print(json.dumps(result,separators=(',',':')));raise SystemExit(0 if result['status'] in ('OBSERVATION_ONLY','OBSERVED_STALL') else 1)
