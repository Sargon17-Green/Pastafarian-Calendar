#!/usr/bin/env python3
"""Pagpapatunay ng nakapirming resibo ng Stage45; walang pagsulat ng metadata."""
import hashlib
import io
import json
import os
import pathlib
import subprocess
import zipfile

REPO = "Sargon17-Green/Pastafarian-Calendar"
RID = 1347352423
RUN = 47917957574
JOB = 146972920769
ART = 16103986673
SHA = "b9b9a456567100c141f13ede4ee8faf480979698"
BRANCH = "qa/powershell-tagalog-stage45-adjudication-20261207"
HIST = "7776d3f823c40190b89c71e7f619520df1790563"
BASE = "700d20392f97757c97dd7a92a3e343263bd12c4b"
ZIP_SHA = "75dbab2b0678c754f2247670568fcc5e3bf815302844075764d7605ee5f7245a"
PENDING = "a6303ab5cda58b573889d0a6edcf0e20605caa3df317fcfb54b24c7126b08c10"
PROPOSED = "5c5f1abbc1f435d6c9a9e5cbc0414fb98846e31d8e6642cc3e4cd01a66653025"
SEALED = "436a33e82c432bf23f983a11d08de995fa899012756379709c68d3b15fdf4e5b"
FROZEN = "0d2d139811849348943aa14019e5a80256dbd49a690c2ae6773b11e8457f8f05"

def require(ok, dahilan):
    if not ok:
        raise ValueError(dahilan)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def command(*args):
    p = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       timeout=90, check=False)
    require(p.returncode == 0, "Nabigo ang utos: " + args[0])
    return p.stdout

def api(path):
    return json.loads(command("gh", "api", "repos/" + REPO + "/" + path))

def unique(pairs):
    out = {}
    for k, v in pairs:
        require(k not in out, "Dobleng susi: " + k)
        out[k] = v
    return out

def kv(data):
    return unique(tuple(line.split("=", 1)) for line in data.decode("utf-8").splitlines() if line)

def validate_receipt(data, pending, frozen):
    require(len(data) == 214084 and digest(data) == ZIP_SHA, "Maling laki o SHA256 ng ZIP")
    require(digest(pending) == PENDING and digest(frozen) == FROZEN, "Maling nakaraang metadata")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        names = z.namelist()
        expected = {"trusted-evidence-candidate.json", "implementing-proposal.NOT_FOR_CHECKOUT.txt", "profile-qa.txt"}
        expected.update("profile-negative/%02d.txt" % i for i in range(1,21))
        require(len(names) == len(set(names)) == 23 and set(names) == expected, "Maling imbentaryo ng ZIP")
        require(sum(i.file_size for i in z.infolist()) <= 8*1024*1024, "Lampas sa hangganan ng ZIP")
        require(z.testzip() is None, "Maling CRC")
        manifest = json.loads(z.read("trusted-evidence-candidate.json"), object_pairs_hook=unique)
        proposed = z.read("implementing-proposal.NOT_FOR_CHECKOUT.txt")
        require(digest(proposed) == PROPOSED, "Maling panukala")
        negatives = [z.read("profile-negative/%02d.txt" % i) for i in range(1,21)]
        require(len(set(negatives)) == 20 and all(digest(b) != PROPOSED for b in negatives), "Maling mga negatibong kontrol")
        require(z.read("profile-qa.txt").decode("utf-8-sig").splitlines() == ["STAGE45_IMPLEMENTING_PROFILE_QA=PASS_1_POSITIVE_21_NEGATIVE"], "Maling katibayan ng profile")
    expected_manifest = {
        "schema":"STAGE45_TRUSTED_HISTORICAL_EVIDENCE_V1",
        "status":"ADJUDICATION_CANDIDATE_REQUIRES_COMPLETED_CI_AND_PROFILE_QA",
        "project":"PC-BRANCH-POWERSHELL-TAGALOG", "repository":REPO,
        "adjudicator_run":RUN, "adjudicator_attempt":1, "adjudicator_job":JOB,
        "adjudicator_sha":SHA, "historical_run":47878301365, "historical_sha":HIST,
        "historical_metadata_blob":"2e9e1037fbc7ccb34ef1ca0ea9406205760b42a5",
        "pending_sha256":PENDING, "proposed_sha256":PROPOSED,
        "negative_candidates":20, "metadata_applied":False, "seal_claimed":False,
    }
    require(all(type(manifest.get(k)) is type(v) and manifest[k] == v for k,v in expected_manifest.items()), "Maling pagkakakilanlan ng resibo")
    require(set(manifest) == set(expected_manifest) | {"predecessor","historical_artifacts","native_fields"}, "Maling susi ng resibo")
    old, new, base = kv(pending), kv(proposed), kv(frozen)
    require(len(old)==900 and len(new)==920 and len(base)==873, "Maling bilang ng susi")
    native = manifest["native_fields"]
    require(len(native)==20 and set(native)==set(new)-set(old) and all(new[k]==v and k.startswith("STAGE45_NATIVE_") for k,v in native.items()), "Hindi tugma ang dalawampung patlang")
    changes = {k for k in old if old[k]!=new.get(k)}
    require(changes=={"LAST_COMPLETED_STAGE","STAGE45_RUNTIME_VERIFICATION","STAGE45_ACTIVATION","STAGE45_NATIVE_ACCEPTANCE","STAGE45_SEAL_COMMIT_NATIVE_RECHECK"}, "Hindi pinahintulutang pagbabago")
    require(set(manifest["predecessor"])=={"PREFLIGHT","NATIVE","SEAL"}, "Maling mga yugto ng ninuno")
    for phase, receipt in manifest["predecessor"].items():
        prefix = "STAGE44_" + phase + "_"
        fields = {k:v for k,v in base.items() if k.startswith(prefix) and k not in ("STAGE44_NATIVE_ACCEPTANCE","STAGE44_SEAL_COMMIT_NATIVE_RECHECK")}
        require(len(fields)==20 and receipt["fields"]==fields and all(new[k]==v for k,v in fields.items()), "Maling ugnayan ng ninuno: "+phase)
    require(len(manifest["historical_artifacts"])==23, "Maling makasaysayang imbentaryo")
    return manifest

def main():
    require(os.environ.get("GITHUB_REPOSITORY")==REPO, "Maling repositoryo")
    head=command("git","rev-parse","HEAD").decode().strip()
    expected_head=os.environ.get("STAGE45_EXPECTED_HEAD") or os.environ.get("GITHUB_SHA")
    require(head==expected_head, "Maling checkout")
    require(command("git","status","--porcelain")==b"", "Maruming checkout")
    pending=command("git","show",HIST+":DEVELOPMENT_STAGE.md")
    frozen=command("git","show",BASE+":DEVELOPMENT_STAGE.md")
    live=pathlib.Path("DEVELOPMENT_STAGE.md").read_bytes()
    route=os.environ.get("STAGE45_EXECUTION_ROUTE")
    if route=="IMPLEMENTING_SEAL_CANDIDATE":
        require(digest(live)==PROPOSED, "Hindi tugma ang implementing metadata")
    elif route=="SEALED_RECHECK_CANDIDATE":
        require(digest(live)==SEALED, "Hindi tugma ang selyadong metadata")
    else:
        raise ValueError("Hindi kilalang ruta ng Stage45")
    run=api("actions/runs/"+str(RUN))
    require(run["id"]==RUN and run["run_attempt"]==1 and run["event"]=="push" and run["status"]=="completed" and run["conclusion"]=="success" and run["head_sha"]==SHA and run["head_branch"]==BRANCH and run["repository"]["id"]==run["head_repository"]["id"]==RID and run["path"]==".github/workflows/powershell-tagalog-stage45-trusted-adjudication.yml", "Maling nakaraang run")
    jobs=api("actions/runs/%d/attempts/1/jobs?per_page=100"%RUN)
    require(jobs["total_count"]==len(jobs["jobs"])==1, "Maling imbentaryo ng trabaho")
    j=jobs["jobs"][0]
    require(j["id"]==JOB and j["run_id"]==RUN and j["head_sha"]==SHA and j["status"]=="completed" and j["conclusion"]=="success" and j["name"]=="Stage45 trusted historical adjudication", "Maling trabaho")
    for name in ("Independent historical run and artifact adjudication","Exact implementing shape and twenty negative candidates","Retain independent adjudication candidate"):
        require(sum(s["name"]==name and s["status"]=="completed" and s["conclusion"]=="success" for s in j["steps"])==1, "Hindi matagumpay na hakbang: "+name)
    arts=api("actions/runs/%d/artifacts?per_page=100"%RUN)
    require(arts["total_count"]==len(arts["artifacts"])==1, "Maling imbentaryo ng artifact")
    a=arts["artifacts"][0]; binding=a["workflow_run"]
    require(a["id"]==ART and a["name"]=="stage45-trusted-historical-adjudication-candidate" and not a["expired"] and a["size_in_bytes"]==214084 and a["digest"]=="sha256:"+ZIP_SHA and binding["id"]==RUN and binding["head_sha"]==SHA and binding["head_branch"]==BRANCH and binding["repository_id"]==binding["head_repository_id"]==RID, "Maling pagkakaugnay ng artifact")
    data=command("gh","api","repos/"+REPO+"/actions/artifacts/"+str(ART)+"/zip")
    validate_receipt(data,pending,frozen)
    require(pathlib.Path("DEVELOPMENT_STAGE.md").read_bytes()==live and command("git","status","--porcelain")==b"", "Nabago ang checkout")
    print("STAGE45_TRUSTED_RECEIPT=PASS_23_CRC_60_BINDINGS_20_FIELDS")
    print("STAGE45_TRUSTED_RECEIPT_SHA256="+ZIP_SHA)
    print("STAGE45_TRUSTED_RECEIPT_CHECKOUT="+head)

if __name__=="__main__":
    main()
