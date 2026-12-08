"""Trace only isolated V47 compiled fixture; exact source, no actual F."""
import ctypes as c,os,signal,subprocess,time,json,hashlib,sys,struct,select,secrets
from pathlib import Path
def need(ok,msg):
    if not ok:raise RuntimeError(msg)
lib=c.CDLL(None,use_errno=True);lib.ptrace.restype=c.c_long;lib.ptrace.argtypes=[c.c_uint,c.c_int,c.c_void_p,c.c_void_p]
class Regs(c.Structure):
    _fields_=[(x,c.c_ulonglong) for x in 'r15 r14 r13 r12 rbp rbx r11 r10 r9 r8 rax rcx rdx rsi rdi orig_rax rip cs eflags rsp ss fs_base gs_base ds es fs gs'.split()]
def ptr(req,pid,addr=0,data=0):
    c.set_errno(0);r=lib.ptrace(req,pid,addr,data);e=c.get_errno()
    if r==-1 and e:raise OSError(e,os.strerror(e))
    return r
def regs(pid):
    r=Regs();ptr(12,pid,0,c.addressof(r));return r
def install(pid,a):
    w=ptr(1,pid,a);ptr(4,pid,a,(w & ~255)|204);return w
def wait(pid,deadline):
    while time.monotonic()<deadline:
        got,status=os.waitpid(pid,os.WNOHANG)
        if got:
            need(os.WIFSTOPPED(status) and os.WSTOPSIG(status)==signal.SIGTRAP,f'unexpected wait {status}');return
        time.sleep(.001)
    raise TimeoutError('trace stop')
def step(pid,a,w,deadline):
    r=regs(pid);need(r.rip==a+1,'unexpected PC');ptr(4,pid,a,w);r.rip=a;ptr(13,pid,0,c.addressof(r));ptr(9,pid);wait(pid,deadline)
def entry_address(pid,exe,symbol):
    b=exe.read_bytes();need(b[:6]==b'\x7fELF\x02\x01' and struct.unpack_from('<HH',b,16)==(3,62),'PIE ELF64 x86-64')
    ph=struct.unpack_from('<Q',b,32)[0];sz,n=struct.unpack_from('<HH',b,54);need(sz==56 and 0<n<=128,'headers')
    st=exe.stat();page=os.sysconf('SC_PAGE_SIZE');hits=[]
    for i in range(n):
        t,flags,off,va,pa,fs,ms,align=struct.unpack_from('<IIQQQQQQ',b,ph+i*sz)
        if t!=1 or not flags&1 or not va<=symbol<va+fs:continue
        need((off-va)%page==0,'alignment')
        for line in Path(f'/proc/{pid}/maps').read_text().splitlines():
            f=line.split(None,5);lo,hi=map(lambda x:int(x,16),f[0].split('-'));dev=os.makedev(*[int(x,16) for x in f[3].split(':')])
            if (dev,int(f[4]))==(st.st_dev,st.st_ino) and 'x' in f[1] and int(f[2],16)==off//page*page:
                addr=lo-va//page*page+symbol
                if lo<=addr<hi:hits.append(addr)
    need(len(hits)==1,'ambiguous entry');return hits[0]
def sha(b):return hashlib.sha256(b).hexdigest()
def save(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
    fd=os.open(p.parent,os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)
CASES=[(-15055671,-15055671,'e622704a6d0a608c13bcd209cf38777e3329d0e3a86f3ac2a1bbd59dabfd07e8'),(-15055671,-15053459,'042db634f6184c134deb2c91473a39f964822378463fabf0b07d9d5a3302f3ed'),(-15055671,-15053458,'1ecb8282de39b7bb235bdc105643d0f05689a0e3049727dce97171991cdffc55')]
def run(exe,root,symbol,reject):
    root.mkdir();raw=root/'raw';raw.mkdir();nonce=secrets.token_hex(16)
    argv=[str(exe),nonce]+[str(v) for row in CASES for v in row[:2]]
    ir,iw=os.pipe();orr,ow=os.pipe();pid=os.fork()
    if pid==0:
        try:
            os.close(iw);os.close(orr);os.dup2(ir,0);os.dup2(ow,1);os.close(ir);os.close(ow)
            os.chdir(raw);ptr(0,0);os.execve(exe,argv,{'LANG':'C','PATH':'/usr/bin:/bin'})
        except BaseException:os._exit(125)
    os.close(ir);os.close(ow);pidfd=os.pidfd_open(pid);deadline=time.monotonic()+8;events=[];reaped=False;ok=False
    def frame(k,i):return f'{k} {nonce} {i}\n'.encode()
    def send(k,i):need(os.write(iw,frame(k,i))==len(frame(k,i)),'short send');events.append([k,i])
    def receive(k,i):
        b=b''
        while not b.endswith(b'\n'):
            left=deadline-time.monotonic();need(left>0 and select.select([orr],[],[],left)[0],'read timeout')
            chunk=os.read(orr,129-len(b));need(chunk,'EOF');b+=chunk;need(len(b)<=128,'oversize')
        need(b==frame(k,i),'frame mismatch');events.append([k,i])
    def finish():
        nonlocal reaped
        while time.monotonic()<deadline:
            got,st=os.waitpid(pid,os.WNOHANG)
            if got:reaped=True;return st
            time.sleep(.001)
        raise TimeoutError('exit')
    try:
        wait(pid,deadline);ptr(0x4200,pid,0,0x00100000)
        entry=entry_address(pid,exe,symbol);w=install(pid,entry)
        ptr(7,pid);need(not select.select([orr],[],[],.05)[0],'output before GO')
        need(os.waitpid(pid,os.WNOHANG)==(0,0),'stop before GO');send('GO',0)
        for i,case in enumerate(CASES,1):
            wait(pid,deadline);r=regs(pid);need(r.rip==entry+1,'entry PC');ret=ptr(2,pid,r.rsp)
            events.append(['ENTRY',i,hex(entry),hex(ret)])
            step(pid,entry,w,deadline);w=install(pid,entry);rw=install(pid,ret);ptr(7,pid)
            wait(pid,deadline);need(regs(pid).rip==ret+1,'return PC');events.append(['RETURN',i,hex(ret)])
            step(pid,ret,rw,deadline);ptr(7,pid);receive('READY',i)
            need(not select.select([orr],[],[],.05)[0],'extra ready');need(os.waitpid(pid,os.WNOHANG)==(0,0),'entry before ACK')
            need({p.name for p in raw.iterdir()}=={f'row-{j}' for j in range(1,i+1)},'row inventory')
            for j in range(1,i+1):
                d=raw/f'row-{j}';need((d/'fixture-entry').read_bytes()==b'SYNTHETIC_ONLY\n','fixture marker')
                b=(d/'wire.raw').read_bytes();need(sha(b)==CASES[j-1][2],'raw digest')
                if j<i:need((root/f'row-{j}.raw').read_bytes()==b,'prior row changed')
            if reject and i==2:
                # No ACK; observed no next entry and close input.
                os.close(iw);iw=-1;st=finish()
                need(os.WIFEXITED(st) and os.WEXITSTATUS(st)!=0,'reject exit')
                need(not (raw/'row-3').exists(),'third row exists');ok=True;break
            save(root/f'row-{i}.raw',b)
            save(root/f'row-{i}.receipt',json.dumps({'sha256':sha(b),'entry':hex(entry),'return':hex(ret),'row':i}).encode())
            events.append(['DURABLE',i]);send('ACK',i)
        if not reject:
            receive('DONE',3);st=finish();need(os.WIFEXITED(st) and os.WEXITSTATUS(st)==0,'exit');ok=True
    finally:
        if not reaped:
            try:signal.pidfd_send_signal(pidfd,signal.SIGKILL);os.waitpid(pid,0)
            except (ProcessLookupError,ChildProcessError):pass
        for fd in (iw,orr,pidfd):
            if fd>=0:os.close(fd)
        (root/'trace.json').write_text(json.dumps({'verdict':'PASS' if ok else 'FAIL','events':events,'actual_F_calls':0},indent=2))
def main():
    exe=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]);out.mkdir()
    symbols=subprocess.check_output(['nm',str(exe)],text=True)
    need(not any(x in symbols.lower() for x in ('endpoint_integration','endpoint_weave','canonical_wide_rank','canonical_full_weave')),'actual algorithm linked')
    hits=[int(x.split()[0],16) for x in symbols.splitlines() if x.endswith(' T normative_oracle__calendar_date')];need(len(hits)==1,'symbol')
    for reject in (False,True):run(exe,out/('reject' if reject else 'positive'),hits[0],reject)
if __name__=='__main__':main()
