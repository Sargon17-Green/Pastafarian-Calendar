#!/usr/bin/env python3
"""Read-only diagnostic for verified B03 ZIP. Alters only local WASM export section."""
import hashlib, json, pathlib, subprocess, sys, tempfile, zipfile
ZIP_SHA="4cc772729a064fb6659c2f3c535ae90d369c00d106c7c41b87af8965bc62491d"
WASM_SHA="d167ba48b133989fceaa6caf460dca04f51515119fbb5b64294fe2cb7537af43"
def dec(b,i):
    n=s=0
    while True:
        x=b[i]; i+=1; n|=(x&127)<<s; s+=7
        if x<128: return n,i
def enc(n):
    r=bytearray()
    while n>=128: r.append(n&127|128); n>>=7
    r.append(n); return bytes(r)
def export_copy(b):
    assert b[:8]==b"\x00asm\x01\x00\x00\x00"
    i=8; out=b[:8]; changed=0
    while i<len(b):
        tag=b[i]; n,j=dec(b,i+1); payload=b[j:j+n]; i=j+n
        if tag==7:
            count,k=dec(payload,0)
            ext={b"qa_initial_bowls":53,b"qa_apply_drops":56,b"qa_post_stir12":57}
            payload=enc(count+len(ext))+payload[k:]+b"".join(enc(len(name))+name+b"\0"+enc(idx) for name,idx in ext.items())
            changed+=1
        out+=bytes([tag])+enc(len(payload))+payload
    assert changed==1
    return out
def main():
    p=pathlib.Path(sys.argv[1])
    assert hashlib.sha256(p.read_bytes()).hexdigest()==ZIP_SHA
    with zipfile.ZipFile(p) as z:
        assert z.testzip() is None
        b=z.read("oracle.wasm")
    assert hashlib.sha256(b).hexdigest()==WASM_SHA
    copy=export_copy(b)
    assert hashlib.sha256(copy).hexdigest()=="7aef56a450c29340d4f30b24f54194e1579aa6f2e0ffa720dcd386a0669520ab"
    with tempfile.TemporaryDirectory() as t:
        path=pathlib.Path(t)/"copy.wasm"; path.write_bytes(copy)
        js="""const e=new WebAssembly.Instance(new WebAssembly.Module(require('fs').readFileSync(process.argv[1]))).exports;
const fixture=e.fixture_foundation_bowl1_mod1000003();
const d=new DataView(e.memory.buffer);
function read(p){let x=0n;for(let i=d.getUint32(p,true);i>0;i--)x=(x<<30n)+BigInt(d.getUint32(p+4*i,true));return String(x)}
const final=Array.from({length:6},(_,i)=>read(28672+64*i));
e.qa_initial_bowls();
console.log(JSON.stringify({fixture,final,initial:Array.from({length:6},(_,i)=>read(28672+64*i))}));"""
        observed=json.loads(subprocess.check_output(["node","-e",js,str(path)],timeout=30))
    expected=[(1+i+1+1+2+2+k*k)**2+i+1 for i,k in enumerate((17,19,23,29,31,37))]
    assert list(map(int,observed["initial"]))==[2,4,6,8,10,12]
    assert all(a!=int(b) for a,b in zip(expected,observed["initial"]))
    print(json.dumps(dict(scope="CONFIRMED_MISMATCH_NOT_ACCEPTANCE",expected=expected,observed=observed)))
if __name__=="__main__": main()
