#!/usr/bin/env python3
"""QA only: isolated BigInt marker perturbation experiment; never runs provider.
Linux x86_64, exact PHP 8.3.37. All tracees use the same caps.
"""
import ctypes, hashlib, json, os, resource, signal, struct, subprocess, sys, tempfile, time
from pathlib import Path
from op_marker_preflight import ptrace, MAGIC

LOCK = "049bdf73242b24a51357da1ab832df6c92c69d83"
PAIRS = [(1,1),(24,24),(32,32),(32,33),(33,33),(24,128),(33,128),(64,64),(128,128),(256,256)]
MODES = ("idle","marker_only","chained","split","marked")
CAP = 512*1024*1024
REPS = 3
PHP = r'''<?php
declare(strict_types=1);
require $argv[1];
use Pastafari\Stage01\BigInt;
if (PHP_VERSION !== '8.3.37' || PHP_INT_SIZE !== 8 || !extension_loaded('FFI')) exit(21);
$mode=$argv[2];
$cases=json_decode(file_get_contents($argv[3]),true,512,JSON_THROW_ON_ERROR);
$ffi=FFI::cdef("intptr_t mmap(void *, size_t, int, int, int, long);");
$m=FFI::new('uint32_t[5]');
$m[0]=0x50433536;
$addr=FFI::cast('uintptr_t',FFI::addr($m[0]))->cdata;
if(file_put_contents($argv[4],(string)$addr)===false) exit(22);
function mark($m,int $q,int $op): void {
    $m[4]=0xffffffff; // update in progress: never attribute to arithmetic
    $m[1]=8; $m[2]=20; $m[3]=$q;
    $m[4]=$op;
}
function clearMark($m): void {
    $m[4]=0xffffffff;
    $m[1]=0; $m[2]=0; $m[3]=0; $m[4]=0;
}
if($mode==='negative') {
    if($ffi->mmap(null,1073741824,3,34,-1,0)!==-1) exit(23);
    $m[4]=0xffffffff; $m[1]=8; $m[2]=20; $m[3]=1;
    if($ffi->mmap(null,1073741824,3,34,-1,0)!==-1) exit(24);
    mark($m,1,1);
    if($ffi->mmap(null,1073741824,3,34,-1,0)!==-1) exit(25);
    clearMark($m);
    if($ffi->mmap(null,1073741824,3,34,-1,0)!==-1) exit(26);
    echo "[]\n"; exit(0);
}
$out=[];
foreach($cases as $i=>$v) {
    $a=BigInt::fromString($v['a']); $b=BigInt::fromString($v['b']);
    $c=BigInt::fromString($v['c']); $w=BigInt::fromString($v['w']);
    $factor=$v['factor']; $div=$v['div']; $q=$i+1;
    memory_reset_peak_usage();
    $base=memory_get_usage(false); $real=memory_get_usage(true);
    if($mode==='chained') {
        $x=$c->add($a->mul($b));
        $y=$w->mulSmall($factor)->divSmallExact($div);
    } elseif($mode==='split' || $mode==='marked') {
        if($mode==='marked') mark($m,$q,1);
        $p=$a->mul($b);
        if($mode==='marked') clearMark($m);
        if($mode==='marked') mark($m,$q,2);
        $x=$c->add($p);
        if($mode==='marked') clearMark($m);
        unset($p);
        if($mode==='marked') mark($m,$q,3);
        $p=$w->mulSmall($factor);
        if($mode==='marked') clearMark($m);
        if($mode==='marked') mark($m,$q,4);
        $y=$p->divSmallExact($div);
        if($mode==='marked') clearMark($m);
        unset($p);
    } elseif($mode==='marker_only') {
        for($op=1;$op<=4;++$op) { mark($m,$q,$op); clearMark($m); }
    } elseif($mode!=='idle') exit(27);
    $peak=memory_get_peak_usage(false)-$base;
    $peakReal=memory_get_peak_usage(true)-$real;
    $out[]=['id'=>$v['id'],'peak_delta'=>$peak,'arena_peak_delta'=>$peakReal,
        'x'=>isset($x)?$x->toString():null,'y'=>isset($y)?$y->toString():null];
    unset($x,$y,$a,$b,$c,$w);
}
echo json_encode($out,JSON_THROW_ON_ERROR),"\n";
'''
def need(ok,msg):
    if not ok: raise RuntimeError(msg)

def vectors():
    # Decimal vectors are generated independently of PHP limb implementation.
    # Avoid int-to-string guard for large values on modern Python.
    if hasattr(sys,"set_int_max_str_digits"): sys.set_int_max_str_digits(12000)
    rows=[]; oracle={}
    for i,(na,nb) in enumerate(PAIRS):
        for kind in (0,1):
            a=10**(9*na)-1 if kind==0 else 10**(9*(na-1))+1234567
            b=10**(9*nb)-1 if kind==0 else 10**(9*(nb-1))+7654321
            c=10**(9*max(na,nb))-1
            div=2511 if kind==0 else 2154
            # factor deliberately a multiple of divisor, exact for every w.
            factor=div*(7 if kind==0 else 11)
            w=a
            key=f"{na}x{nb}:{kind}"
            rows.append(dict(id=key,a=str(a),b=str(b),c=str(c),w=str(w),factor=factor,div=div))
            oracle[key]=(str(c+a*b),str(w*factor//div))
    return rows,oracle

def one(root,source,mode,rep):
    work=root/f"{mode}-{rep}"; work.mkdir()
    addr=work/"addr"; stdout=work/"stdout.json"; stderr=work/"stderr.txt"
    pid=os.fork(); done=False
    if pid==0:
        try:
            resource.setrlimit(resource.RLIMIT_AS,(CAP,CAP))
            resource.setrlimit(resource.RLIMIT_CPU,(10,10))
            resource.setrlimit(resource.RLIMIT_FSIZE,(1048576,1048576))
            with stdout.open("wb") as out, stderr.open("wb") as err:
                os.dup2(out.fileno(),1); os.dup2(err.fileno(),2)
                ptrace(0,0); os.kill(os.getpid(),signal.SIGSTOP)
                os.execlp("php","php","-d","ffi.enable=true","-d","memory_limit=512M",
                          str(root/"probe.php"),str(source),mode,str(root/"vectors.json"),str(addr))
        except BaseException: os._exit(90)
    def alarm(*_): raise TimeoutError("tracee wall cap")
    previous=signal.signal(signal.SIGALRM,alarm); signal.alarm(25)
    start=time.monotonic()
    counts={str(n):[0,0,0] for n in (9,11,12,25)}
    found=[]; entry=None; stops=0; deliver=0; marker_addr=None
    try:
        _,st=os.waitpid(pid,0); need(os.WIFSTOPPED(st),"initial stop")
        ptrace(0x4200,pid,0,0x1|0x10|0x100000)
        while True:
            ptrace(24,pid,0,deliver); _,st,usage=os.wait4(pid,0)
            if os.WIFEXITED(st):
                done=True; need(os.WEXITSTATUS(st)==0,f"{mode}: exit {os.WEXITSTATUS(st)}"); break
            if os.WIFSIGNALED(st):
                done=True; raise RuntimeError(f"{mode}: signal {os.WTERMSIG(st)}")
            need(os.WIFSTOPPED(st),"not stopped"); sig=os.WSTOPSIG(st); deliver=0
            if sig==(signal.SIGTRAP|0x80):
                stops+=1; need(stops<=30000,"syscall stop cap")
                buf=ctypes.create_string_buffer(128)
                n=ptrace(0x420e,pid,len(buf),ctypes.addressof(buf))
                op,arch=struct.unpack_from("=B3xI",buf); need(arch==0xc000003e,"ABI")
                if op==1:
                    need(n>=80 and entry is None,"entry pairing")
                    entry=struct.unpack_from("=7Q",buf,24)
                elif op==2:
                    need(n>=33,"exit size")
                    ret,err=struct.unpack_from("=qB",buf,24)
                    if entry and str(entry[0]) in counts:
                        nr=entry[0]; stat=counts[str(nr)]
                        stat[0]+=1; stat[1]+=int(bool(err))
                        if nr in (9,11): stat[2]+=entry[2]
                        if nr==25: stat[2]+=entry[3]
                        if nr==9 and err and ret==-12:
                            if marker_addr is None and addr.exists():
                                marker_addr=int(addr.read_text())
                            need(marker_addr is not None and 0<marker_addr<2**47,"marker address")
                            with open(f"/proc/{pid}/mem","rb",buffering=0) as mem:
                                mem.seek(marker_addr); raw=mem.read(20)
                            marker=struct.unpack("=5I",raw)
                            need(marker[0]==MAGIC,"marker magic")
                            found.append(list(marker[1:]))
                    entry=None
                else: raise RuntimeError("syscall info")
            elif sig==signal.SIGTRAP and st>>16==4: pass
            else: deliver=sig
        need(not stderr.read_bytes(),f"{mode}: stderr nonempty")
        result=json.loads(stdout.read_text())
        record=dict(mode=mode,rep=rep,counts_count_error_requested_bytes=counts,
                    failed_mmap_markers=found,stops=stops,exit=0,
                    wall_seconds=time.monotonic()-start,maxrss_kib=usage.ru_maxrss,rows=result)
        (work/"receipt.json").write_text(json.dumps(record,sort_keys=True)+"\n")
        return record
    finally:
        signal.alarm(0); signal.signal(signal.SIGALRM,previous)
        if not done:
            try: os.kill(pid,signal.SIGKILL); os.waitpid(pid,0)
            except (ProcessLookupError,ChildProcessError): pass

def fingerprint(record):
    return (record["counts_count_error_requested_bytes"],
            [(r["peak_delta"],r["arena_peak_delta"]) for r in record["rows"]])

def main():
    need(len(sys.argv)==3,"usage: experiment.py PINNED_BIGINT.php NEW_EVIDENCE_DIR")
    need(sys.platform=="linux" and os.uname().machine=="x86_64","Linux x86_64 only")
    source=Path(sys.argv[1]).resolve(); root=Path(sys.argv[2]).resolve()
    data=source.read_bytes()
    need(hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()==LOCK,"source blob")
    root.mkdir(parents=True,exist_ok=False)
    version=subprocess.run(["php","-d","ffi.enable=true","-r",
        "echo PHP_VERSION, ':', PHP_INT_SIZE, ':', extension_loaded('FFI') ? 'yes' : 'no';"],
        capture_output=True,text=True,timeout=10,check=True)
    (root/"version.txt").write_text(version.stdout+"\n")
    need(version.stdout=="8.3.37:8:yes","exact PHP/FFI preflight")
    rows,oracle=vectors()
    (root/"probe.php").write_text(PHP)
    (root/"vectors.json").write_text(json.dumps(rows,sort_keys=True))
    (root/"oracle.json").write_text(json.dumps(oracle,sort_keys=True))
    negative=one(root,source,"negative",0)
    need(negative["failed_mmap_markers"]==[[0,0,0,0],[8,20,1,4294967295],[8,20,1,1],[0,0,0,0]],
         "outside/update/active/outside negative control")
    records={m:[] for m in MODES}
    for rep in range(REPS):
        # Alternate order to reduce systematic launch ordering bias.
        for mode in MODES if rep%2==0 else reversed(MODES):
            rec=one(root,source,mode,rep)
            need(not rec["failed_mmap_markers"],f"unexpected ENOMEM {mode}")
            need([r["id"] for r in rec["rows"]]==[v["id"] for v in rows],"row order")
            for r in rec["rows"]:
                exp=oracle[r["id"]] if mode in ("chained","split","marked") else (None,None)
                need((r["x"],r["y"])==exp,f"oracle {mode} {r['id']}")
            records[mode].append(rec)
    stable={m:all(fingerprint(r)==fingerprint(rs[0]) for r in rs) for m,rs in records.items()}
    comparisons={}
    for a,b in (("idle","marker_only"),("chained","split"),("split","marked"),("chained","marked")):
        comparisons[a+"__"+b]=[fingerprint(x)==fingerprint(y) for x,y in zip(records[a],records[b])]
    equal=all(stable.values()) and all(all(v) for v in comparisons.values())
    summary=dict(verdict="ISOLATED_NO_MEASURED_PERTURBATION" if equal else "ISOLATED_PERTURBATION_OR_VARIANCE",
        exact_oracle_pairs=len(rows)*REPS*3,stable=stable,comparisons=comparisons,
        source_blob=LOCK,source_sha256=hashlib.sha256(data).hexdigest(),php=version.stdout,
        provider_run=False,provider_acceptance=False,allocation_neutrality_proven=False,
        caps=dict(as_bytes=CAP,cpu_seconds=10,wall_seconds=25,fsize_bytes=1048576,syscall_stops=30000),
        caveat="Whole-process mmap/munmap/brk/mremap counts and requested lengths; no actual Zend allocation count. RSS/timing recorded, not equality criteria. No inference to actual provider pressure.")
    (root/"summary.json").write_text(json.dumps(summary,indent=2,sort_keys=True)+"\n")
    print(json.dumps(summary,sort_keys=True))

if __name__=="__main__": main()
