#!/usr/bin/env python3
"""B06 synthetic small-family Native weave QA; not public calendar or Option B acceptance."""
import hashlib, json, pathlib, subprocess, sys, time
from stage02_calendar_weave_boundary_qa import SMALL, enumerate_words, canonical_rank_key

LOCK = "70267bb5730678f81d6138a2224d6b8d9a193eb8"
SOURCE = pathlib.Path("oracle/normative_calendar_wide.wat")
WRAPPER = """
  (func (export "qa_b06_lengths") (result i32) (global.get $s_WS_LENGTHS))
  (func (export "qa_b06_build") (param $m i32) (param $length i32) (result i32)
    (call $s_init_constants)
    (global.set $s_MONTH_COUNT (local.get $m))
    (global.set $s_YEAR_LENGTH (local.get $length))
    (call $s_wp_build (global.get $s_N))
    (call $s_rank_small (global.get $s_N)))
  (func (export "qa_b06_word") (param $rank i32) (result i32)
    (if (i32.or (i32.le_s (local.get $rank) (i32.const 0))
                (i32.gt_u (local.get $rank) (call $s_rank_small (global.get $s_N))))
      (then (return (i32.const 0))))
    (call $s_from_u64 (global.get $s_RESULT) (i64.extend_i32_u (local.get $rank)))
    (drop (call $s_wf_unrank3 (global.get $s_RESULT)))
    (global.get $s_WF_OUT))
"""
JS = r"""
const fs = require('node:fs');
const need = (p, m) => { if (!p) throw Error(m); };
(async () => {
  const input = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const {instance} = await WebAssembly.instantiate(fs.readFileSync(process.argv[3]));
  const e = instance.exports;
  let words = 0, offsets = 0, rejected = 0;
  for (const family of input.families) {
    const L = family.lengths, total = L.reduce((a,b)=>a+b,0);
    let view = new DataView(e.memory.buffer);
    const ptr = e.qa_b06_lengths();
    L.forEach((n,i)=>view.setUint32(ptr+4*i,n,true));
    const count = e.qa_b06_build(L.length,total);
    need(count === family.words.length, 'cardinality '+L+' '+count);
    for (const bad of [-1,0,count+1]) {
      need(e.qa_b06_word(bad)===0,'QA wrapper accepted invalid rank '+bad);
      rejected++;
    }
    for (let i=0;i<count;i++) {
      const p=e.qa_b06_word(i+1);
      need(p!==0,'null word '+L+' '+(i+1));
      view=new DataView(e.memory.buffer);
      const actual=Array.from({length:total},(_,j)=>view.getUint32(p+4*j,true));
      const expected=family.words[i];
      need(actual.length===expected.length && actual.every((v,j)=>v===expected[j]),
        'word mismatch '+JSON.stringify({L,rank:i+1,actual,expected}));
      const seen=new Map(), pairs=actual.map(x=>[x,seen.set(x,(seen.get(x)||0)+1).get(x)]);
      need(JSON.stringify(pairs)===JSON.stringify(family.pairs[i]),'host-derived offset mismatch');
      console.log(JSON.stringify({lengths:L,rank:i+1,actual,pairs}));
      words++; offsets+=total;
    }
  }
  need(words===191 && rejected===15,'coverage');
  console.log(JSON.stringify({gate:'B06_SMALL_WEAVE_NATIVE_PASS',words,offsets,rejected,
    offset_scope:'host-derived from actual Native word',invalid_rank_scope:'QA wrapper only',
    production_integration:false,public_five_field_pass:false,stage02_accepted:false}));
})().catch(e=>{console.error(e.stack);process.exitCode=1;});
"""

def main():
    out=pathlib.Path(sys.argv[1]); out.mkdir(parents=True,exist_ok=True)
    source=SOURCE.read_bytes()
    blob=hashlib.sha1(b"blob "+str(len(source)).encode()+b"\0"+source).hexdigest()
    if blob!=LOCK: raise RuntimeError("source lock drift")
    families=[]
    for L in SMALL:
        words=sorted(enumerate_words(L),key=canonical_rank_key)
        families.append(dict(lengths=L,words=words,
            pairs=[[(v,w[:i+1].count(v)) for i,v in enumerate(w)] for w in words]))
    if [len(x["words"]) for x in families]!=[14,37,19,71,50]:
        raise RuntimeError("independent enumeration cardinality drift")
    (out/"expected.json").write_text(json.dumps(dict(families=families),separators=(",",":"))+"\n")
    s=source.decode("utf-8").rstrip()
    if not s.endswith(")") or "qa_b06_" in s: raise RuntimeError("module anchor")
    wat=out/"small-weave.wat"; wasm=out/"small-weave.wasm"; js=out/"native.cjs"
    wat.write_text(s[:-1]+"\n"+WRAPPER+"\n)\n")
    js.write_text(JS)
    for cmd in (["wat2wasm",str(wat),"-o",str(wasm)],["wasm-validate",str(wasm)],["node","--check",str(js)]):
        subprocess.run(cmd,check=True,timeout=60)
    start=time.monotonic(); peak=0; reason=None
    with (out/"native.jsonl").open("wb") as stdout,(out/"native.stderr").open("wb") as stderr:
        p=subprocess.Popen(["node","--max-old-space-size=256",str(js),str(out/"expected.json"),str(wasm)],stdout=stdout,stderr=stderr)
        try:
            while p.poll() is None:
                try:
                    for line in pathlib.Path(f"/proc/{p.pid}/status").read_text().splitlines():
                        if line.startswith("VmRSS:"): peak=max(peak,int(line.split()[1])*1024)
                except (FileNotFoundError,ProcessLookupError): pass
                if peak>1073741824: reason="sampled_rss"; break
                if time.monotonic()-start>120: reason="watchdog"; break
                time.sleep(.02)
        finally:
            if p.poll() is None: p.kill()
            rc=p.wait(timeout=5)
    receipt=dict(project="PC-BRANCH-WAT-SPANISH",source_blob=blob,exit_code=rc,
        elapsed_seconds=time.monotonic()-start,peak_sampled_rss_bytes=peak,
        watchdog_seconds=120,sampled_rss_limit_bytes=1073741824,reason=reason,
        sha256={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (wat,wasm,js,out/"expected.json",out/"native.jsonl",out/"native.stderr")},
        stage02_accepted=False)
    (out/"receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(json.dumps(receipt))
    if rc or reason: raise SystemExit(1)
    if (out/"native.stderr").stat().st_size: raise RuntimeError("unexpected stderr")
    print((out/"native.jsonl").read_text().splitlines()[-1])

if __name__=="__main__": main()
