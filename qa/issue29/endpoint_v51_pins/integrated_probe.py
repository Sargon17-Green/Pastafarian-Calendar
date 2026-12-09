"""Integrated cgroup-v2 + ptrace PIE probe for synthetic Ada fixture only."""
import ctypes as C, hashlib, json, os, re, secrets, select, signal, struct, subprocess, sys, time, uuid
from pathlib import Path

ROOT = Path('/sys/fs/cgroup')
MEM = 96 * 1024 * 1024
CPU = '20000 100000'
PIDS = '3'
CASES = [
 (-15055671,-15055671,'e622704a6d0a608c13bcd209cf38777e3329d0e3a86f3ac2a1bbd59dabfd07e8'),
 (-15055671,-15053459,'042db634f6184c134deb2c91473a39f964822378463fabf0b07d9d5a3302f3ed'),
 (-15055671,-15053458,'1ecb8282de39b7bb235bdc105643d0f05689a0e3049727dce97171991cdffc55'),
]
def need(v,m):
    if not v: raise RuntimeError(m)
def read(p,n): return (p/n).read_text().strip()
def write(p,n,v): (p/n).write_text(str(v))
def kv(s): return {k:int(v) for k,v in (x.split() for x in s.splitlines())}
def sha(b): return hashlib.sha256(b).hexdigest()
def save(p,b):
    with p.open('xb') as f:
        f.write(b); f.flush(); os.fsync(f.fileno())
    fd=os.open(p.parent,os.O_DIRECTORY)
    try: os.fsync(fd)
    finally: os.close(fd)

lib=C.CDLL(None,use_errno=True)
lib.ptrace.restype=C.c_long
lib.ptrace.argtypes=[C.c_uint,C.c_int,C.c_void_p,C.c_void_p]
class Regs(C.Structure):
    _fields_=[(x,C.c_ulonglong) for x in 'r15 r14 r13 r12 rbp rbx r11 r10 r9 r8 rax rcx rdx rsi rdi orig_rax rip cs eflags rsp ss fs_base gs_base ds es fs gs'.split()]
def ptr(req,pid,addr=0,data=0):
    C.set_errno(0); r=lib.ptrace(req,pid,addr,data); e=C.get_errno()
    if r == -1 and e: raise OSError(e,os.strerror(e))
    return r
def regs(pid):
    r=Regs(); ptr(12,pid,0,C.addressof(r)); return r
def install(pid,addr):
    word=ptr(1,pid,addr); ptr(4,pid,addr,(word & ~255)|204); return word
def wait_stop(pid,deadline,signum,events=None):
    while time.monotonic()<deadline:
        got,status=os.waitpid(pid,os.WNOHANG)
        if got:
            if os.WIFSTOPPED(status) and os.WSTOPSIG(status)==signum: return
            if os.WIFSTOPPED(status) and os.WSTOPSIG(status)==signal.SIGCHLD:
                if events is not None: events.append(['SUPPRESS_SIGCHLD'])
                ptr(7,pid,0,0)
                continue
            if os.WIFEXITED(status): raise RuntimeError('tracee exited before expected stop: exit='+str(os.WEXITSTATUS(status)))
            if os.WIFSIGNALED(status): raise RuntimeError('tracee signalled before expected stop: signal='+str(os.WTERMSIG(status)))
            raise RuntimeError('unexpected wait status '+str(status))
        time.sleep(.001)
    raise TimeoutError('trace stop')
def wait_exit(pid,deadline):
    while time.monotonic()<deadline:
        got,status=os.waitpid(pid,os.WNOHANG)
        if got: return status
        time.sleep(.001)
    raise TimeoutError('tracee exit')
def step(pid,addr,word,deadline,events):
    r=regs(pid); need(r.rip==addr+1,'unexpected single-step PC')
    ptr(4,pid,addr,word); r.rip=addr
    ptr(13,pid,0,C.addressof(r)); ptr(9,pid)
    wait_stop(pid,deadline,signal.SIGTRAP,events)
def entry_address(pid,exe,symbol):
    b=exe.read_bytes()
    need(b[:6]==b'\x7fELF\x02\x01' and struct.unpack_from('<HH',b,16)==(3,62),
         'not ELF64 x86-64')
    need(struct.unpack_from('<H',b,16)[0]==3,'binary is not PIE ET_DYN')
    ph=struct.unpack_from('<Q',b,32)[0]; sz,n=struct.unpack_from('<HH',b,54)
    need(sz==56 and 0<n<=128,'invalid program headers')
    st=exe.stat(); page=os.sysconf('SC_PAGE_SIZE'); hits=[]
    for i in range(n):
        typ,flags,off,va,pa,fs,ms,align=struct.unpack_from('<IIQQQQQQ',b,ph+i*sz)
        if typ!=1 or not flags&1 or not va<=symbol<va+fs: continue
        need((off-va)%page==0,'segment alignment')
        for line in Path(f'/proc/{pid}/maps').read_text().splitlines():
            f=line.split(None,5); lo,hi=map(lambda x:int(x,16),f[0].split('-'))
            dev=os.makedev(*[int(x,16) for x in f[3].split(':')])
            if (dev,int(f[4]))==(st.st_dev,st.st_ino) and 'x' in f[1] and int(f[2],16)==off//page*page:
                addr=lo-va//page*page+symbol
                if lo<=addr<hi: hits.append(addr)
    need(len(hits)==1,'ambiguous PIE function mapping')
    return hits[0]
def attest_runtime(pid,exe):
    maps_text=Path(f'/proc/{pid}/maps').read_text()
    objects={}
    special_exec=[]
    for line in maps_text.splitlines():
        fields=line.split(None,5)
        need(len(fields)>=5,'malformed proc maps row')
        _,perms,offset,dev_text,inode_text=fields[:5]
        path=fields[5] if len(fields)==6 else ''
        need(not ('w' in perms and 'x' in perms),'writable executable mapping')
        if path.startswith('/'):
            need(not path.endswith(' (deleted)'),'deleted file-backed mapping')
            major,minor=(int(x,16) for x in dev_text.split(':'))
            mapped_dev=os.makedev(major,minor); inode=int(inode_text)
            need(inode>0,'file-backed mapping has zero inode')
            fd=os.open(path,os.O_RDONLY|os.O_CLOEXEC)
            try:
                st=os.fstat(fd)
                need(st.st_dev==mapped_dev and st.st_ino==inode,
                     'mapped path device/inode mismatch')
                h=hashlib.sha256()
                while True:
                    block=os.read(fd,1024*1024)
                    if not block: break
                    h.update(block)
            finally:
                os.close(fd)
            key=(mapped_dev,inode,path)
            rec=objects.setdefault(key,{'path':path,'dev':mapped_dev,'inode':inode,
                                        'size':st.st_size,'sha256':h.hexdigest(),'segments':[]})
            need(rec['size']==st.st_size and rec['sha256']==h.hexdigest(),
                 'mapped file identity changed while hashing')
            rec['segments'].append({'perms':perms,'offset':int(offset,16)})
        elif path.startswith('['):
            if 'x' in perms:
                need(path in ('[vdso]','[vsyscall]'),'unexpected executable special mapping')
                special_exec.append({'name':path,'perms':perms,'offset':int(offset,16)})
        elif 'x' in perms:
            raise RuntimeError('unexpected anonymous/non-file executable mapping: '+repr(path))

    object_list=sorted(objects.values(),key=lambda x:(x['path'],x['dev'],x['inode']))
    for obj in object_list:
        obj['segments']=sorted(obj['segments'],key=lambda x:(x['offset'],x['perms']))
    special_exec=sorted(special_exec,key=lambda x:(x['name'],x['offset'],x['perms']))

    dyn=subprocess.check_output(['readelf','-d',str(exe)],text=True)
    need(not re.search(r'\((?:RPATH|RUNPATH)\)',dyn),'RPATH/RUNPATH present')
    needed=sorted(re.findall(r'Shared library: \[(.*?)\]',dyn))
    loaded_names={Path(x['path']).name for x in object_list}
    need(set(needed)<=loaded_names,'DT_NEEDED dependency absent from mapped closure')
    ph=subprocess.check_output(['readelf','-l',str(exe)],text=True)
    m=re.search(r'Requesting program interpreter: ([^\]]+)',ph)
    need(m is not None,'PT_INTERP missing')
    interpreter=os.path.realpath(m.group(1))
    need(any(os.path.realpath(x['path'])==interpreter for x in object_list),
         'PT_INTERP not present in mapped closure')

    exe_stat=exe.stat(); proc_exe=os.stat(f'/proc/{pid}/exe')
    need((exe_stat.st_dev,exe_stat.st_ino)==(proc_exe.st_dev,proc_exe.st_ino),
         '/proc/PID/exe identity mismatch')
    exe_hash=sha(exe.read_bytes())
    main_objects=[x for x in object_list
                  if (x['dev'],x['inode'])==(exe_stat.st_dev,exe_stat.st_ino)]
    need(len(main_objects)==1 and main_objects[0]['sha256']==exe_hash,
         'main executable mapped hash mismatch')

    env_entries=[x for x in Path(f'/proc/{pid}/environ').read_bytes().split(b'\0') if x]
    env={}
    for item in env_entries:
        k,v=item.split(b'=',1); env[k.decode()]=v.decode()
    need(env=={'LANG':'C','PATH':'/usr/bin:/bin'},'unexpected process environment')
    need(not any(k.startswith('LD_') for k in env),'LD_* environment override present')

    closure={'objects':object_list,'special_exec':special_exec,'needed':needed,
             'interpreter':interpreter,'environment':env,
             'executable':{'path':str(exe),'dev':exe_stat.st_dev,
                           'inode':exe_stat.st_ino,'sha256':exe_hash}}
    return {'closure':closure,'maps_text':maps_text,
            'maps_sha256':sha(maps_text.encode()),'map_rows':len(maps_text.splitlines())}

def normalize_runtime_closure(actual,exe):
    st=exe.stat()
    objects=[]
    main=None
    for obj in actual['objects']:
        is_main=(obj['dev'],obj['inode'])==(st.st_dev,st.st_ino)
        path='$FIXTURE/fixture' if is_main else obj['path']
        if is_main: main=obj
        objects.append({'path':path,'size':obj['size'],'sha256':obj['sha256'],
                        'segments':obj['segments']})
    need(main is not None,'main executable absent from normalized closure')
    objects.sort(key=lambda x:x['path'])
    return {
      'objects':objects,
      'special_exec':actual['special_exec'],
      'needed':actual['needed'],
      'interpreter':actual['interpreter'],
      'environment':actual['environment'],
      'executable':{'path':'$FIXTURE/fixture','size':main['size'],'sha256':main['sha256']},
      'rpath':None,'runpath':None
    }

def frame(kind,nonce,i): return f'{kind} {nonce} {i}\n'.encode()
def receive(fd,deadline,kind,nonce,i,events):
    b=b''
    while not b.endswith(b'\n'):
        left=deadline-time.monotonic()
        need(left>0 and select.select([fd],[],[],left)[0],'protocol read timeout')
        chunk=os.read(fd,129-len(b)); need(chunk,'protocol EOF'); b+=chunk
        need(len(b)<=128,'oversized protocol frame')
    need(b==frame(kind,nonce,i),'protocol frame mismatch')
    events.append([kind,i])
def capture(leaf):
    names=('memory.max','memory.swap.max','memory.peak','memory.events',
           'pids.max','pids.current','pids.events','cpu.max','cpu.stat',
           'cgroup.procs','cgroup.events')
    return {n:read(leaf,n) for n in names}
def run(exe,out,reject,uid,gid,pinned_closure):
    label='reject' if reject else 'positive'
    root=out/label; root.mkdir(mode=0o755); os.chown(root,uid,gid)
    raw=root/'raw'; raw.mkdir(mode=0o755); os.chown(raw,uid,gid)
    leaf=ROOT/('issue29-v49-'+uuid.uuid4().hex); leaf.mkdir()
    report={'mode':label,'actual_F_calls':0,'leaf':str(leaf),'verdict':'FAIL'}
    pid=None; pidfd=-1; iw=-1; orr=-1; reaped=False; events=[]; deadline=time.monotonic()+30
    runtime_baseline=None; runtime_checks=0
    try:
        for n,v in [('memory.max',MEM),('memory.swap.max',0),('pids.max',PIDS),('cpu.max',CPU)]:
            write(leaf,n,v)
        need(read(leaf,'memory.max')==str(MEM) and read(leaf,'memory.swap.max')=='0'
             and read(leaf,'pids.max')==PIDS and read(leaf,'cpu.max')==CPU,'cgroup limit readback')
        ir,iw=os.pipe(); orr,ow=os.pipe(); nonce=secrets.token_hex(16)
        argv=[str(exe),nonce]+[str(v) for row in CASES for v in row[:2]]
        pid=os.fork()
        if pid==0:
            try:
                os.close(iw); os.close(orr)
                os.dup2(ir,0); os.dup2(ow,1); os.close(ir); os.close(ow)
                os.chdir(raw)
                os.setgroups([]); os.setgid(gid); os.setuid(uid)
                ptr(0,0)
                os.kill(os.getpid(),signal.SIGSTOP)
                os.execve(str(exe),argv,{'LANG':'C','PATH':'/usr/bin:/bin'})
            except BaseException:
                os._exit(125)
        os.close(ir); os.close(ow); pidfd=os.pidfd_open(pid)
        wait_stop(pid,deadline,signal.SIGSTOP,events)
        write(leaf,'cgroup.procs',pid)
        need(read(leaf,'cgroup.procs').split()==[str(pid)],'target not exclusively in cgroup before exec')
        report['pid']=pid
        report['before_exec']=capture(leaf)
        ptr(7,pid)
        wait_stop(pid,deadline,signal.SIGTRAP,events)
        ptr(0x4200,pid,0,0x00100000)
        symbols=subprocess.check_output(['nm',str(exe)],text=True)
        need(not any(x in symbols.lower() for x in
             ('endpoint_integration','endpoint_weave','canonical_wide_rank','canonical_full_weave')),
             'real calendar algorithm symbol linked')
        hits=[int(x.split()[0],16) for x in symbols.splitlines()
              if x.endswith(' T normative_oracle__calendar_date')]
        need(len(hits)==1,'synthetic oracle function symbol')
        entry=entry_address(pid,exe,hits[0]); word=install(pid,entry)
        ptr(7,pid)
        need(not select.select([orr],[],[],.05)[0],'output before GO')
        need(os.waitpid(pid,os.WNOHANG)==(0,0),'tracee exited before GO')
        send=frame('GO',nonce,0); need(os.write(iw,send)==len(send),'short GO')
        events.append(['GO',0])
        for i,case in enumerate(CASES,1):
            wait_stop(pid,deadline,signal.SIGTRAP,events)
            r=regs(pid); need(r.rip==entry+1,'calendar function entry PC')
            ret=ptr(2,pid,r.rsp); events.append(['ENTRY',i,hex(entry),hex(ret)])
            att=attest_runtime(pid,exe)
            normalized=normalize_runtime_closure(att['closure'],exe)
            need(normalized==pinned_closure,'runtime closure differs from pinned manifest')
            if runtime_baseline is None:
                runtime_baseline=normalized
            else:
                need(normalized==runtime_baseline,'normalized runtime closure changed between rows')
            runtime_checks += 1
            report['runtime_closure']=runtime_baseline
            report['runtime_checks']=runtime_checks
            save(root/f'maps-row-{i}.txt',att['maps_text'].encode())
            save(root/f'maps-row-{i}.json',json.dumps({
                 'actual_closure':att['closure'],'normalized_closure':normalized,
                 'maps_sha256':att['maps_sha256'],'map_rows':att['map_rows']},indent=2).encode())
            step(pid,entry,word,deadline,events)
            word=install(pid,entry); retword=install(pid,ret); ptr(7,pid)
            wait_stop(pid,deadline,signal.SIGTRAP,events)
            need(regs(pid).rip==ret+1,'calendar function return PC')
            events.append(['RETURN',i,hex(ret)])
            step(pid,ret,retword,deadline,events); ptr(7,pid)
            receive(orr,deadline,'READY',nonce,i,events)
            need(not select.select([orr],[],[],.05)[0],'unsolicited extra frame')
            need(os.waitpid(pid,os.WNOHANG)==(0,0),'next call before ACK')
            need({p.name for p in raw.iterdir()}=={f'row-{j}' for j in range(1,i+1)},
                 'raw row inventory mismatch')
            for j in range(1,i+1):
                d=raw/f'row-{j}'
                need((d/'fixture-entry').read_bytes()==b'SYNTHETIC_ONLY\n','synthetic marker')
                blob=(d/'wire.raw').read_bytes()
                need(sha(blob)==CASES[j-1][2],'raw output digest mismatch')
                if j<i: need((root/f'row-{j}.raw').read_bytes()==blob,'previous raw changed')
            if reject and i==2:
                os.close(iw); iw=-1
                status=wait_exit(pid,deadline); reaped=True
                need(os.WIFEXITED(status) and os.WEXITSTATUS(status)!=0,'missing fail-closed exit')
                need(not (raw/'row-3').exists(),'third row exists after withheld ACK')
                break
            blob=(raw/f'row-{i}'/'wire.raw').read_bytes()
            save(root/f'row-{i}.raw',blob)
            save(root/f'row-{i}.receipt',json.dumps(
                 {'row':i,'sha256':sha(blob),'entry':hex(entry),'return':hex(ret),
                  'durable_before_ack':True}).encode())
            events.append(['DURABLE',i])
            ack=frame('ACK',nonce,i); need(os.write(iw,ack)==len(ack),'short ACK')
            events.append(['ACK',i])
        if not reject:
            receive(orr,deadline,'DONE',nonce,3,events)
            status=wait_exit(pid,deadline); reaped=True
            need(os.WIFEXITED(status) and os.WEXITSTATUS(status)==0,'success fixture exit')
        need(runtime_checks==(2 if reject else 3),'runtime map snapshot count mismatch')
        report['runtime_closure_sha256']=sha(json.dumps(runtime_baseline,sort_keys=True,separators=(',',':')).encode())
        report['verdict']='PASS'
    except BaseException as e:
        report['error']=repr(e)
        raise
    finally:
        if pid is not None and not reaped:
            try:
                write(leaf,'cgroup.kill',1)
                wait_exit(pid,time.monotonic()+3); reaped=True
            except BaseException:
                try: os.kill(pid,signal.SIGKILL)
                except ProcessLookupError: pass
                try: os.waitpid(pid,0); reaped=True
                except ChildProcessError: reaped=True
        for fd in (iw,orr,pidfd):
            if fd>=0:
                try: os.close(fd)
                except OSError: pass
        try:
            report['after']=capture(leaf)
            after=report['after']
            need(not after['cgroup.procs'],'cgroup still populated after tracee exit')
            need(kv(after['cgroup.events'])['populated']==0,'cgroup populated event')
            need(int(after['memory.peak'])>=24*1024*1024,'synthetic memory footprint missing')
            need(int(after['memory.peak'])<MEM,'memory limit approached/exceeded')
            me=kv(after['memory.events'])
            need(me.get('oom_kill',0)==0 and me.get('oom',0)==0,'unexpected OOM')
            need(kv(after['cpu.stat'])['nr_throttled']>=1,'CPU quota did not throttle traced process')
            need(kv(after['pids.events'])['max']>=1,'pids.max did not reject synthetic fork')
            need(after['pids.current']=='0','pids remain in cgroup')
            need(report['before_exec']['cgroup.procs'].split()==[str(pid)],'cgroup pre-exec membership')
            leaf.rmdir(); report['leaf_removed']=True
        finally:
            report['events']=events
            (root/'trace.json').write_text(json.dumps(report,indent=2))
    return report
def main():
    exe=Path(sys.argv[1]).resolve(strict=True); out=Path(sys.argv[2]); out.mkdir()
    pin_path=Path(sys.argv[3]).resolve(strict=True)
    pin_bytes=pin_path.read_bytes(); pin_doc=json.loads(pin_bytes)
    pinned_closure=pin_doc['closure']
    pin_closure_hash=sha(json.dumps(pinned_closure,sort_keys=True,separators=(',',':')).encode())
    need(pin_closure_hash==pin_doc['closure_sha256'],'pinned manifest self-hash mismatch')
    need(os.geteuid()==0 and int(os.environ.get('SUDO_UID','0'))>0,'sudo disposable runner required')
    uid=int(os.environ['SUDO_UID']); gid=int(os.environ['SUDO_GID'])
    need(set(('cpu','memory','pids'))<=set(read(ROOT,'cgroup.controllers').split()),
         'required cgroup controllers unavailable')
    prior=set(read(ROOT,'cgroup.subtree_control').split())
    missing=set(('cpu','memory','pids'))-prior
    (out/'root-before.txt').write_text(read(ROOT,'cgroup.subtree_control'))
    if missing: write(ROOT,'cgroup.subtree_control',' '.join('+'+x for x in sorted(missing)))
    try:
        positive=run(exe,out,False,uid,gid,pinned_closure)
        rejection=run(exe,out,True,uid,gid,pinned_closure)
        need(positive['runtime_closure']==rejection['runtime_closure']==pinned_closure,
             'runtime closure differs across sessions or from pins')
        closure_hash=sha(json.dumps(pinned_closure,sort_keys=True,separators=(',',':')).encode())
        (out/'runtime-closure.json').write_text(json.dumps({
          'closure_sha256':closure_hash,'pin_manifest_sha256':sha(pin_bytes),
          'source_pin_run':pin_doc['source']['run_id'],'closure':pinned_closure,
          'positive_map_checks':positive['runtime_checks'],
          'rejection_map_checks':rejection['runtime_checks']},indent=2))
        (out/'summary.json').write_text(json.dumps({
          'status':'PINNED_RUNTIME_CLOSURE_CGROUP_V2_PTRACE_PIE_SYNTHETIC_PASS',
          'actual_F_calls':0,'positive_rows':3,'reject_rows':2,
          'same_tracee_under_all_limits':True,'scenarios':2,
          'runtime_closure_matches_pinned_manifest':True,
          'runtime_closure_sha256':closure_hash,
          'pin_manifest_sha256':sha(pin_bytes),
          'file_backed_objects':len(pinned_closure['objects']),
          'dt_needed':pinned_closure['needed'],'pt_interp':pinned_closure['interpreter']},indent=2))
    finally:
        if missing: write(ROOT,'cgroup.subtree_control',' '.join('-'+x for x in sorted(missing)))
        (out/'root-after.txt').write_text(read(ROOT,'cgroup.subtree_control'))
    need(set(read(ROOT,'cgroup.subtree_control').split())==prior,
         'root cgroup subtree controls not restored')
if __name__=='__main__': main()
