#!/usr/bin/env python3
"""QA-only sparse Karatsuba diagnostic; no production edits, no provider run.

2026-12-04 exact CI 47382613471/job 145214440138 failed chained: stderr nonempty.
Artifact 15864346642 downloaded and independently SHA256 verified:
605abfffb65bb407f121e6d2d4afeb5008e02e3926f101c2f4e5a68b644dba9b
ZIP CRC 26/26. No manifest (failed before final manifest generation).
PHP 8.3.37 FFI preflight reached arithmetic. Negative markers exactly
[0,0,0,0], [8,20,1,4294967295], [8,20,1,1], [0,0,0,0].
Idle and marker-only first repetition matched syscall metrics; not a full
perturbation gate. Chained emitted 20 rows, 183 warnings at BigInt.php:543;
15/20 c+a*b exact, all 20/20 small mul/div exact. Sparse cases 33x33,
33x128,64x64,128x128,256x256 failed. No split/marked result.

Root: addShiftedLimbs can create holes when offset exceeds count(out);
subAbsLimbs assumes contiguous indices, constructor array_values collapses
gaps. For B=10^9, a=b=B^32, original returned B^49 rather than B^64.
Local PHP 8.4.24, artifact-pinned original source, 55 vectors independently
generated, original exit 0, 21/55 rows wrong, 570 warning lines; temporary
one-line candidate exit 0, 55/55 exact mul AND add, zero stderr. Candidate
does not prove provider or general arithmetic acceptance; test exact PHP
8.3.37 next; do not dispatch provider or modify production. Local source
SHA256 85c94eda4bb3d046954ac7561a322da26191548d7deabb423b3b40e1e4c0cefe,
candidate db465b10a1c3e1177a049caed9532a7128f107a2c76bbd52c6be590b0fc883b0.
Local vectors SHA256 f670d34c2cfb5e097028e93a3e3fb62abe654e06541421ce0186363774c978ee.
Local original stdout SHA256 571d99032e11f4d00cf3b6f689d1cf2677dabae7e39a075199e64f2c96ef3fa4;
candidate stdout SHA256 50f6919b3e1ad74ea2609fafb3ab283253fa9d267e58613bc89f75422bd19620.
Runner below packages the independently executed local probe for reproducibility;
its Python wrapper has not yet been executed as a whole or accepted in CI.
"""
import hashlib,json,os,random,resource,subprocess,sys
from pathlib import Path

LOCK="3ec9a816ed2c704998018abab36efa5a8e98d20c"
ANCHOR="        $carry = 0;\n        $length = count($part);\n"
INSERT="        while (count($out) < $offset) $out[] = 0;\n"
PHP=r'''<?php
declare(strict_types=1);
require $argv[1];
use Pastafari\Stage01\BigInt;
$v=json_decode(file_get_contents($argv[2]),true,512,JSON_THROW_ON_ERROR);
foreach($v as $r){$a=BigInt::fromString($r['a']);$b=BigInt::fromString($r['b']);$c=BigInt::fromString($r['c']);$m=$a->mul($b);echo json_encode([$r['id'],$m->toString(),$c->add($m)->toString()]),"\n";}
'''
def need(ok,msg):
    if not ok: raise RuntimeError(msg)
def caps():
    resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
    resource.setrlimit(resource.RLIMIT_CPU,(10,10))
    resource.setrlimit(resource.RLIMIT_FSIZE,(1048576,1048576))
def main():
    need(len(sys.argv)==3,"usage: sparse_karatsuba_probe.py PINNED_BIGINT NEW_EVIDENCE_DIR")
    if hasattr(sys,"set_int_max_str_digits"):sys.set_int_max_str_digits(12000)
    b=Path(sys.argv[1]).read_bytes()
    need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==LOCK,"source lock")
    p=Path(sys.argv[2]).resolve();p.mkdir(parents=True,exist_ok=False)
    original=b.decode();need(original.count(ANCHOR)==1,"patch anchor")
    (p/"original.php").write_bytes(b)
    (p/"candidate.php").write_text(original.replace(ANCHOR,INSERT+ANCHOR))
    (p/"check.php").write_text(PHP)
    B=10**9;r=random.Random(1409);rows=[];oracle={}
    for a,b in [(1,1),(24,24),(32,32),(32,33),(33,33),(33,64),(33,128),(64,64),(64,128),(128,128),(256,256)]:
        for k in range(5):
            def v(n):
                if k==0:return B**n-1
                if k==1:return B**(n-1)+1234567
                if k==2:return B**(n-1)
                if k==3:return B**(n-1)+B**(n//2)+1
                return r.randrange(B**(n-1),B**n)
            x,y=v(a),v(b);c=B**max(a,b)-1;key=f"{a}x{b}:{k}"
            rows.append(dict(id=key,a=str(x),b=str(y),c=str(c)))
            oracle[key]=(str(x*y),str(c+x*y))
    (p/"vectors.json").write_text(json.dumps(rows))
    (p/"oracle.json").write_text(json.dumps(oracle,sort_keys=True))
    summary={}
    for name in ("original","candidate"):
        with (p/(name+".jsonl")).open("wb") as out,(p/(name+".stderr")).open("wb") as err:
            res=subprocess.run(["php","-d","memory_limit=512M",str(p/"check.php"),str(p/(name+".php")),str(p/"vectors.json")],
                stdout=out,stderr=err,timeout=25,preexec_fn=caps)
        result=[json.loads(s) for s in (p/(name+".jsonl")).read_text().splitlines()]
        need([x[0] for x in result]==[x["id"] for x in rows],"ordered corpus completeness")
        bad=[x[0] for x in result if tuple(x[1:])!=oracle[x[0]]]
        summary[name]=dict(exit=res.returncode,rows=len(result),bad=bad,warnings=len((p/(name+".stderr")).read_text().splitlines()))
    summary["php"]=subprocess.check_output(["php","-r","echo PHP_VERSION;"],timeout=10,text=True)
    summary["provider_run"]=False
    (p/"summary.json").write_text(json.dumps(summary,indent=2,sort_keys=True)+"\n")
    print(json.dumps(summary,sort_keys=True))
    need(summary["original"]["exit"]==0 and len(summary["original"]["bad"])==21 and summary["original"]["warnings"]>0,"original expected observed defect not reproduced")
    need(summary["candidate"]["exit"]==0 and not summary["candidate"]["bad"] and not summary["candidate"]["warnings"],"candidate isolated regression")
if __name__=="__main__":main()
