#!/usr/bin/env python3
"""Eksaktong panukalang selyo, hindi awtorisasyon sa buhay na metadata."""
import io
import json
import pathlib
import zipfile
from verify_receipt import api, command, digest, require, kv, REPO, RID, PROPOSED

RUN=48358120491
SHA="d26d77504a5e86ed1ad3487db9b78d53bd113eca"
BRANCH="PowerShell+Tagalog"
JOB=148510834316
ARTS={
  16313508065: ("powershell-tagalog-stage45-discovery30-implementing-seal",168917,"6057c06be510712863605bfb3df7767394217398cf5916161d097f2f313e405a"),
  16314920112: ("powershell-tagalog-stage44-sealed-regression",24884,"0d059c48569c625d79994b1b8ff15b410ec69f7a50f7833f3c8da4e6d85691ad"),
  16311534656: ("powershell-tagalog-stage43-lifecycle-regression",18472,"2bd0038277b78619934d054fd506207c2a7c2f86722707b9b02d1ac193076f6d"),
  16311382224: ("native-powershell-tagalog-stage23-finalizer-idempotency",9955,"8d9ac2a33124da68d4091d1a5d5abb16960353af15c978c351259e06f9a3b8f6"),
}
RECEIPT="75dbab2b0678c754f2247670568fcc5e3bf815302844075764d7605ee5f7245a"

def fields(actual, expected):
    for k,v in expected.items():
        require(actual.get(k)==str(v),"Hindi tugma: "+k)

def markers(data, expected):
    lines=data.decode("utf-8-sig").splitlines()
    for k,v in expected.items():
        require(lines.count(k+"="+str(v))==1,"Maling palatandaan: "+k)

def archive(aid, records):
    name,size,sha=ARTS[aid]
    a=records[aid]; b=a["workflow_run"]
    require(a["name"]==name and a["size_in_bytes"]==size and a["digest"]=="sha256:"+sha and not a["expired"],"Maling artifact")
    require(b["id"]==RUN and b["head_sha"]==SHA and b["head_branch"]==BRANCH and b["repository_id"]==b["head_repository_id"]==RID,"Maling ugnayan")
    data=command("gh","api","repos/"+REPO+"/actions/artifacts/"+str(aid)+"/zip")
    require(len(data)==size and digest(data)==sha,"Maling laki o digest")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        names=z.namelist()
        require(len(names)==len(set(names)) and sum(i.file_size for i in z.infolist())<=32*1024*1024 and z.testzip() is None,"Maling ZIP")
        return {n:z.read(n) for n in names}

def triple(z,p,live):
    require(set(z)=={"DEVELOPMENT_STAGE.md",p+"-metadata.txt",p+"-transcript.txt"} and z["DEVELOPMENT_STAGE.md"]==live,"Maling imbentaryo o metadata")
    return kv(z[p+"-metadata.txt"]),z[p+"-transcript.txt"]

def main():
    live=pathlib.Path("DEVELOPMENT_STAGE.md").read_bytes()
    require(digest(live)==PROPOSED and live==command("git","show",SHA+":DEVELOPMENT_STAGE.md") and command("git","status","--porcelain")==b"","Maling checkout")
    r=api("actions/runs/"+str(RUN))
    require(r["id"]==RUN and r["run_attempt"]==1 and r["event"]=="push" and r["status"]=="completed" and r["conclusion"]=="success" and r["head_sha"]==SHA and r["head_branch"]==BRANCH and r["repository"]["id"]==r["head_repository"]["id"]==RID and r["path"]==".github/workflows/canonical-names-lock.yml","Maling run")
    j=api("actions/runs/%d/attempts/1/jobs?per_page=100"%RUN)
    jobs={x["id"]:x for x in j["jobs"]}
    require(j["total_count"]==len(j["jobs"])==len(jobs)==22 and all(x["head_sha"]==SHA and x["run_id"]==RUN and x["status"]=="completed" for x in jobs.values()),"Maling imbentaryo ng trabaho")
    require(sum(x["conclusion"]=="success" for x in jobs.values())==19 and sum(x["conclusion"]=="skipped" for x in jobs.values())==3,"Maling resulta")
    for i,n in [(JOB,"Stage45 kandidato sa pagtatatak"),(148507996235,"Stage44 candidate workflow call / Stage44 sealed regression"),(148496876526,"Stage43 preflight: independent oracle at neighboring year gates"),(148496876383,"Native Windows PowerShell 5.1 Stage29+Stage30 and regressions"),(148496876650,"verify")]:
        require(jobs[i]["name"]==n and jobs[i]["conclusion"]=="success","Maling kinakailangang trabaho")
    for i,n in [(JOB,"Require exact Stage45 readiness evidence"),(JOB,"Itago ang hiwalay na katibayan ng kandidatong pagtatatak"),(148496876383,"Verify sealed Stage 23 finalizer idempotency twice")]:
        require(sum(s["name"]==n and s["conclusion"]=="success" for s in jobs[i]["steps"])==1,"Maling hakbang")
    a=api("actions/runs/%d/artifacts?per_page=100"%RUN)
    records={x["id"]:x for x in a["artifacts"]}
    require(a["total_count"]==len(records)==len(a["artifacts"])==23,"Maling imbentaryo ng artifact")
    z45,z44,z43,zf=[archive(i,records) for i in ARTS]
    m45,t45=triple(z45,"stage45-implementing-seal",live)
    m44,t44=triple(z44,"stage44-sealed-regression",live)
    m43,t43=triple(z43,"stage43-lifecycle",live)
    counts={"STAGE45_"+k:v for k,v in {"ASSERTIONS_PASSED":45187,"ASSERTIONS_FAILED":0,"SOURCE_CONTEXTS":96,"ORACLE_CONTEXTS":96,"ENDPOINTS":960,"RECTANGLES":480,"STRUCTURAL_GUARDS":67,"SHORT_RANK_CASES":3840,"WIDE_RANK_CASES":3840,"SHORT_REJECTING_CASES":472,"WIDE_REJECTING_CASES":472}.items()}
    receipt={"STAGE45_TRUSTED_RECEIPT":"PASS_23_CRC_60_BINDINGS_20_FIELDS","STAGE45_TRUSTED_RECEIPT_SHA256":RECEIPT,"STAGE45_TRUSTED_RECEIPT_CHECKOUT":SHA}
    qa={"STAGE45_LIFECYCLE_QA":"PASS_2_POSITIVE_10_NEGATIVE","STAGE45_ANCESTOR_PROJECTION_QA":"PASS_EXACT_SEALED_ROUTE_10_NEGATIVE","STAGE45_ANCESTOR_BRIDGE_QA":"PASS_EXACT_ROUTE_10_NEGATIVE","STAGE45_ANCESTOR_BINDING_QA":"PASS_2_POSITIVE_7_NEGATIVE"}
    fields(m45,dict(counts,**receipt,**qa,STAGE45_PHASE="IMPLEMENTING_SEAL_CANDIDATE",STAGE45_CHECKED_OUT_SHA=SHA,STAGE45_CURRENT_CANONICAL_RUN_ID=RUN,STAGE45_RUNTIME="5.1.26100.33822",STAGE45_ACTIVATION="EVIDENCE_ONLY_CONFIRMED",STAGE45_ACCEPTANCE="IMPLEMENTING_SHA_ACCEPTED",STAGE45_STAGE44_RECHECK_DEPENDENCY="SUCCESS",STAGE45_BASE_RECHECK_PRIOR_EVIDENCE_COUNT=60,STAGE45_BASE_RECHECK_ASSERTIONS_PASSED=5027,STAGE45_BASE_RECHECK_ASSERTIONS_FAILED=0))
    markers(t45,dict(counts,**receipt,**qa,STAGE45_RESULT="PASS_IMPLEMENTING_SEAL_CANDIDATE_NOT_FINALIZED"))
    fields(m44,{"STAGE44_CHECKED_OUT_SHA":SHA,"STAGE44_RUN_ID":RUN,"STAGE44_RUN_ATTEMPT":1,"STAGE44_PRIOR_PHASE_COUNT":3,"STAGE44_PRIOR_EVIDENCE_COUNT":60,"STAGE44_SEALED_REGRESSION_ACCEPTANCE":"NOT_CLAIMED","STAGE44_METADATA_BLOB":"efe63ba9426d5ae3101cd3153797d88efbe32adc"})
    markers(t44,{"STAGE44_ASSERTIONS_PASSED":5027,"STAGE44_ASSERTIONS_FAILED":0,"STAGE44_PRIOR_EVIDENCE_COUNT":60,"STAGE44_SEALED_REGRESSION_STATUS":"PASS_NOT_ACCEPTED"})
    fields(m43,{"STAGE43_CHECKED_OUT_SHA":SHA,"STAGE43_PLANNED_ASSERTIONS":2215,"STAGE43_SEALED_STATE_REGRESSION":"PASS"})
    markers(t43,{"STAGE43_ASSERTIONS_PASSED":2215,"STAGE43_ASSERTIONS_FAILED":0})
    require(len(zf)==7,"Maling imbentaryo ng finalizer")
    summaries=[v for k,v in zf.items() if k.endswith("/summary.txt")]
    require(len(summaries)==1,"Maling buod")
    fields(kv(summaries[0]),{"HEAD":SHA,"BRANCH":BRANCH,"PS_VERSION":"5.1.26100.33822","RESULT":"PASS","SHA256_BEFORE":PROPOSED.upper(),"RUN_1_SHA256_AFTER":PROPOSED.upper(),"RUN_2_SHA256_AFTER":PROPOSED.upper(),"RUN_1_EXIT_CODE":0,"RUN_2_EXIT_CODE":0,"RUN_1_ALREADY_FINALIZED":"True","RUN_2_ALREADY_FINALIZED":"True","RUN_1_STDERR_LENGTH":0,"RUN_2_STDERR_LENGTH":0})
    for n,b in zf.items():
        if n.endswith(("-stage-diff.txt","-stderr.txt")):
            require(not b.decode("utf-8-sig").strip(),"May pagbabago o error ang finalizer")
    old=kv(live)
    anchor=b"STAGE45_SEAL_COMMIT_NATIVE_RECHECK=PENDING_NEW_SHA\n"
    require(len(old)==920 and live.count(anchor)==1 and live.endswith(b"\n"),"Maling batayang estado")
    # Ang PASS ay sa naunang kandidato lamang; kailangan pa ang hiwalay na bagong-SHA recheck.
    additions={"STAGE45_SEAL_"+k:str(v) for k,v in {
        "ASSERTIONS_PASSED":45187,"ASSERTIONS_FAILED":0,"ENDPOINTS":960,"RECTANGLES":480,"STRUCTURAL_GUARDS":67,"SOURCE_CONTEXTS":96,"ORACLE_CONTEXTS":96,
        "CANONICAL_JOBS":"22_TOTAL_19_SUCCESS_3_SKIPPED_0_FAILED","STAGE43_ASSERTIONS":2215,"STAGE44_RECHECK":"PASS_NOT_ACCEPTED","FINALIZER_IDEMPOTENCY":"PASS","CANONICAL_VERIFY":"SUCCESS",
        "CI_SHA":SHA,"DEDICATED_RUN":RUN,"DEDICATED_JOB":JOB,"CANONICAL_RUN":RUN,"DEDICATED_ARTIFACT":16313508065,"DEDICATED_ARTIFACT_SHA256":ARTS[16313508065][2],
        "FINALIZER_ARTIFACT":16311382224,"FINALIZER_SHA256":ARTS[16311382224][2],"RUNTIME":"5.1.26100.33822","STAGE44_JOB":148507996235,"STAGE44_ARTIFACT":16314920112,"STAGE44_ARTIFACT_SHA256":ARTS[16314920112][2],"TRUSTED_RECEIPT_SHA256":RECEIPT}.items()}
    require(len(additions)==25 and not set(additions)&set(old),"Maling bagong patlang")
    proposed=live.replace(anchor,b"STAGE45_SEAL_COMMIT_NATIVE_RECHECK=PASS\n")+b"\n"+("".join(k+"="+v+"\n" for k,v in additions.items())).encode()
    new=kv(proposed)
    require(len(new)==945 and set(new)-set(old)==set(additions) and {k for k in old if new.get(k)!=old[k]}=={"STAGE45_SEAL_COMMIT_NATIVE_RECHECK"},"Maling transisyon")
    negatives=[live,proposed+b"UNAUTHORIZED=YES\n",proposed+b"CURRENT_STAGE=45\n",proposed.replace(b"CURRENT_STAGE=45\n",b"CURRENT_STAGE=46\n"),proposed.replace(b"STAGE45_SEAL_ASSERTIONS_FAILED=0\n",b"STAGE45_SEAL_ASSERTIONS_FAILED=1\n"),proposed.replace(b"STAGE45_SEAL_DEDICATED_ARTIFACT=16313508065\n",b"STAGE45_SEAL_DEDICATED_ARTIFACT=16313508066\n"),proposed.replace(b"STAGE45_SEAL_COMMIT_NATIVE_RECHECK=PASS\n",anchor)]
    require(len(set(negatives))==7 and all(digest(x)!=digest(proposed) for x in negatives),"Maling negatibong kontrol")
    require(pathlib.Path("DEVELOPMENT_STAGE.md").read_bytes()==live and command("git","status","--porcelain")==b"","Nabago ang checkout")
    out=pathlib.Path("stage45-seal-proposal");out.mkdir(exist_ok=False)
    (out/"sealed-proposal.NOT_FOR_CHECKOUT.txt").write_bytes(proposed)
    (out/"manifest.json").write_text(json.dumps({"status":"PROPOSAL_ONLY_NEW_SHA_RECHECK_NOT_RUN","run":RUN,"sha":SHA,"job":JOB,"artifacts":ARTS,"old_sha256":PROPOSED,"proposed_sha256":digest(proposed),"old_keys":920,"new_keys":945,"changed_keys":1,"added_keys":25,"negative_controls":7,"metadata_applied":False,"new_sha_recheck":False},indent=2)+"\n",encoding="utf-8")
    print("STAGE45_SEAL_PROPOSAL_SHA256="+digest(proposed))
    print("STAGE45_SEAL_PROPOSAL=PASS_16_CRC_25_FIELDS_7_NEGATIVE_NOT_APPLIED")

if __name__=="__main__":
    main()
