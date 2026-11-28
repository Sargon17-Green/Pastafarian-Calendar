"""Stage exact locked Git blobs, never normalize source or alter checkout.
The previous Windows hash rejection is investigated before the fixture runs.
"""
import os,subprocess,json
from pathlib import Path
from evidence_gate import (load_archive,source_lock,sha,blob,canonical,require,
    PY_COMMIT,PY_SHA,PY_BLOB,KT_COMMIT,ADAPTER_SHA)
REF="1222d2c7a42c1ca7ca40a7d3c0b6647a937f5dda"
def git(repo,*args):
    return subprocess.check_output(["git","-C",str(repo),*args],timeout=20)
def stage(repo,commit,path,dest,expected,expected_blob=None):
    require(git(repo,"rev-parse","HEAD").decode().strip()==commit,"checkout identity changed")
    oid=git(repo,"rev-parse",commit+":"+path).decode().strip()
    data=git(repo,"cat-file","blob",oid)
    require(sha(data)==expected and blob(data)==oid and (expected_blob is None or oid==expected_blob),"exact source blob differs")
    working=(repo/path).read_bytes()
    # Record actual bytes vs blob; no permissive normalization in source lock.
    same=working==data
    crlf=not same and b"\r" not in data and working==data.replace(b"\n",b"\r\n")
    require(same or crlf,"unexpected checkout transformation")
    dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open("xb") as f:f.write(data);f.flush();os.fsync(f.fileno())
    require(dest.read_bytes()==data,"staged byte mismatch")
    return {"path":path,"commit":commit,"blob":oid,"expected_sha256":expected,
        "checkout_sha256":sha(working),"checkout_bytes":len(working),"blob_bytes":len(data),
        "checkout_equal":same,"checkout_crlf_conversion":crlf,"staged_sha256":sha(dest.read_bytes())}
def main():
    archive=Path(os.environ["V278_ARCHIVE"]);pyroot=Path(os.environ["V278_PYROOT"])
    ktroot=Path(os.environ["V278_KTROOT"]);adapter=Path(os.environ["V278_ADAPTER"]);jar=Path(os.environ["V278_JAR"])
    inv,cats,orig=load_archive(archive)
    rows=[stage(Path("py-original"),PY_COMMIT,"tests/normative_reference.py",pyroot/"Python-Turkce"/PY_COMMIT/"tests/normative_reference.py",PY_SHA,PY_BLOB)]
    for x in inv:
        rows.append(stage(Path("kt-original"),KT_COMMIT,x["path"],ktroot/x["path"],x["sha256"],x["blob"]))
    rows.append(stage(Path("coordinator"),REF,"soak/runner/pilot_python_transport_v017.py",adapter,ADAPTER_SHA))
    with jar.open("xb") as f:f.write(orig["original-kotlin-v053.jar"])
    lock=source_lock(archive,pyroot,ktroot,adapter,jar)
    receipt={"schema":"SOAK_V291_EXACT_GIT_BLOB_STAGE/1","source_rows":len(rows),"rows":rows,
        "crlf_conversions":sum(x["checkout_crlf_conversion"] for x in rows),"source_lock":lock,
        "native_date_calls":0,"STOP_NEW_NATIVE_SOAK_DISPATCH":True}
    Path("evidence/source-stage.json").write_bytes(canonical(receipt)+b"\n")
    print("EXACT_BLOB_STAGE_PASS",len(rows),"CRLF",receipt["crlf_conversions"],flush=True)
if __name__=="__main__":main()
