"""Replay the exact rejected v291 artifact; no converter or fixture launch.
An isolated coordinator overlay moves four Linux-only resource imports into
their existing limit helpers, where Windows calls must fail explicitly.
"""
from pathlib import Path,PurePosixPath
import hashlib,io,json,os,subprocess,sys,zipfile,difflib
PIN="1222d2c7a42c1ca7ca40a7d3c0b6647a937f5dda"
ARTIFACT_SHA="3f6cab30a199f2a3d6f043d1e93c8ad6b7271c18fc22d7bab072da2249515806"
PATCHES={
"supervised_original_one_day_v043.py":"def _low_priority_limits(as_bytes:int):",
"supervised_original_python_kotlin_day_v045.py":"def _child_limits():",
"supervised_original_two_days_v053.py":"def _linux_limits(address_bytes):",
"supervised_next_two_days_v061.py":"def _linux_limits(address_bytes):"}
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(o):return json.dumps(o,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()
def insist(x,msg):
    if not x:raise ValueError(msg)
def git(*args):
    return subprocess.check_output(["git","-C","coordinator",*args],timeout=60)
def safe_extract(z,root,limit):
    names=z.namelist()
    insist(len(names)==len(set(names)) and sum(x.file_size for x in z.infolist())<=limit and z.testzip() is None,"archive inventory or CRC invalid")
    for x in z.infolist():
        p=PurePosixPath(x.filename)
        insist(not p.is_absolute() and ".." not in p.parts and "\\" not in x.filename and ":" not in x.filename and not (x.external_attr>>16)&0o170000==0o120000,"unsafe archive path")
        dest=root.joinpath(*p.parts)
        if x.is_dir():dest.mkdir(parents=True,exist_ok=True);continue
        dest.parent.mkdir(parents=True,exist_ok=True)
        with dest.open("xb") as f:f.write(z.read(x))
def main():
    evidence=Path("evidence").resolve();evidence.mkdir()
    insist(git("rev-parse","HEAD").decode().strip()==PIN,"coordinator HEAD mismatch")
    # Exact tracked bytes, no checkout newline transformation and no changes to original checkout.
    raw=git("archive","--format=zip",PIN,"soak/runner","soak/control")
    insist(len(raw)<=64*1024**2,"coordinator archive exceeds bound")
    overlay=Path("coordinator-overlay").resolve()
    # git archive may apply attributes / CRLF conversion. Use it only as
    # comparison evidence, never as the trusted source of the overlay.
    archive_view=Path("coordinator-archive-view").resolve()
    with zipfile.ZipFile(io.BytesIO(raw)) as z:safe_extract(z,archive_view,128*1024**2)
    entries=git("ls-tree","-r","-z",PIN,"--","soak/runner","soak/control").split(b"\0")
    insist(entries[-1]==b"","malformed tree listing")
    entries=entries[:-1]
    insist(len(entries)==90,"unexpected coordinator inventory")
    inventory=[];total=0;seen=set()
    for entry in entries:
        meta,path=entry.split(b"\t",1)
        mode,kind,oid=meta.decode("ascii").split(" ")
        name=path.decode("utf8");rel=PurePosixPath(name)
        insist(mode=="100644" and kind=="blob" and not rel.is_absolute() and ".." not in rel.parts and "\\" not in name and ":" not in name and rel.parts[:2] in (("soak","runner"),("soak","control")) and name not in seen,"unsafe tree entry")
        seen.add(name)
        n=int(git("cat-file","-s",oid).decode().strip())
        total+=n;insist(0<=n<=8*1024**2 and total<=128*1024**2,"blob budget")
        b=git("cat-file","blob",oid)
        insist(len(b)==n and hashlib.sha1(b"blob "+str(n).encode()+b"\0"+b).hexdigest()==oid,"blob bytes changed")
        archived=(archive_view/name).read_bytes()
        equal=archived==b
        crlf=not equal and b"\r" not in b and archived==b.replace(b"\n",b"\r\n")
        insist(equal or crlf,"unexplained git archive transformation "+name)
        dest=overlay/name;dest.parent.mkdir(parents=True,exist_ok=True)
        with dest.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
        insist(dest.read_bytes()==b,"staged blob mismatch")
        inventory.append({"path":name,"blob":oid,"bytes":n,"sha256":sha(b),"archive_sha256":sha(archived),"archive_equal":equal,"archive_crlf_conversion":crlf})
    insist(total==721393,"unexpected coordinator byte inventory")
    (evidence/"source-inventory.json").write_bytes(canon(inventory))
    print("EXACT_COORDINATOR_BLOBS",len(inventory),total,"CRLF",sum(x["archive_crlf_conversion"] for x in inventory),flush=True)
    runner=overlay/"soak/runner";patches=[]
    for name,anchor in PATCHES.items():
        f=runner/name;b=f.read_bytes()
        oid=git("rev-parse",PIN+":soak/runner/"+name).decode().strip()
        insist(git("cat-file","blob",oid)==b,"overlay source mismatch")
        s=b.decode("utf8");insist(s.count("\nimport resource\n")==1 and s.count(anchor+"\n")==1,"nonunique patch anchor")
        added=anchor+'\n    if os.name != "posix":\n        raise RuntimeError("Linux resource limits unavailable on this platform; historical launch forbidden")\n    import resource\n'
        v=s.replace("\nimport resource\n","\n",1).replace(anchor+"\n",added,1)
        insist(v.replace(added,anchor+"\n",1).replace("\nimport shutil\n","\nimport resource\nimport shutil\n",1)==s,"reverse diff differs")
        f.write_bytes(v.encode("utf8"));patches.append({"path":name,"blob":oid,"before":sha(b),"after":sha(f.read_bytes()),"diff":"".join(difflib.unified_diff(s.splitlines(True),v.splitlines(True),fromfile=name,tofile=name))})
    (evidence/"overlay.json").write_bytes(canon(patches))
    # No fake resource module; all original Linux admission and audit checks remain intact.
    sys.path.insert(0,str(runner))
    import importlib
    for name,anchor in PATCHES.items():
        m=importlib.import_module(name[:-3])
        insist(Path(m.__file__).resolve()==runner/name,"module loaded outside pinned overlay")
        fn=getattr(m,anchor.split("(")[0][4:])
        try:fn(*([1] if "bytes" in anchor else []))
        except RuntimeError as e:insist("historical launch forbidden" in str(e),"unexpected resource failure")
        else:raise RuntimeError("Windows historical limit helper did not refuse")
    artifact=Path("v291-original.zip")
    with artifact.open("xb") as f:
        subprocess.run(["gh","api","repos/Sargon17-Green/Pastafarian-Calendar/actions/artifacts/15285976973/zip"],stdout=f,check=True,timeout=60)
    b=artifact.read_bytes();insist(len(b)==42137 and sha(b)==ARTIFACT_SHA,"historical ZIP mismatch")
    root=Path("v291-replay").resolve()
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        insist(len(z.namelist())==64,"v291 member count mismatch")
        safe_extract(z,root,8*1024**2)
    stage=json.loads((root/"source-stage.json").read_bytes())
    insist(stage["source_rows"]==stage["crlf_conversions"]==66 and all(x["expected_sha256"]==x["staged_sha256"] for x in stage["rows"]),"source stage receipt invalid")
    base=root/"fixture-chain";ledger=base/"ledger"
    plan=json.loads((ledger/"run-plan.json").read_bytes())
    insist(plan["years"][0]["first_target_day"]=="-15055672" and plan["years"][0]["last_target_day"]=="-15055671","not miniature fixture plan")
    receipts=[]
    for e,o in [("REF-41",0),("REF-41",1),("PROD-KT-CY",0)]:
        work=base/"attempts"/e/str(o)
        j=lambda n:json.loads((work/n).read_bytes())
        r=j("process.json");i=j("identity.json");d=j("DONE.json");req=j("request.json")
        insist(req["scope"]=="QA_FROZEN_BYTES_ONLY" and d["owner"]==j("owner.json")==j("GO.json"),"fixture owner mismatch")
        insist(d["request_sha256"]==sha(canon(req)) and all(sha((work/n).read_bytes())==v for n,v in d["members"].items()),"DONE hash mismatch")
        insist(r["status"]=="EXITED" and r["exit_code"]==0 and (r["pid"],r["creation_filetime"])==(i["pid"],i["creation_filetime"]),"fixture process mismatch")
        insist(r["job_assigned_before_resume"] and r["cleanup_exit_confirmed"] and not r["killed_for_slowness"],"fixture lifecycle mismatch")
        if e=="REF-41" and o==0:
            a=j("adoption.json");insist(a["crash_exit"]==86 and a["child"]==i and a["owner"]==d["owner"] and a["new_processes"]==0,"adoption mismatch")
        receipts.append({"engine":e,"ordinal":o,"pid":r["pid"],"elapsed":r["elapsed_seconds"],"done_sha":sha((work/"DONE.json").read_bytes())})
    from recovery_store import CrashStore
    with CrashStore(ledger,plan) as s:
        before=s.incident();insist(before is not None,"missing persisted incident")
        replay=s.verify_and_recover()
        insist(replay["incident"]==before and replay["verified_existing_chunks"]==3 and replay["recovered_chunks"]==0,"recovery differs")
        insist(s.progress()["verified_comparisons_completed"]==0,"unexpected year comparison credit")
        try:s.pending_jobs()
        except RuntimeError:pass
        else:raise RuntimeError("dispatch after incident")
        insist(s.db.execute("pragma integrity_check").fetchone()==("ok",),"SQLite integrity failed")
    result={"schema":"SOAK_V293_WINDOWS_RECOVERY_REPLAY/1","coordinator_blobs":len(inventory),"coordinator_bytes":total,"coordinator_archive_crlf_conversions":sum(x["archive_crlf_conversion"] for x in inventory),"coordinator_inventory_sha256":sha(canon(inventory)),"input_artifact_id":15285976973,"input_sha256":ARTIFACT_SHA,
       "exact_v291_fixture_receipts":receipts,"source_rows":66,"checkout_crlf_conversions":66,
       "linux_helpers_fail_closed":4,"recovery":replay,"native_date_calls":0,"new_fixture_processes":0,
       "whole_year_credit":0,"admitted_engines":0,"STOP_NEW_NATIVE_SOAK_DISPATCH":True}
    (evidence/"result.json").write_bytes(canon(result));print(json.dumps(result),flush=True)
if __name__=="__main__":main()
