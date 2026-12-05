#!/usr/bin/env python3
"""Recover the six missing audits on immutable inputs from corrected V4 attempt 1."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
from zipfile import ZipFile

HEAD = "b2ec3c0b9301aa60d9501312c381fd4bf68b9cf4"
SOURCE = "560d6aa5807a7f766213a33835cce85eab0fa40c"
ANCHOR = "580711cbed658cbadaa2c4d12a8c5122ea292468"
RUNTIME = "e72d8beec82082134a752c9e23f131092bf1fe9e0f39d2c20c9de25bfbcfd4ac"
SHARDS = {
    4: (15812699763,"e2993883f0f292cd49a00f2fba587014ff8dfbf4f27e45d434eb8a5575b36e5b",(42,43,44)),
    6: (15812684750,"2a16bdd6f7cbd79a5b75f1b93448c404ac6d5d2d96004b661ebfdb2676b5a6f3",(60,61,62)),
}

def require(ok, detail):
    if not ok:
        raise ValueError(str(detail))

def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def prepare(shard, archive, out):
    artifact, expected, wanted = SHARDS[shard]
    require(digest(archive)==expected,"original zip digest")
    inputs=out/"input"
    inputs.mkdir()
    with ZipFile(archive) as z:
        names=z.namelist()
        require(len(set(names))==len(names)==68 and z.testzip() is None,"zip members/CRC")
        manifest={}
        for line in z.read("SHA256SUMS").decode("ascii").splitlines():
            sha,name=line.split("  ./",1)
            require(name not in manifest,"duplicate manifest entry")
            with z.open(name) as stream:
                require(hashlib.file_digest(stream,"sha256").hexdigest()==sha,name)
            manifest[name]=sha
        require(set(manifest)==set(names)-{"SHA256SUMS"},"incomplete manifest")
        def read(name):
            return z.read(name).decode().strip()
        require(read("project_id.txt")=="PC-BRANCH-BEFUNGE98-KYRGYZ" and
                read("branch.txt")=="qa-befunge98-stage1-order-isolation-20261008" and
                read("workflow_commit.txt")==read("source_commit.txt")==HEAD and
                read("qa_source_lock_commit.txt")==ANCHOR,"origin")
        require(read("exit_codes.txt").splitlines()==[f"python3_controls_shard_{shard}=0",
                f"native_shard_{shard}=0","exit_code=124"],"prior exit ledger")
        require(read("python3_controls.out").splitlines()[-1]=="CONTROLS_PASS" and
                read("control_order_status.txt")=="CONTROLS_BEFORE_NATIVE_PASS","prior control gate")
        pins=read("git_blob_pins.txt").splitlines()
        require(len(pins)==16,"expected 16 pins")
        for ln in pins:
            sha,name=ln.split()
            require(subprocess.check_output(["git","hash-object","--",name],text=True).strip()==sha,name)
        for i in range(shard*9,shard*9+9):
            d=f"case{i:03d}"
            audit_name=f"{d}/audit.json"
            complete=audit_name in names and bool(z.read(audit_name).strip())
            require(complete==(i not in wanted),"prior audit identity")
            if i in wanted:
                for filename in (f"{i:03d}.json", f"{i:03d}.jsonl.gz"):
                    (inputs/filename).write_bytes(z.read(f"{d}/{filename}"))
                r=json.loads((inputs/f"{i:03d}.json").read_bytes())
                require((r["index"],r["head"],r["workflow_commit"],r["runtime"],r["source"],r["schema"])==
                        (i,ANCHOR,HEAD,RUNTIME,SOURCE,"qa31cy-production-telemetry-v4"),"input identity")
                require(digest(inputs/f"{i:03d}.jsonl.gz")==r["trace_sha256"],"receipt binds trace")
    (out/"input_identity.json").write_text(json.dumps(dict(original_run=47274850550,attempt=1,head=HEAD,
            artifact=artifact,zip_sha256=expected,zip_entries=68,manifest_entries=67,cases=wanted,
            original_job={4:144846012417,6:144846012276}[shard],pins=pins),indent=2)+"\n")

def reconcile(shard,out):
    rows=[]
    for i in SHARDS[shard][2]:
        r=json.loads((out/"input"/f"{i:03d}.json").read_bytes())
        a=json.loads((out/f"audit-{i}.json").read_bytes())
        counts=Counter()
        dispatch=Counter()
        conditional=nested=ticks=0
        with gzip.open(out/"input"/f"{i:03d}.jsonl.gz","rt",encoding="ascii") as f:
            for line in f:
                row=json.loads(line)
                ticks+=1
                require(len(row)==6 and row[0]==ticks,"tick")
                for e in row[3]:
                    counts[e[0]]+=1
                    conditional+=int(e[0]=="command" and e[1] in ("|","_","w"))
                for d in row[5]:
                    dispatch[d["op"]]+=1
                    nested+=int(d["depth"]>0)
        require(ticks==a["ticks"]==r["ticks"] and counts==a["counts"]==r["event_counts"],"counts")
        require(dispatch==a["dispatch_counts"]==r["dispatch_counts"]=={"+":1,"k":1} and
                nested==a["nested_dispatch_count"]==r["nested_dispatch_count"]==1 and
                a["dispatch_count"]==r["dispatch_count"]==2 and a["k_rows"]==1,"dispatch")
        require(conditional==a["conditional_frames"] and counts["gate"]==len(r["gate"])==1
                and a["nested_dispatch_schema"] is True and a["stage1_accepted"] is r["stage1_accepted"] is False,"audit schema")
        rows.append(dict(index=i,ticks=ticks,audit_sha256=digest(out/f"audit-{i}.json"),
                         trace_sha256=r["trace_sha256"],receipt_sha256=digest(out/"input"/f"{i:03d}.json")))
    (out/"reconciled.json").write_text(json.dumps(rows,indent=2)+"\n")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=("prepare","reconcile"))
    p.add_argument("shard",type=int,choices=SHARDS)
    p.add_argument("out",type=Path)
    p.add_argument("--archive",type=Path)
    cli=p.parse_args()
    if cli.action=="prepare":
        prepare(cli.shard,cli.archive,cli.out)
    else:
        reconcile(cli.shard,cli.out)
