"""Fixed inert outer-controller stall fixture; no compiler authority."""
import ctypes as C
import json,os,pathlib,sys,time
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import lifetime_v441 as life
from diagnose_accounting_v436 import job_ids
from query_type_v439 import Observer,TypeQuery
from residual_gate_v442 import ALLOW,FIELDS,indexed,need,PYTHON

CUTOFF=25.0
LIMIT=28.0
NAMES={'job','read','write','stdin','stdin_writer','process','thread','member1','member2'}

def evaluate(r,disposal=None):
    need(r['status']=='OBSERVATION_ONLY' and r['error'] is None,'observation')
    need(r['compiler_executed'] is False and r['native_calendar_executed'] is False,'scope')
    need(r['proof'] is True and r['job_flags']==0x2000 and r['job_inheritable'] is False,'creation')
    ids=r['pids'];need(len(ids)==len(set(ids))==3 and set(ids)==set(r['exits'])==set(r['images']),'identity coverage')
    need(all(v.casefold()==PYTHON.casefold() for v in r['images'].values()),'images')
    need(r['marker'].split()==['CONTROLLER_STALL',str(r['inner_pid']),str(r['leaf_pid'])] and set(map(str,(r['controller_pid'],r['inner_pid'],r['leaf_pid'])))==set(ids),'stall marker')
    need(r['total']==3 and r['active']==0 and r['pipe_eof'] is True and all(v==[True,0xe433] for v in r['exits'].values()),'termination')
    need(25000<=r['kill_ms']<=25050 and r['kill_ms']<=r['settled_ms']<=r['elapsed_ms']<28000,'deadline')
    a,b,c,d=[indexed(r['snapshots'][n]) for n in ('base1','base2','after','after_query')]
    need(a==b and c==d and b.keys()<=c.keys() and all(b[k]==c[k] for k in b),'snapshot drift')
    added={h:c[h] for h in c.keys()-b.keys()};need(len(added)==3,'residual count')
    qs=r['queries'];need(len(qs)==3 and {x['handle'] for x in qs}==set(added) and {x['type'] for x in qs}==set(ALLOW),'residual coverage')
    for x in qs:need(x['ntstatus']=='00000000' and tuple(added[x['handle']][k] for k in FIELDS)+(x['returned'],)==ALLOW[x['type']],'residual signature')
    live={};used=set();names=set();events=r['ledger'];need(len(events)==18,'ledger size')
    for op,n,h in events:
        need(type(h) is int and h>0,'ledger handle')
        if op=='put':
            need(n in NAMES and n not in names and h not in live.values() and h not in b,'ledger acquire');live[n]=h;names.add(n);used.add(h)
        else:
            need(op=='close' and live.get(n)==h,'ledger close');del live[n]
    need(not live and names==NAMES and events[-1][1]=='job' and not used.intersection(c),'ledger residue')
    if disposal is not None:
        need(disposal['pid']==r['watchdog_pid'] and disposal['signaled'] is True and disposal['exit']==0 and r['elapsed_ms']<=disposal['elapsed_ms']<30000,'external lifetime')
    return {'status':'HARD_STALL_FIXTURE_ONLY' if disposal else 'DISPOSAL_PENDING','compiler_authority':False}

def stalled_controller(cwd):
    original=life.w.Backend
    class Stall(original):
        def snapshot(self):
            if 'observed_child' in self.handles:
                ids=job_ids(self)['pids'];child=[x for x in ids if x!=self.pid]
                if len(child)!=1:raise RuntimeError('inner identity')
                print('CONTROLLER_STALL '+str(self.pid)+' '+str(child[0]),flush=True)
                time.sleep(60)
            return super().snapshot()
    life.w.Backend=Stall
    life.outer('stalled_supervisor_with_child',cwd)
    return 99

def watch(cwd):
    start=time.monotonic();r=dict(status='FAIL',error=None,compiler_executed=False,native_calendar_executed=False,watchdog_pid=os.getpid(),snapshots={},ledger=[],images={},exits={});b=None;out=bytearray();members={}
    def ms():return round((time.monotonic()-start)*1000,3)
    def take(n):r['snapshots'][n]=obs.snapshot();return indexed(r['snapshots'][n])
    class Tracked(life.w.Backend):
        def _put(self,n,h):
            v=super()._put(n,h);r['ledger'].append(['put',n,v]);return v
        def _close(self,n):
            h=self.handles.get(n);super()._close(n)
            if h is not None:r['ledger'].append(['close',n,h])
    try:
        obs=Observer();query=TypeQuery();base=take('base1');need(base==take('base2'),'baseline drift')
        life.w.CREATE_FLAGS=0x0008040c
        b=Tracked([sys.executable,'-I','-S','-B',str(pathlib.Path(__file__).resolve()),'--stall',str(cwd)],cwd,life.environment(cwd))
        proof=b.create_suspended();r.update(proof=all(v is True for v in vars(proof).values()),job_flags=b._limits(),job_inheritable=b._inherit('job'),controller_pid=b.pid)
        need(r['proof'] and r['job_flags']==0x2000 and not r['job_inheritable'],'creation proof')
        members[b.pid]=b.handles['process'];r['images'][str(b.pid)]=life.verify_image(b,members[b.pid]);b.resume_once()
        killed=False
        while time.monotonic()-start<LIMIT:
            if not killed and time.monotonic()-start>=CUTOFF:
                r['kill_ms']=ms();b.terminate_job();killed=True
            data=b.peek_read(min(4096,4096-len(out)+1));out.extend(data);need(len(out)<=4096,'fixture output cap')
            ids=job_ids(b)['pids']
            for pid in ids:
                if pid in members:continue
                need(len(members)<3,'unexpected process')
                a=b.api;op=a.dll.OpenProcess;op.restype=life.w.H;op.argtypes=[life.w.D,life.w.B,life.w.D]
                name='member'+str(len(members));h=b._put(name,a.check(op(0x101000,0,pid),'OpenProcess member'));member=life.w.B();a.check(a.IsProcessInJob(h,b.handles['job'],C.byref(member)),'member job')
                need(member.value and not b._inherit(name),'member containment');members[pid]=h;r['images'][str(pid)]=life.verify_image(b,h)
            s=b.snapshot();a=b._account()
            if s.root_exited and s.active==0 and a.active==0 and s.pipe_eof:
                need(killed,'controller did not stall');r.update(settled_ms=ms(),total=a.total,active=a.active,pipe_eof=s.pipe_eof);break
            time.sleep(.005)
        else:raise TimeoutError('settlement deadline')
        r['pids']=sorted(map(str,members));r['exits']={str(p):list(life.exit_evidence(b,h)) for p,h in members.items()}
        r['marker']=out.decode('ascii').strip();parts=r['marker'].split();need(len(parts)==3 and parts[0]=='CONTROLLER_STALL','marker');r['inner_pid'],r['leaf_pid']=map(int,parts[1:])
        b.close();need(not b.handles,'owned residue');b=None
        after=take('after');added=after.keys()-base.keys();need(len(added)==3,'residual count');r['queries']=[query.type(h) for h in sorted(added)];take('after_query')
        r['status']='OBSERVATION_ONLY';r['elapsed_ms']=ms();r['gate']=evaluate(r)
    except Exception as e:r['status']='FAIL';r['error']=type(e).__name__+': '+str(e)
    finally:
        if b is not None:
            try:b.terminate_job();b.close()
            except Exception as e:r['cleanup_error']=str(e)
    r['elapsed_ms']=ms();return r

if __name__=='__main__':
    if os.name!='nt' or len(sys.argv)!=3:raise SystemExit('fixed Windows fixture only')
    cwd=pathlib.Path(sys.argv[2]).resolve(strict=True)
    if sys.argv[1]=='--stall':raise SystemExit(stalled_controller(cwd))
    if sys.argv[1]!='--watch':raise SystemExit('fixed argument')
    r=watch(cwd);print(json.dumps(r,separators=(',',':')));raise SystemExit(0 if r['status']=='OBSERVATION_ONLY' else 1)
