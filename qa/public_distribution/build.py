#!/usr/bin/env python3
"""Deterministic, allowlisted public source candidate. Does not publish."""
import hashlib, json, re, subprocess, sys, zipfile
from pathlib import Path, PurePosixPath
ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/"qa/public_distribution"
PINS=json.loads((BASE/"pins.json").read_text())
VERSION="0.1.0"
LICENSE_ID="LicenseRef-Flying-Spaghetti-Monster"
def sha(raw): return hashlib.sha256(raw).hexdigest()
def blob(raw): return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def git(*args): return subprocess.check_output(["git","-C",str(ROOT),*args],timeout=30)
def build(out):
    assert PINS["version"]==VERSION and PINS["license_id"]==LICENSE_ID
    files=PINS["files"]
    assert len(files)==39 and len([p for p in files if p.startswith("pastafari/")])==35
    payload={}
    for name,pin in sorted(files.items()):
        raw=(ROOT/name).read_bytes()
        assert blob(raw)==pin and git("show","HEAD:"+name)==raw,name
        if name!="v.mod":
            assert git("show",PINS["historical_source"]+":"+name)==raw,name
        if name.startswith("pastafari/"): dest="modules/"+name
        elif name=="qa/post55/external_consumer.v": dest="consumer/main.v"
        else: dest=name
        assert dest not in payload
        payload[dest]=raw
    assert b"version: '0.1.0'" in payload["v.mod"]
    assert b"license: 'LicenseRef-Flying-Spaghetti-Monster'" in payload["v.mod"]
    assert blob(payload["LICENSE"])=="121ab14bf688a5634ef7d32f86698c44dca5c4b3"
    payload["README.md"]=(BASE/"README.md").read_bytes()
    payload["pins.json"]=(BASE/"pins.json").read_bytes()
    payload["consumer/v.mod"]=b"Module {\n name: 'external_consumer'\n version: '0.0.1'\n dependencies: []\n}\n"
    payload["RELEASE-NOTES.md"]=b"# 0.1.0 source preview\n\nInitial bounded public source candidate, Amharic calendar names. Prior independent sample: 55 pairs, 275 fields. Source algorithm and original license unchanged. Ubuntu 24.04 x86_64, V 0.5.2 7647ce1. No general-domain guarantee, production SLA, Windows/macOS or registry install claim. See README.md and LICENSE.\n"
    for name,raw in payload.items():
        q=PurePosixPath(name)
        assert not q.is_absolute() and ".." not in q.parts and "\\" not in name
        assert not name.endswith("_test.v") and not any(x.startswith(".") for x in q.parts)
        assert not re.search(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}|/PC-BRANCH-V-AMHARIC-|libfile_[0-9a-f]{20,}",raw),name
    payload["SHA256SUMS"]="".join(f"{sha(raw)}  {name}\n" for name,raw in sorted(payload.items())).encode()
    out.mkdir(parents=True,exist_ok=False)
    name="V-AMHARIC-0.1.0-SOURCE.zip"
    def write(path):
        with zipfile.ZipFile(path,"w",compression=zipfile.ZIP_STORED) as z:
            for name,raw in sorted(payload.items()):
                entry=zipfile.ZipInfo(name,(1980,1,1,0,0,0))
                entry.create_system=3
                entry.external_attr=0o100644<<16
                z.writestr(entry,raw)
    a=out/name
    b=out/"repeat.zip"
    write(a);write(b)
    assert a.read_bytes()==b.read_bytes()
    b.unlink()
    with zipfile.ZipFile(a) as z:
        assert z.testzip() is None and z.namelist()==sorted(payload)
        assert all(z.read(n)==r for n,r in payload.items())
    (out/"archive.sha256").write_text(f"{sha(a.read_bytes())}  {name}\n")
    (out/"receipt.json").write_text(json.dumps({"candidate_commit":git("rev-parse","HEAD").decode().strip(),"source_baseline":PINS["historical_source"],"version":VERSION,"license":LICENSE_ID,"members":len(payload),"production_source_files":35,"archive_sha256":sha(a.read_bytes()),"archive_bytes":a.stat().st_size,"reproducible":True,"crc":"PASS","published":False},indent=2)+"\n")
    print("PUBLIC_SOURCE_CANDIDATE_ARCHIVE_VERIFIED_NOT_PUBLISHED")
if __name__=="__main__":
    if len(sys.argv)!=2 or not __debug__: raise SystemExit("usage: build.py OUTPUT_DIR (assertions required)")
    build(Path(sys.argv[1]).resolve())
