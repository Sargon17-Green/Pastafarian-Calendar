#!/usr/bin/env python3
"""QA-only prototype: prove fixed 20-byte PHP FFI marker read at mmap ENOMEM stop.
Not a provider run or evidence of the underlying BigInt caller.
Linux x86_64, PHP CLI FFI, Python 3. Resource caps enforced in tracee.
"""
import ctypes, json, os, resource, signal, struct, sys, tempfile, time
from pathlib import Path

PHP = r'''<?php
$path=$argv[1];
$ffi=FFI::cdef("intptr_t mmap(void *, size_t, int, int, int, long);");
$marker=FFI::new('uint32_t[5]');
$marker[0]=0x50433536;
$addr=FFI::cast('uintptr_t', FFI::addr($marker[0]))->cdata;
if (file_put_contents($path,(string)$addr)===false) exit(10);
$cases=[[0,0,0,0]];
foreach ([[8,20,2511],[24,17,2154]] as [$call,$row,$q]) {
    foreach ([1,2,3,4] as $op) $cases[]=[$call,$row,$q,$op];
}
$cases[]=[0,0,0,0];
foreach ($cases as [$call,$row,$q,$op]) {
    $marker[4]=0;
    $marker[1]=$call;
    $marker[2]=$row;
    $marker[3]=$q;
    $marker[4]=$op;
    $p=$ffi->mmap(null,1073741824,3,34,-1,0);
    if ($p!==-1) exit(11);
}
exit(0);
'''
MAGIC=0x50433536
libc=ctypes.CDLL(None,use_errno=True)
libc.ptrace.argtypes=[ctypes.c_uint,ctypes.c_int,ctypes.c_void_p,ctypes.c_void_p]
libc.ptrace.restype=ctypes.c_long

def ptrace(op,pid,addr=0,data=0):
    n=libc.ptrace(op,pid,addr,data)
    if n==-1: raise OSError(ctypes.get_errno(),os.strerror(ctypes.get_errno()))
    return n

def run():
    with tempfile.TemporaryDirectory(prefix='pc56-marker-') as tmp:
        script=Path(tmp)/'probe.php'; addrfile=Path(tmp)/'addr'; script.write_text(PHP)
        pid=os.fork(); done=False
        if pid==0:
            try:
                resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
                resource.setrlimit(resource.RLIMIT_CPU,(10,10))
                resource.setrlimit(resource.RLIMIT_FSIZE,(1048576,1048576))
                ptrace(0,0); os.kill(os.getpid(),signal.SIGSTOP)
                os.execlp('php','php','-d','ffi.enable=true',str(script),str(addrfile))
            except BaseException: os._exit(90)
        def alarm(*_): raise TimeoutError('wall cap')
        previous=signal.signal(signal.SIGALRM,alarm); signal.alarm(25)
        try:
            _,st=os.waitpid(pid,0)
            if not os.WIFSTOPPED(st): raise RuntimeError('initial stop')
            ptrace(0x4200,pid,0,0x1|0x10|0x100000)
            entry=None; found=[]; stops=0; deliver=0
            while True:
                ptrace(24,pid,0,deliver); _,st=os.waitpid(pid,0)
                if os.WIFEXITED(st):
                    done=True; assert os.WEXITSTATUS(st)==0; break
                if os.WIFSIGNALED(st):
                    done=True; raise RuntimeError('tracee signal '+str(os.WTERMSIG(st)))
                assert os.WIFSTOPPED(st); sig=os.WSTOPSIG(st); deliver=0
                if sig==(signal.SIGTRAP|0x80):
                    stops+=1; assert stops<=20000
                    buf=ctypes.create_string_buffer(128)
                    n=ptrace(0x420e,pid,len(buf),ctypes.addressof(buf))
                    op,arch=struct.unpack_from('=B3xI',buf); assert arch==0xc000003e
                    if op==1:
                        assert n>=80 and entry is None
                        entry=struct.unpack_from('=7Q',buf,24)
                    elif op==2:
                        assert n>=33
                        ret,err=struct.unpack_from('=qB',buf,24)
                        if entry and entry[0]==9 and entry[2]==1073741824 and err and ret==-12:
                            address=int(addrfile.read_text())
                            with open(f'/proc/{pid}/mem','rb',buffering=0) as mem:
                                mem.seek(address); raw=mem.read(20)
                            marker=struct.unpack('=5I',raw)
                            assert marker[0]==MAGIC
                            found.append(list(marker[1:]))
                        entry=None
                    else: raise RuntimeError('syscall info')
                elif sig==signal.SIGTRAP and st>>16==4: pass
                else: deliver=sig
            expected=[[0,0,0,0]]+[[call,row,q,op] for call,row,q in ((8,20,2511),(24,17,2154)) for op in range(1,5)]+[[0,0,0,0]]
            assert found==expected,(found,expected)
            print(json.dumps({'verdict':'SYNTHETIC_MARKER_TRANSPORT_PASS','observations':found,'syscall_stops':stops,'php_exit':0,'provider_run':False},sort_keys=True))
        finally:
            signal.alarm(0); signal.signal(signal.SIGALRM,previous)
            if not done:
                try: os.kill(pid,signal.SIGKILL); os.waitpid(pid,0)
                except (ProcessLookupError,ChildProcessError): pass

if __name__=='__main__':
    if not (sys.platform=='linux' and os.uname().machine=='x86_64'): raise SystemExit('Linux x86_64 required')
    run()
