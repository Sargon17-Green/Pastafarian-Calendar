#!/usr/bin/env python3
"""Expansion B only. Reuse locked cgroup supervisor; never run historical corpus."""
import json, os, pwd, re, sys, uuid
from pathlib import Path
import bounded_candidate as b

BLOB = "b63ddcca2d500b65a45618790fb954ba0a76b26b"
BASE = "80e7ffd3fdadd9d2b2f9e44dd797fa272a86d498"
LOCKS = {"bounded_candidate.py": "40512c75b6220502df86778e6efdcba402cc9821",
         "candidate_numeric_consumer.v": "be924bf58e856a758b215627bb98f87dd5671929",
         "expansion_b_corpus.json": BLOB}
FIELDS = ["year_number", "cutlet_name", "day_in_cutlet", "month_name", "day_in_month"]
QA, REPO = b.QA, b.REPO

def save(path, data):
    with path.open("x", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")

def check(ok, message):
    if not ok:
        raise RuntimeError(message)

def repo():
    b.verify_repo()
    b.git("merge-base", "--is-ancestor", BASE, "HEAD")
    check(not b.git("diff", "--name-only", "5b92a19cd10359098852fe38d51d0f42614de69a", "HEAD", "--", "pastafari"), "candidate source drift")
    for p, sha in LOCKS.items():
        check(b.git("rev-parse", "HEAD:qa/post55/" + p) == sha and
              b.git("hash-object", str(QA / p)) == sha, "blob mismatch " + p)
    for p, sha in b.SOURCE_HASHES.items():
        check(b.digest(QA / p) == sha, "historic SHA256 mismatch " + p)
    c = json.loads((QA / "expansion_b_corpus.json").read_text())
    old = json.loads((QA / "corpus.json").read_text())["cases"]
    cases = c["cases"]
    pairs = lambda xs: {(x["A"], x["T"]) for x in xs}
    check(len(cases) == 24 and len(old) == 31 and len(pairs(cases) | pairs(old)) == 55, "corpus overlap/length")
    check([x["id"] for x in cases] == [f"B{i:02}" for i in range(1,25)], "order")
    check([x["tier"] for x in cases] == [1]*8+[2]*8+[3]*4+[4]*4, "tiers")
    check(c["fields"] == FIELDS and c["limits"] == {
        "wall_seconds":120,"process_group_memory_bytes":2147483648,"sequential":True,
        "retries":0,"first_timeout_or_oom":"STOP_REMAINDER_NOT_RUN"}, "policy")
    check(all(re.fullmatch(r"-?[0-9]+", x[k]) for x in cases for k in ("A","T")), "decimal inputs")
    check(all(abs(int(x["A"])+15055671)<=125000 and abs(int(x["T"])-int(x["A"]))<=125000 for x in cases), "envelope")
    return cases

def manifest():
    return {p:b.digest(QA/p) for p in sorted(set(b.SOURCE_HASHES)|set(LOCKS)|{"expansion_b.py"})}

def numeric_shape(v):
    return (isinstance(v,list) and len(v)==5 and isinstance(v[0],str)
            and re.fullmatch(r"-?(0|[1-9][0-9]*)",v[0])
            and all(type(n) is int and n>0 for n in v[1:])
            and v[1]<=17 and v[3]<=47)

def load_expected(path, sha, source, cases):
    check(b.digest(path)==sha, "independently pinned expected SHA256 mismatch")
    e=json.loads(path.read_text(encoding="utf-8"))
    check(e["schema"]=="post55-expansion-B-numeric-v1" and e["source_sha"]==source and
          e["corpus_blob"]==BLOB and e["source_sha256"]==manifest(), "freeze provenance mismatch")
    b.git("merge-base","--is-ancestor",source,"HEAD")
    check(len(e["cases"])==24,"incomplete numeric freeze")
    for x,c in zip(e["cases"],cases):
        check({k:x[k] for k in c}==c and numeric_shape(x["indices"]),"expected pair/shape mismatch")
    return e

def map_expected(e):
    doc=(REPO/"docs/SOURCE_LANGUAGE_CATALOG.md").read_text(encoding="utf-8")
    cuts=b.table(doc,"## ቆራጮች",17)
    months=b.table(doc,"## ወራት",47)
    check(cuts[8]==b.CUTLET8 and all(months[i]==n for i,n in b.MONTH_SENTINELS.items()),"catalog sentinels")
    mapped=[]
    for x in e["cases"]:
        y,ci,dc,mi,dm=x["indices"]
        mapped.append({**x,"fields":[y,cuts[ci],str(dc),months[mi],str(dm)]})
    return mapped

def run_batch(mode, user, executable, out, cases, mapped=None):
    check(os.geteuid()==0 and user.pw_uid!=0 and executable.is_absolute() and executable.is_file(),"root supervisor/nonroot child/absolute executable")
    out.mkdir(parents=True,exist_ok=False)
    parent=b.CG/("post55-expansion-b-"+uuid.uuid4().hex)
    done=[]
    parent_created=False
    failure=None
    try:
        check("memory" in b.read(b.CG/"cgroup.controllers").split(),"no cgroup-v2 memory")
        if "memory" not in b.read(b.CG/"cgroup.subtree_control").split():
            b.write(b.CG/"cgroup.subtree_control","+memory")
        parent.mkdir(); parent_created=True
        b.write(parent/"cgroup.subtree_control","+memory")
        b.controls(parent,user,out)
        ctrl=out/"cgroup-controls"
        pos,tout,oom=[json.loads((ctrl/f"control-{n}.json").read_text()) for n in ("positive","timeout","aggregate-oom")]
        check(pos["exit"]==0 and not pos["orphan_after_parent"] and not any(pos["memory_events_delta"].values())
              and tout["exit"]==-9 and oom["memory_events_delta"].get("oom_kill",0)>0
              and all(r["populated"]==0 for r in (pos,tout,oom)), "control evidence mismatch")
        records=out/"cases"; records.mkdir()
        js="""const {sauce}=require('./qa/post55/phase_oracle.js');
const {partialDate,selection}=require('./qa/post55/partial_date_oracle.js');
const {dateIndices}=require('./qa/post55/date_oracle.js');
console.log(JSON.stringify(dateIndices(sauce,partialDate,selection,BigInt(process.argv[1]),BigInt(process.argv[2]))));"""
        for i,c in enumerate(cases):
            failure={"id":c["id"],"status":"ERROR"}
            label=mode+"-"+c["id"]
            argv=[str(executable),"-e",js,"--",c["A"],c["T"]] if mode=="oracle" else [str(executable),c["A"],c["T"]]
            r=b.bounded(parent,label,argv,user,records)
            failure.update(r)
            check(r["status"]=="PASS" and r["exit"]==0 and r["elapsed_seconds"]<=120
                  and r["memory_peak"]<=2147483648 and not r["orphan_after_parent"]
                  and r["populated"]==0 and not any(r["memory_events_delta"].values()), "case resource/exit failure")
            check(not (records/(label+".stderr")).read_bytes(),"nonempty stderr")
            lines=(records/(label+".stdout")).read_text(encoding="utf-8").splitlines()
            if mode=="oracle":
                check(len(lines)==2 and lines[0].startswith("POST55_PHASE_ORACLE_PASS"),"unexpected oracle stdout")
                v=json.loads(lines[1])
                check(numeric_shape(v),"numeric shape")
                result={**c,"indices":v}
            else:
                check(len(lines)==1 and lines[0].startswith("POST55_CANDIDATE_RESULT="),"candidate stdout shape")
                v=lines[0].split("=",1)[1].split("|")
                failure.update(expected=mapped[i]["fields"],actual=v)
                check(v==mapped[i]["fields"],"five-field mismatch")
                result={**mapped[i],"actual":v}
            save(records/(label+".comparison.json"),{**result,"metrics":r})
            done.append({**result,"metrics":r})
            failure=None
        return done
    except Exception as exc:
        # If controls fail, all cases are NOT_RUN; if a case fails, exclude it from remaining.
        save(out/"incomplete.json",{"completed":done,"failure":failure or {"status":"CONTROL_OR_SETUP_ERROR"},
             "error":str(exc),"remaining_not_run":cases[len(done)+(1 if failure else 0):]})
        raise
    finally:
        if parent_created:
            b.write(parent/"cgroup.kill",1); b.wait_empty(parent); parent.rmdir()

def main():
    cases=repo()
    args=sys.argv[1:]
    if len(args)==4 and args[0]=="oracle":
        _,name,exe,folder=args
        out=Path(folder).resolve()
        done=run_batch("oracle",pwd.getpwnam(name),Path(exe),out,cases)
        e={"schema":"post55-expansion-B-numeric-v1","source_sha":b.git("rev-parse","HEAD"),
           "corpus_blob":BLOB,"source_sha256":manifest(),
           "cases":[{k:v for k,v in x.items() if k!="metrics"} for x in done]}
        p=out/"expected-numeric.json"; save(p,e)
        (out/"expected-numeric.sha256").write_text(b.digest(p)+"  expected-numeric.json\n")
        print("EXPANSION_B_NUMERIC_FREEZE_PASS CASES=24/24 FIELDS=120/120 SHA256="+b.digest(p),flush=True)
    elif len(args)==5 and args[0]=="prepare":
        _,expected,sha,source,folder=args
        out=Path(folder).resolve(); out.mkdir(parents=True,exist_ok=False)
        e=load_expected(Path(expected),sha,source,cases)
        save(out/"expected-mapped.json",{"expected_numeric_sha256":sha,"docs_blob":b.DOCS_BLOB,"cases":map_expected(e)})
    elif len(args)==8 and args[0]=="candidate":
        _,name,exe,expected,sha,source,mapped,folder=args
        e=load_expected(Path(expected),sha,source,cases)
        m=map_expected(e)
        check(json.loads(Path(mapped).read_text())=={"expected_numeric_sha256":sha,"docs_blob":b.DOCS_BLOB,"cases":m},"pre-candidate mapping mismatch")
        out=Path(folder).resolve()
        done=run_batch("candidate",pwd.getpwnam(name),Path(exe),out,cases,m)
        peak=max(x["metrics"]["memory_peak"] for x in done)
        wall=max(x["metrics"]["elapsed_seconds"] for x in done)
        save(out/"candidate-summary.json",{"status":"PASS","cases":"24/24","fields":"120/120","results":done,
             "candidate_head":b.git("rev-parse","HEAD"),"numeric_sha256":sha,"mapped_sha256":b.digest(Path(mapped)),
             "memory_peak":peak,"memory_margin_bytes":2147483648-peak,"wall_max_seconds":wall,"wall_margin_seconds":round(120-wall,3),
             "scope":"finite sampled pairs only; no SLA"})
        print("EXPANSION_B_CANDIDATE_PASS CASES=24/24 FIELDS=120/120",flush=True)
    else:
        raise RuntimeError("oracle USER ABS_NODE OUT | prepare EXPECTED SHA SOURCE OUT | candidate USER ABS_BIN EXPECTED SHA SOURCE MAPPED OUT")
if __name__=="__main__":
    main()
