#!/usr/bin/env python3
"""Independent historical Stage45 evidence adjudicator. No calendar calculation or metadata write."""
import hashlib, io, json, os, pathlib, re, subprocess, zipfile
ROOT = pathlib.Path(__file__).resolve().parent
LOCK = json.loads((ROOT / "historical-inventory.json").read_text(encoding="utf-8"))
REPO = LOCK["repository"]
SHA = LOCK["sha"]
RUN = LOCK["run_id"]
PENDING = "a6303ab5cda58b573889d0a6edcf0e20605caa3df317fcfb54b24c7126b08c10"
FROZEN = "0d2d139811849348943aa14019e5a80256dbd49a690c2ae6773b11e8457f8f05"
PROPOSED = "5c5f1abbc1f435d6c9a9e5cbc0414fb98846e31d8e6642cc3e4cd01a66653025"
BASE = "700d20392f97757c97dd7a92a3e343263bd12c4b"
QA_BRANCH = "qa/powershell-tagalog-stage45-adjudication-20261207"
def require(ok, why):
    if not ok: raise ValueError(why)
def h(b): return hashlib.sha256(b).hexdigest()
def command(args, timeout=60):
    p = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout, check=False)
    require(p.returncode == 0, f"command failed: {args[0]} exit={p.returncode}")
    return p.stdout
def api(path): return json.loads(command(["gh","api",f"repos/{REPO}/{path}"]))
def blob(sha): return command(["git","show",sha+":DEVELOPMENT_STAGE.md"])
def kv(b):
    d = {}
    for line in b.decode("utf-8-sig",errors="strict").splitlines():
        if not line: continue
        k, sep, v = line.partition("=")
        require(sep and k and k not in d,"invalid or duplicate metadata key")
        d[k] = v
    return d
def check_map(actual, expected):
    for k,v in expected.items(): require(actual.get(k)==str(v),"field mismatch "+k)
def once(data, markers):
    lines=data.decode("utf-8-sig",errors="strict").splitlines()
    for marker in markers: require(lines.count(marker)==1,"missing or duplicate marker "+marker)
    return lines
def check_run(r, run, sha):
    require(r["id"]==run and r["run_attempt"]==1 and r["event"]=="push" and
            r["status"]=="completed" and r["conclusion"]=="success" and
            r["head_sha"]==sha and r["head_branch"]==LOCK["branch"] and
            r["repository"]["id"]==r["head_repository"]["id"]==LOCK["repository_id"] and
            r["repository"]["full_name"]==r["head_repository"]["full_name"]==REPO and
            r["path"]==".github/workflows/canonical-names-lock.yml","historical run identity")
def norm_job(x):
    return dict(id=x["id"],name=x["name"],conclusion=x["conclusion"],
                steps=[dict(number=s["number"],name=s["name"],conclusion=s["conclusion"]) for s in x.get("steps",[])])
def norm_art(x):
    return {k:x[k] for k in ("id","name","size_in_bytes","digest")}
def binding(x,run,sha):
    r=x["workflow_run"]
    require(not x["expired"] and r["id"]==run and r["head_sha"]==sha and
            r["head_branch"]==LOCK["branch"] and r["repository_id"]==r["head_repository_id"]==LOCK["repository_id"],
            "artifact binding")
def download(x,run,sha):
    binding(x,run,sha)
    require(0<x["size_in_bytes"]<=32*1024*1024,"artifact size limit")
    b=command(["gh","api",f"repos/{REPO}/actions/artifacts/{x['id']}/zip"],120)
    require(len(b)==x["size_in_bytes"] and "sha256:"+h(b)==x["digest"],"artifact digest/size")
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        infos=z.infolist()
        names=[i.filename for i in infos]
        require(len(names)==len(set(names)) and len(names)<=40 and sum(i.file_size for i in infos)<=32*1024*1024,"ZIP member bounds")
        require(z.testzip() is None,"ZIP CRC")
        return {n:z.read(n) for n in names}
def member_set(files,names):
    require(set(files)==set(names),"unexpected ZIP members")
def exact_inventory(j, a):
    require(j["total_count"]==len(j["jobs"])==22 and a["total_count"]==len(a["artifacts"])==23,"inventory count/pagination")
    require(sorted(map(norm_job,j["jobs"]),key=lambda x:x["id"])==LOCK["jobs"],"exact jobs/steps mismatch")
    require(all(x["run_id"]==RUN and x["status"]=="completed" and x["head_sha"]==SHA for x in j["jobs"]),"job identity")
    require(sorted(map(norm_art,a["artifacts"]),key=lambda x:x["id"])==LOCK["artifacts"],"exact artifact inventory mismatch")
    for x in a["artifacts"]: binding(x,RUN,SHA)
    return {x["id"]:x for x in a["artifacts"]}
def projection(pending,frozen):
    require(h(pending)==PENDING and h(frozen)==FROZEN,"metadata digest lock")
    lines=pending.decode("utf-8").splitlines()
    suffix="\n"+"\n".join(lines[-27:])+"\n"
    require(all(s.startswith("STAGE45_") for s in lines[-27:]) and pending.endswith(suffix.encode()),"suffix")
    proj=pending[:-len(suffix.encode())].replace(b"CURRENT_STAGE=45\n",b"CURRENT_STAGE=44\n",1).replace(b"CURRENT_DISCOVERY=30\n",b"CURRENT_DISCOVERY=29\n",1)
    require(proj==frozen and len(kv(pending))==900 and len(kv(frozen))==873,"exact frozen projection")
def phase_fields(frozen,phase):
    pre="STAGE44_"+phase+"_"
    x={k:v for k,v in kv(frozen).items() if k.startswith(pre) and k not in ("STAGE44_NATIVE_ACCEPTANCE","STAGE44_SEAL_COMMIT_NATIVE_RECHECK")}
    require(len(x)==20,"Stage44 phase whitelist")
    return x
def predecessor(frozen):
    receipt={}
    for p in LOCK["prior"]:
        phase,run,sha,aid=p["phase"],p["run"],p["sha"],p["artifact"]
        check_run(api(f"actions/runs/{run}"),run,sha)
        x=api(f"actions/artifacts/{aid}")
        require(x["id"]==aid and x["digest"]=="sha256:"+p["digest"],"historical trusted manifest lock")
        f=download(x,run,sha)
        require(len(f)==1,"prior manifest member count")
        name=next(iter(f))
        require(name.endswith("trusted-evidence.txt"),"prior manifest name")
        m=kv(f[name])
        # The pinned preflight v1 manifest predates the later candidate schema.
        # Its exact bytes, original RESEARCH_PREFLIGHT tag and producer job
        # are locked independently, rather than inventing missing fields.
        tag = "RESEARCH_PREFLIGHT" if phase=="PREFLIGHT" else phase
        check_map(m,{"PROJECT_ID":"PC-BRANCH-POWERSHELL-TAGALOG","STAGE44_PHASE":tag,"STAGE44_BRANCH":LOCK["branch"],"STAGE44_HEAD_SHA":sha,"STAGE44_RUN_ID":run,"STAGE44_TRUSTED_EVIDENCE_VERSION":1})
        if phase=="PREFLIGHT":
            require(name=="stage44-trusted-evidence.txt" and "STAGE44_ADJUDICATOR_JOB_ID" not in m and "STAGE44_RUN_ATTEMPT" not in m,"exact historical preflight schema")
            adjudicator_id="143654287196"
        else:
            require(name=="stage44-candidate-trusted-evidence.txt" and m.get("STAGE44_RUN_ATTEMPT")=="1","candidate manifest schema")
            adjudicator_id=m["STAGE44_ADJUDICATOR_JOB_ID"]
        expected=phase_fields(frozen,phase)
        require({k:v for k,v in m.items() if k.startswith("STAGE44_"+phase+"_")}==expected,"trusted predecessor phase differs")
        # The historical adjudicator itself must be a successful job in that run.
        j=api(f"actions/runs/{run}/attempts/1/jobs?per_page=100")
        require(j["total_count"]==len(j["jobs"]),"prior jobs pagination")
        ids=[v for v in j["jobs"] if str(v["id"])==adjudicator_id]
        require(len(ids)==1 and ids[0]["status"]=="completed" and ids[0]["conclusion"]=="success" and ids[0]["run_id"]==run,"prior adjudicator job")
        if phase=="PREFLIGHT":
            require(ids[0]["name"]=="Stage44 trusted evidence adjudication (preflight)" and all(sum(s["name"]==n and s["conclusion"]=="success" for s in ids[0]["steps"])==1 for n in ("Independently acquire and bind Stage44 preflight evidence","Retain independently acquired Stage44 trusted evidence")),"historical preflight producer steps")
        receipt[phase]={"run":run,"sha":sha,"artifact":aid,"sha256":p["digest"],"adjudicator_job":adjudicator_id,"manifest_phase":tag,"fields":expected}
    require(sum(len(v["fields"]) for v in receipt.values())==60,"predecessor 60")
    return receipt
def verify_decisive(pending, a):
    f45=download(a[16088816946],RUN,SHA)
    f44=download(a[16087092582],RUN,SHA)
    fin=download(a[16084499126],RUN,SHA)
    member_set(f45,["stage45-pending-native-transcript.txt","stage45-pending-native-metadata.txt","DEVELOPMENT_STAGE.md"])
    member_set(f44,["stage44-sealed-regression-transcript.txt","stage44-sealed-regression-metadata.txt","DEVELOPMENT_STAGE.md"])
    require(f45["DEVELOPMENT_STAGE.md"]==f44["DEVELOPMENT_STAGE.md"]==pending,"evidence metadata byte lock")
    m=kv(f45["stage45-pending-native-metadata.txt"])
    check_map(m,{"PROJECT_ID":"PC-BRANCH-POWERSHELL-TAGALOG","STAGE45_PHASE":"PENDING_NATIVE_CANDIDATE","STAGE45_ACCEPTANCE":"NOT_CLAIMED","STAGE45_ACTIVATION":"PENDING_NATIVE","STAGE45_CHECKED_OUT_SHA":SHA,"STAGE45_CURRENT_CANONICAL_RUN_ID":RUN,"STAGE45_BASE_SEALED_SHA":BASE,"STAGE45_BASE_RECHECK_RUN":47411880079,"STAGE45_BASE_RECHECK_JOB":145326028916,"STAGE45_BASE_RECHECK_ARTIFACT":15884006241,"STAGE45_BASE_RECHECK_ARTIFACT_SHA256":"71ce1cddaeb7e54df8f69014ed6c6422d6d3ec0290caa7a4531dc47a1916985f","STAGE45_BASE_RECHECK_PRIOR_EVIDENCE_COUNT":60,"STAGE45_BASE_RECHECK_ASSERTIONS_PASSED":5027,"STAGE45_BASE_RECHECK_ASSERTIONS_FAILED":0,"STAGE45_STAGE44_RECHECK_DEPENDENCY":"SUCCESS","STAGE45_RUNTIME":"5.1.26100.33822","STAGE45_ASSERTIONS_PASSED":45187,"STAGE45_ASSERTIONS_FAILED":0,"STAGE45_ENDPOINTS":960,"STAGE45_RECTANGLES":480,"STAGE45_STRUCTURAL_GUARDS":67,"STAGE45_SOURCE_CONTEXTS":96,"STAGE45_ORACLE_CONTEXTS":96,"STAGE45_SHORT_RANK_CASES":3840,"STAGE45_WIDE_RANK_CASES":3840,"STAGE45_SHORT_REJECTING_CASES":472,"STAGE45_WIDE_REJECTING_CASES":472})
    markers=["STAGE45_RESULT=PASS_PENDING_NATIVE_CANDIDATE_NOT_ACCEPTED","STAGE45_LIFECYCLE_QA=PASS_2_POSITIVE_10_NEGATIVE","STAGE45_ANCESTOR_PROJECTION_QA=PASS_EXACT_SEALED_ROUTE_10_NEGATIVE","STAGE45_ANCESTOR_BRIDGE_QA=PASS_EXACT_ROUTE_10_NEGATIVE","STAGE45_ANCESTOR_BINDING_QA=PASS_2_POSITIVE_7_NEGATIVE","STAGE45_ASSERTIONS_PASSED=45187","STAGE45_ASSERTIONS_FAILED=0"]
    lines=once(f45["stage45-pending-native-transcript.txt"],markers)
    require(sum(l.startswith("PASS: ") for l in lines)==45187 and not any(l.startswith("FAIL: ") for l in lines),"Stage45 actual assertion count")
    for marker in markers[1:5]:
        k,v=marker.split("=",1); require(m.get(k)==v,"metadata QA marker "+k)
    m44=kv(f44["stage44-sealed-regression-metadata.txt"])
    check_map(m44,{"PROJECT_ID":"PC-BRANCH-POWERSHELL-TAGALOG","STAGE44_SEALED_REGRESSION_ROUTE":"SEAL_RECHECK_CANDIDATE","STAGE44_CHECKED_OUT_SHA":SHA,"STAGE44_RUN_ID":RUN,"STAGE44_RUN_ATTEMPT":1,"STAGE44_PRIOR_PHASE_COUNT":3,"STAGE44_PRIOR_EVIDENCE_COUNT":60,"STAGE44_SEALED_REGRESSION_ACCEPTANCE":"NOT_CLAIMED"})
    lines=once(f44["stage44-sealed-regression-transcript.txt"],["STAGE44_PRIOR_PHASE_PROFILE=STAGE44_SEALED_SHAPE_ONLY","STAGE44_PRIOR_PHASES=PREFLIGHT,NATIVE,SEAL","STAGE44_PRIOR_PHASE_COUNT=3","STAGE44_PRIOR_EVIDENCE_COUNT=60","STAGE44_CANDIDATE_NUMERICAL_RESULT=BOUNDED_ORACLE_PASS","STAGE44_CANDIDATE_ACCEPTANCE=NOT_CLAIMED","STAGE44_SEALED_REGRESSION_STATUS=PASS_NOT_ACCEPTED","STAGE44_ASSERTIONS_PASSED=5027","STAGE44_ASSERTIONS_FAILED=0"])
    require(sum(l.startswith("PASS: ") for l in lines)==5027 and not any(l.startswith("FAIL: ") for l in lines),"Stage44 assertion count")
    prefix="Stage23-Finalize-Idempotency-20261207-172541-048/"
    member_set(fin,[prefix+x for x in ["summary.txt","run1-stdout.txt","run2-stdout.txt","run1-stderr.txt","run2-stderr.txt","run1-stage-diff.txt","run2-stage-diff.txt"]])
    fm=kv(fin[prefix+"summary.txt"])
    check_map(fm,{"RESULT":"PASS","HEAD":SHA,"BRANCH":LOCK["branch"],"PS_VERSION":"5.1.26100.33822","SHA256_BEFORE":PENDING.upper()})
    for i in (1,2):
        check_map(fm,{f"RUN_{i}_EXIT_CODE":0,f"RUN_{i}_ALREADY_FINALIZED":"True",f"RUN_{i}_STDERR_LENGTH":0,f"RUN_{i}_SHA256_AFTER":PENDING.upper()})
        require(fin[prefix+f"run{i}-stderr.txt"]==b"","finalizer raw stderr")
    fields={}
    for name in ("ASSERTIONS_PASSED","ASSERTIONS_FAILED","ENDPOINTS","RECTANGLES","STRUCTURAL_GUARDS","SOURCE_CONTEXTS","ORACLE_CONTEXTS"): fields["STAGE45_NATIVE_"+name]=m["STAGE45_"+name]
    fields.update({"STAGE45_NATIVE_CANONICAL_JOBS":"22_TOTAL_19_SUCCESS_3_SKIPPED_0_FAILED","STAGE45_NATIVE_STAGE44_RECHECK":"PASS_NOT_ACCEPTED","STAGE45_NATIVE_FINALIZER_IDEMPOTENCY":"PASS","STAGE45_NATIVE_CANONICAL_VERIFY":"SUCCESS","STAGE45_NATIVE_CI_SHA":SHA,"STAGE45_NATIVE_DEDICATED_RUN":str(RUN),"STAGE45_NATIVE_DEDICATED_JOB":"146849830659","STAGE45_NATIVE_CANONICAL_RUN":str(RUN),"STAGE45_NATIVE_DEDICATED_ARTIFACT":str(a[16088816946]["id"]),"STAGE45_NATIVE_DEDICATED_ARTIFACT_SHA256":a[16088816946]["digest"][7:],"STAGE45_NATIVE_FINALIZER_ARTIFACT":str(a[16084499126]["id"]),"STAGE45_NATIVE_FINALIZER_SHA256":a[16084499126]["digest"][7:],"STAGE45_NATIVE_RUNTIME":m["STAGE45_RUNTIME"]})
    return fields
def propose(pending,fields):
    require(len(fields)==20,"native whitelist")
    changes=[("LAST_COMPLETED_STAGE=44","LAST_COMPLETED_STAGE=45"),("STAGE45_RUNTIME_VERIFICATION=PENDING_NATIVE","STAGE45_RUNTIME_VERIFICATION=EVIDENCE_ONLY_CONFIRMED"),("STAGE45_ACTIVATION=PENDING_NATIVE","STAGE45_ACTIVATION=EVIDENCE_ONLY_CONFIRMED"),("STAGE45_NATIVE_ACCEPTANCE=NOT_CLAIMED","STAGE45_NATIVE_ACCEPTANCE=IMPLEMENTING_SHA_ACCEPTED"),("STAGE45_SEAL_COMMIT_NATIVE_RECHECK=NOT_RUN","STAGE45_SEAL_COMMIT_NATIVE_RECHECK=PENDING_NEW_SHA")]
    b=pending
    for old,new in changes:
        old=(old+"\n").encode(); require(b.count(old)==1,"transition anchor"); b=b.replace(old,(new+"\n").encode(),1)
    b+=("\n"+"\n".join(k+"="+v for k,v in fields.items())+"\n").encode()
    require(h(b)==PROPOSED and len(kv(b))==920,"proposal exact digest/shape")
    return b
def classifier_qa(b):
    require(h(b)==PROPOSED,"positive profile")
    lines=b.decode().splitlines()
    def change(k,v): return ("\n".join(k+"="+v if l.startswith(k+"=") else l for l in lines)+"\n").encode()
    def drop(k): return ("\n".join(l for l in lines if not l.startswith(k+"="))+"\n").encode()
    bad=[change("LAST_COMPLETED_STAGE","44"),change("STAGE45_RUNTIME_VERIFICATION","PENDING_NATIVE"),change("STAGE45_ACTIVATION","PENDING_NATIVE"),change("STAGE45_NATIVE_ACCEPTANCE","NOT_CLAIMED"),change("STAGE45_SEAL_COMMIT_NATIVE_RECHECK","PASS"),change("STAGE44_NATIVE_ASSERTIONS_PASSED","5028"),drop("STAGE44_NATIVE_CI_SHA"),b+b"STAGE44_OTHER_PHASE=PASS\n",b+b"LAST_COMPLETED_STAGE=45\n",b+b"EXTRA=1\n",drop("STAGE45_NATIVE_CI_SHA"),change("STAGE45_NATIVE_DEDICATED_ARTIFACT","1"),change("STAGE45_NATIVE_CI_SHA","0"*40),change("STAGE45_NATIVE_DEDICATED_JOB","146847168671"),change("STAGE45_NATIVE_STAGE44_RECHECK","FAIL"),change("STAGE44_SEAL_ASSERTIONS_PASSED","5026"),change("STAGE45_NATIVE_CANONICAL_JOBS","22_TOTAL_18_SUCCESS_3_SKIPPED_1_FAILED"),change("STAGE45_READINESS_ASSERTIONS_PASSED","45186"),change("STAGE45_DISCOVERY","OTHER"),b+b"STAGE45_SEAL_CI_SHA="+b"1"*40+b"\n"]
    require(len(set(bad))==20 and all(h(x)!=PROPOSED for x in bad),"profile mutation rejection")
    return bad
def main():
    require(os.environ.get("GITHUB_REPOSITORY")==REPO and os.environ.get("GITHUB_REF")=="refs/heads/"+QA_BRANCH and os.environ.get("GITHUB_EVENT_NAME")=="push","QA runner scope")
    head=command(["git","rev-parse","HEAD"]).decode().strip()
    require(head==os.environ["GITHUB_SHA"] and head!=SHA,"adjudicator checkout")
    first="80cc1d132db6b73e16fd51bdd81e84be82879d7c"
    require(command(["git","rev-parse",first+"^"]).decode().strip()==SHA and command(["git","rev-parse","HEAD^"]).decode().strip()==first,"exact adjudicator lineage")
    require(command(["git","diff","--name-only",first,"HEAD"]).decode().splitlines()==["qa/stage45-adjudication/adjudicate.py"],"single repair path")
    pending,frozen=blob(SHA),blob(BASE)
    require((pathlib.Path("DEVELOPMENT_STAGE.md")).read_bytes()==pending,"pending worktree unchanged")
    projection(pending,frozen)
    check_run(api(f"actions/runs/{RUN}"),RUN,SHA)
    a=exact_inventory(api(f"actions/runs/{RUN}/attempts/1/jobs?per_page=100"),api(f"actions/runs/{RUN}/artifacts?per_page=100"))
    print("HISTORICAL_INVENTORY=22_JOBS_23_ARTIFACTS_PASS",flush=True)
    prior=predecessor(frozen)
    print("PREDECESSOR_TRUSTED_PHASES=3_60_FIELDS_PASS",flush=True)
    fields=verify_decisive(pending,a)
    b=propose(pending,fields)
    bad=classifier_qa(b)
    out=pathlib.Path("stage45-adjudication-evidence");out.mkdir(exist_ok=False)
    (out/"implementing-proposal.NOT_FOR_CHECKOUT.txt").write_bytes(b)
    q=out/"profile-negative";q.mkdir()
    for i,x in enumerate(bad,1): (q/f"{i:02}.txt").write_bytes(x)
    current=int(os.environ["GITHUB_RUN_ID"])
    attempt=int(os.environ["GITHUB_RUN_ATTEMPT"])
    live=api(f"actions/runs/{current}")
    require(live["head_sha"]==head and live["head_branch"]==QA_BRANCH and live["run_attempt"]==attempt==1 and live["status"]=="in_progress" and live["repository"]["id"]==live["head_repository"]["id"]==LOCK["repository_id"],"current adjudicator run")
    jobs=api(f"actions/runs/{current}/attempts/{attempt}/jobs?per_page=100")
    candidates=[j for j in jobs["jobs"] if j["name"]=="Stage45 trusted historical adjudication"]
    require(len(candidates)==1 and candidates[0]["status"]=="in_progress" and candidates[0]["run_id"]==current,"current adjudicator job")
    manifest={"schema":"STAGE45_TRUSTED_HISTORICAL_EVIDENCE_V1","status":"ADJUDICATION_CANDIDATE_REQUIRES_COMPLETED_CI_AND_PROFILE_QA","project":"PC-BRANCH-POWERSHELL-TAGALOG","repository":REPO,"adjudicator_run":current,"adjudicator_attempt":attempt,"adjudicator_job":candidates[0]["id"],"adjudicator_sha":head,"historical_run":RUN,"historical_sha":SHA,"historical_metadata_blob":hashlib.sha1(b"blob "+str(len(pending)).encode()+b"\0"+pending).hexdigest(),"pending_sha256":PENDING,"proposed_sha256":h(b),"predecessor":prior,"historical_artifacts":list(LOCK["artifacts"]),"native_fields":fields,"negative_candidates":len(bad),"metadata_applied":False,"seal_claimed":False}
    (out/"trusted-evidence-candidate.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    print("STAGE45_HISTORICAL_ADJUDICATION_CANDIDATE_PASS_NOT_APPLIED")
if __name__=="__main__": main()
