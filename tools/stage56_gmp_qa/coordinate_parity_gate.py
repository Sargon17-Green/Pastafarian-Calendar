#!/usr/bin/env python3
"""QA-only owner-approved source-bound parity gate; not Stage56 acceptance."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
import time

PROJECT = "PC-BRANCH-PHP-MALAY"
PROD = "fcaf1674d2c4125b6794fd37312f68d11aa2a8dd"
CANON = "cc2cf0b422757a5e7c33218ce30cffa8f99c6786"
CORE = "implementations/python/pastafari_calendar/core.py"
BRIDGE = "src/Patches/CanonicalJdnBoundary56.php"
F = -13334246
SHIFT = -1721425
PAIRS = [(F+a,F+b) for a,b in [(-2,-2),(-2,-1),(-1,1),(0,-1),(0,0),(0,1),(1,-1),(1,2),(2,2)]]
QUERIES = [(2,20),(2,21),(5,22),(3,30),(3,31),(4,32),(5,33)]
CAP = 536870912
PHP = r"""
require $argv[1].'/tests/bootstrap.php';
require_once $argv[1].'/src/Patches/CanonicalJdnBoundary56.php';
use Pastafari\Stage01\BootstrapKernel;
use Pastafari\Stage01\Patches\CanonicalJdnBoundary56 as B;
if(PHP_VERSION !== '8.3.37' || PHP_INT_SIZE !== 8 || extension_loaded('gmp')) throw new RuntimeException('TOOLCHAIN');
$k=new BootstrapKernel(); $b=new B($k); $s=B::SOURCE_COMMIT;
$c=(int)$argv[2]; $t=(int)$argv[3];
$p=B::translatedPair($c,$t,$s);
$counts=static function(int $a,int $z)use($k):array{
 $x=$k->dayCount($a);$y=$k->dayCount($z);
 return [$x->toString(),$y->toString(),$k->distance($a,$z)->toString(),$x->add($y)->toString(),$z<$a?1:($z===$a?2:3)];
};
$out=['pair'=>[$p['calculation'],$p['target']],
 'inverse'=>[B::toSourceJdn($p['calculation'],$s),B::toSourceJdn($p['target'],$s)],
 'counts'=>$counts($p['calculation'],$p['target']),
 'raw'=>$counts($c,$t),
 'double'=>$counts(B::toPhpJdn($p['calculation'],$s),B::toPhpJdn($p['target'],$s)),
 'left_only'=>$counts($p['calculation'],$t),'right_only'=>$counts($c,$p['target'])];
$r=$b->sauceOrder($c,$t,$s);
$out['bowls']=[];foreach(range(1,6)as $i)$out['bowls'][]=$r['bowls'][$i]->toString();
$out['order']=$r['orderAtDrop46'];$out['responses']=[];
foreach([[2,20],[2,21],[5,22],[3,30],[3,31],[4,32],[5,33]] as [$i,$seal]){
 $v=$b->askBowl($c,$t,$i,$seal,$s);$out['responses'][]=[$i,$seal,$v['first']->toString(),$v['step'],$v['nextBowlId']];
}
$out['rejects']=[];
foreach([
 ['InvalidArgumentException','STAGE56_COORDINATE_SOURCE_COMMIT',fn()=>B::toPhpJdn($c,str_repeat('0',40))],
 ['OutOfRangeException','STAGE56_COORDINATE_PHP_UNDERFLOW',fn()=>B::toPhpJdn(PHP_INT_MIN,$s)],
 ['OutOfRangeException','STAGE56_COORDINATE_SOURCE_OVERFLOW',fn()=>B::toSourceJdn(PHP_INT_MAX,$s)]
] as [$class,$message,$call]){
 try{$call();throw new LogicException('NOT_REJECTED');}
 catch(Throwable $e){if(get_class($e)!==$class||$e->getMessage()!==$message)throw $e;$out['rejects'][]=$message;}
}
echo json_encode($out,JSON_THROW_ON_ERROR);
"""
def run(args, deadline, limit=False):
    remaining = deadline-time.monotonic()
    if remaining <= 0:
        raise TimeoutError("wall budget")
    def limits():
        resource.setrlimit(resource.RLIMIT_AS,(CAP,CAP))
        resource.setrlimit(resource.RLIMIT_CPU,(min(120,int(remaining)+1),min(120,int(remaining)+1)))
    p=subprocess.run(args,capture_output=True,timeout=min(120,remaining),
                     preexec_fn=limits if limit else None,check=False)
    if p.returncode or p.stderr:
        raise RuntimeError(f"command failed exit={p.returncode} stderr={p.stderr[:4096]!r}")
    return p.stdout

def verify(root,sha,path,blob,deadline):
    def git(*args): return run(["git","-C",str(root),*args],deadline)
    if git("rev-parse","HEAD").decode().strip()!=sha or git("status","--porcelain","--untracked-files=all"):
        raise ValueError("checkout identity/cleanliness")
    if git("rev-parse",f"{sha}:{path}").decode().strip()!=blob:
        raise ValueError("locked blob mismatch")
    data=(root/path).read_bytes()
    if data!=git("show",f"{sha}:{path}") or git("diff","HEAD","--").strip():
        raise ValueError("tracked bytes mismatch")
    return hashlib.sha256(data).hexdigest()

def canonical(core,c,t):
    a,b=core.day_number(c),core.day_number(t)
    r=core.sauce(c,t)
    order=[x+1 for x in r.last_drop_permutation]
    responses=[]
    for i,seal in QUERIES:
        v=core.response_descriptor(r,i-1,seal)
        responses.append([i,seal,str(v.first),v.step,order[(order.index(i)+1)%6]])
    return dict(pair=[c+SHIFT,t+SHIFT],inverse=[c,t],
                counts=[str(a),str(b),str(abs(t-c)+1),str(a+b),1 if t<c else 2 if t==c else 3],
                bowls=list(map(str,r.bowls)),order=order,responses=responses,
                rejects=["STAGE56_COORDINATE_SOURCE_COMMIT","STAGE56_COORDINATE_PHP_UNDERFLOW","STAGE56_COORDINATE_SOURCE_OVERFLOW"])

def strict_equal(a,b):
    return json.dumps(a,sort_keys=True,separators=(",",":"))==json.dumps(b,sort_keys=True,separators=(",",":"))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--php-root",required=True,type=Path)
    parser.add_argument("--canonical-root",required=True,type=Path)
    parser.add_argument("--output",required=True,type=Path)
    args=parser.parse_args()
    deadline=time.monotonic()+900
    started=time.monotonic()
    ph,py,out=args.php_root.resolve(strict=True),args.canonical_root.resolve(strict=True),args.output.resolve()
    if ph==py or any(out==p or p in out.parents for p in (ph,py)) or out.exists():
        raise ValueError("require separate clean checkouts and new external output")
    pins=[(ph,PROD,BRIDGE,"10104e21335e04f59255e779e0963e22e6c38a4d"),
          (py,CANON,CORE,"e99f6a6b2413bed2f972ef24360a466df59e34cd")]
    hashes=[verify(*pin,deadline) for pin in pins]
    sys.dont_write_bytecode=True
    spec=importlib.util.spec_from_file_location("coordinate_locked_core",py/CORE)
    core=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=core;spec.loader.exec_module(core)
    if core.FOUNDATION_JDN!=F: raise ValueError("foundation")
    rows=[]
    for c,t in PAIRS:
        expected=canonical(core,c,t)
        actual=json.loads(run(["php","-n","-d","memory_limit=512M","-r",PHP,str(ph),str(c),str(t)],deadline,True))
        controls={k:actual.pop(k) for k in ("raw","double","left_only","right_only")}
        good=strict_equal(actual,expected) and all(not strict_equal(v,expected["counts"]) for v in controls.values())
        rows.append(dict(c=c,t=t,actual=actual,expected=expected,negative_controls=controls,pass_=good))
        usage=resource.getrusage(resource.RUSAGE_CHILDREN)
        if usage.ru_utime+usage.ru_stime>900: raise TimeoutError("CPU budget")
    if [verify(*pin,deadline) for pin in pins]!=hashes: raise ValueError("source changed")
    elapsed=time.monotonic()-started
    usage=resource.getrusage(resource.RUSAGE_CHILDREN)
    ok=len(rows)==9 and all(row["pass_"] for row in rows) and elapsed<=900 and usage.ru_utime+usage.ru_stime<=900
    report=dict(project_id=PROJECT,php_sha=PROD,canonical_sha=CANON,source_hashes=hashes,
                source_bound_coordinate_parity=ok,raw_parity=False,stage56_accepted=False,
                wall_seconds=elapsed,child_cpu_seconds=usage.ru_utime+usage.ru_stime,
                child_max_rss_kib=usage.ru_maxrss,rows=rows)
    out.parent.mkdir(parents=True,exist_ok=True)
    data=(json.dumps(report,sort_keys=True,separators=(",",":"))+"\n").encode()
    tmp=out.with_name(out.name+".tmp")
    with tmp.open("xb") as f: f.write(data)
    os.replace(tmp,out)
    print("SOURCE_BOUND_COORDINATE_PARITY", "PASS" if ok else "FAIL",hashlib.sha256(data).hexdigest())
    return 0 if ok else 1

if __name__=="__main__":
    try: sys.exit(main())
    except (OSError,ValueError,RuntimeError,KeyError,TypeError,subprocess.SubprocessError) as exc:
        print("COORDINATE_GATE_ERROR",repr(exc),file=sys.stderr)
        sys.exit(2)
