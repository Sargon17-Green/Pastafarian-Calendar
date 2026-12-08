"""Disposable hosted Linux synthetic enforcement test; no calendar binary."""
import json,os,sys,time,subprocess,signal,uuid
from pathlib import Path
def require(v,m):
    if not v:raise RuntimeError(m)
def read(p,n):return (p/n).read_text().strip()
def write(p,n,v):(p/n).write_text(str(v))
def kv(s):return {k:int(v) for k,v in (x.split() for x in s.splitlines())}
ROOT=Path('/sys/fs/cgroup')
MEM=64*1024*1024
SNAP=('memory.max','memory.swap.max','memory.peak','memory.events','pids.max','pids.events','cpu.max','cpu.stat','cgroup.procs','cgroup.events')
CHILD=r"""
import os,sys,time,errno
assert sys.stdin.buffer.read(1)==b'G'
mode=sys.argv[1]
if mode=='memory':
    a=bytearray(96*1024*1024)
    for i in range(0,len(a),4096):a[i]=1
elif mode=='cpu':
    stop=time.monotonic()+1.2
    while time.monotonic()<stop:pass
elif mode=='pids':
    kids=[]; blocked=False
    try:
        for i in range(4):
            try:p=os.fork()
            except OSError as e:
                assert e.errno==errno.EAGAIN;blocked=True;break
            if p==0:time.sleep(.25);os._exit(0)
            kids.append(p)
        assert blocked and len(kids)==2
    finally:
        for p in kids:os.waitpid(p,0)
"""
def scenario(mode,dest):
    leaf=ROOT/('issue29-v48-'+uuid.uuid4().hex)
    leaf.mkdir();p=None;report={'mode':mode,'actual_F_calls':0,'leaf':str(leaf),'verdict':'FAIL'}
    try:
        for n,v in [('memory.max',MEM),('memory.swap.max',0),('pids.max',3),('cpu.max','20000 100000')]:write(leaf,n,v)
        require(read(leaf,'memory.max')==str(MEM) and read(leaf,'memory.swap.max')=='0' and read(leaf,'pids.max')=='3' and read(leaf,'cpu.max')=='20000 100000','limits readback')
        def drop():
            os.setgroups([]);os.setgid(int(os.environ['SUDO_GID']));os.setuid(int(os.environ['SUDO_UID']))
        p=subprocess.Popen([sys.executable,'-I','-c',CHILD,mode],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=drop,env={'PATH':'/usr/bin:/bin','LANG':'C'})
        write(leaf,'cgroup.procs',p.pid)
        require(read(leaf,'cgroup.procs').split()==[str(p.pid)],'exclusive membership before GO')
        report['before']={n:read(leaf,n) for n in SNAP}
        report['pid']=p.pid
        out,err=p.communicate(b'G',timeout=6)
        report.update(exit=p.returncode,stdout=out.decode(errors='replace'),stderr=err.decode(errors='replace'),after={n:read(leaf,n) for n in SNAP})
        require(not read(leaf,'cgroup.procs'),'live member after exit')
        if mode=='memory':require(p.returncode==-signal.SIGKILL and kv(report['after']['memory.events'])['oom_kill']>=1,'missing OOM kill')
        if mode=='pids':require(p.returncode==0 and kv(report['after']['pids.events'])['max']>=1,'missing PID denial')
        if mode=='cpu':require(p.returncode==0 and kv(report['after']['cpu.stat'])['nr_throttled']>=1,'missing throttling')
        require(int(report['after']['memory.peak'])>0,'missing memory peak')
        report['verdict']='PASS'
    finally:
        try:
            if p is not None and p.poll() is None:
                # Only this owned process and its dedicated, randomly named leaf.
                write(leaf,'cgroup.kill',1);p.wait(timeout=2)
            if read(leaf,'cgroup.procs'):write(leaf,'cgroup.kill',1)
            for _ in range(100):
                if not read(leaf,'cgroup.procs'):break
                time.sleep(.01)
            leaf.rmdir();report['leaf_removed']=True
        finally:
            (dest/f'{mode}.json').write_text(json.dumps(report,indent=2))
def main():
    dest=Path(sys.argv[1]);dest.mkdir()
    require(os.geteuid()==0 and int(os.environ['SUDO_UID'])>0,'disposable sudo runner required')
    require(set(('cpu','memory','pids'))<=set(read(ROOT,'cgroup.controllers').split()),'controllers unavailable')
    prior=set(read(ROOT,'cgroup.subtree_control').split());missing=set(('cpu','memory','pids'))-prior
    (dest/'root-before.txt').write_text(read(ROOT,'cgroup.subtree_control'))
    # This is an ephemeral GitHub-hosted VM, never the owner's computer.
    if missing:write(ROOT,'cgroup.subtree_control',' '.join('+'+x for x in sorted(missing)))
    try:
        for mode in ('cpu','pids','memory'):scenario(mode,dest)
        (dest/'summary.json').write_text(json.dumps({'status':'CGROUP_SYNTHETIC_ENFORCEMENT_PASS','actual_F_calls':0,'scenarios':3}))
    finally:
        if missing:write(ROOT,'cgroup.subtree_control',' '.join('-'+x for x in sorted(missing)))
        (dest/'root-after.txt').write_text(read(ROOT,'cgroup.subtree_control'))
if __name__=='__main__':main()
