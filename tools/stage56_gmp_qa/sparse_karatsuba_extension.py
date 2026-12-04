#!/usr/bin/env python3
"""Isolated sparse Karatsuba extension; Python integer oracle, no provider."""
import hashlib, json, pathlib, resource, subprocess, sys
sys.set_int_max_str_digits(30000)
B = 10**9
source, out = map(pathlib.Path, sys.argv[1:3])
out.mkdir(parents=True, exist_ok=False)
raw = source.read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest() == '3ec9a816ed2c704998018abab36efa5a8e98d20c'
anchor = b'private static function addShiftedLimbs(array &$out, array $part, int $offset): void\n    {\n'
assert raw.count(anchor) == 1
candidate = raw.replace(anchor, anchor+b'        while (count($out) < $offset) $out[] = 0;\n')
assert hashlib.sha256(candidate).hexdigest() == 'db465b10a1c3e1177a049caed9532a7128f107a2c76bbd52c6be590b0fc883b0'
rows = []
def add(a,b,c):
    rows.append([str(a),str(b),str(c)])
for n,m in [(31,65),(32,129),(33,34),(33,257),(34,513),(65,129),(129,257),(257,513)]:
    for a,b in [(B**(n-1),B**(m-1)), (B**(n-1)+1,B**(m-1)+B**(m//2)), (B**n-1,B**m-1), (B**(n-1)+B**(n//2)-1,B**(m-1)+B-1)]:
        for x,y in [(a,b),(-a,b),(a,-b),(-a,-b),(b,a)]:
            for c in [0,-x*y,-x*y-1,-x*y+1,B**(n+m)-1]: add(x,y,c)
    for x in [0,1,-1,B**(m-1),-B**(m-1)]:
        add(0,x,-1); add(x,0,1)
# A cancellation case at a new geometry independently witnesses the defect.
expected = [[str(int(a)*int(b)),str(int(c)+int(a)*int(b)),str(int(c)-int(a)*int(b))] for a,b,c in rows]
(out/'vectors.json').write_text(json.dumps(rows))
(out/'oracle.json').write_text(json.dumps(expected))
(out/'check.php').write_text('''<?php
require $argv[1];
use Pastafari\\Stage01\\BigInt;
foreach(json_decode(file_get_contents($argv[2]),true,512,JSON_THROW_ON_ERROR) as [$a,$b,$c]) {
  $a=BigInt::fromString($a); $b=BigInt::fromString($b); $c=BigInt::fromString($c); $m=$a->mul($b);
  echo json_encode([$m->toString(),$c->add($m)->toString(),$c->sub($m)->toString()]),"\\n";
}
''')
def limits():
    resource.setrlimit(resource.RLIMIT_AS,(512*1024**2,)*2)
    resource.setrlimit(resource.RLIMIT_CPU,(30,30))
    resource.setrlimit(resource.RLIMIT_FSIZE,(64*1024**2,)*2)
summary={}
for label,data in [('original',raw),('candidate',candidate)]:
    p=out/(label+'.php'); p.write_bytes(data)
    with (out/(label+'.jsonl')).open('wb') as stdout,(out/(label+'.stderr')).open('wb') as stderr:
        r=subprocess.run(['php','-d','memory_limit=256M',str(out/'check.php'),str(p),str(out/'vectors.json')],stdout=stdout,stderr=stderr,timeout=40,preexec_fn=limits)
    actual=[json.loads(line) for line in (out/(label+'.jsonl')).read_text().splitlines()]
    assert r.returncode==0 and len(actual)==len(expected)
    bad=[i for i,(a,b) in enumerate(zip(actual,expected)) if a!=b]
    summary[label]={'exit':r.returncode,'rows':len(actual),'bad_count':len(bad),'first_bad':bad[:10],'stderr_bytes':(out/(label+'.stderr')).stat().st_size}
assert summary['original']['bad_count']>0
assert summary['candidate']['bad_count']==0 and summary['candidate']['stderr_bytes']==0
summary['php']=subprocess.check_output(['php','-r','echo PHP_VERSION;'],text=True)
(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary))
