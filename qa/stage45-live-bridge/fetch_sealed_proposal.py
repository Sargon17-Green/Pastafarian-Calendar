#!/usr/bin/env python3
"""Kunin ang eksaktong panukala; huwag baguhin ang worktree."""
import hashlib,io,json,os,pathlib,zipfile
from verify_receipt import api,command,require,REPO,RID,PROPOSED
RUN=48367749788
JOB=148531228513
ART=16316210489
SHA="3ba2c8ed00cf16db3d3bbf64ecba4890f8c77b72"
BRANCH="qa/powershell-tagalog-stage45-seal-proposal-20261209"
ZIP="65849f61966d432d88dd657d63b5749186163c1d11d3521f9d6e7b85231de05e"
SEALED="436a33e82c432bf23f983a11d08de995fa899012756379709c68d3b15fdf4e5b"
def h(b): return hashlib.sha256(b).hexdigest()
def main():
    r=api("actions/runs/"+str(RUN))
    require(r["id"]==RUN and r["head_sha"]==SHA and r["head_branch"]==BRANCH and r["run_attempt"]==1 and r["event"]=="push" and r["status"]=="completed" and r["conclusion"]=="success" and r["repository"]["id"]==r["head_repository"]["id"]==RID and r["path"]==".github/workflows/powershell-tagalog-stage45-seal-proposal.yml","Maling run ng panukala")
    jobs=api("actions/runs/%d/attempts/1/jobs?per_page=100"%RUN)
    require(jobs["total_count"]==len(jobs["jobs"])==1,"Maling imbentaryo ng trabaho")
    j=jobs["jobs"][0]
    require(j["id"]==JOB and j["head_sha"]==SHA and j["run_id"]==RUN and j["conclusion"]=="success" and j["status"]=="completed" and j["name"]=="proposal","Maling trabaho")
    a=api("actions/runs/%d/artifacts?per_page=100"%RUN)
    require(a["total_count"]==len(a["artifacts"])==1,"Maling imbentaryo ng artifact")
    x=a["artifacts"][0]; b=x["workflow_run"]
    require(x["id"]==ART and x["name"]=="stage45-sealed-proposal-not-applied" and x["size_in_bytes"]==11186 and x["digest"]=="sha256:"+ZIP and not x["expired"] and b["id"]==RUN and b["head_sha"]==SHA and b["head_branch"]==BRANCH and b["repository_id"]==b["head_repository_id"]==RID,"Maling artifact")
    data=command("gh","api","repos/"+REPO+"/actions/artifacts/"+str(ART)+"/zip")
    require(len(data)==11186 and h(data)==ZIP,"Maling digest ng ZIP")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        require(len(z.namelist())==2 and set(z.namelist())=={"manifest.json","sealed-proposal.NOT_FOR_CHECKOUT.txt"} and sum(i.file_size for i in z.infolist())<=65536 and z.testzip() is None,"Maling ZIP")
        p=z.read("sealed-proposal.NOT_FOR_CHECKOUT.txt");m=json.loads(z.read("manifest.json"))
    require(len(p)==40915 and h(p)==SEALED and m["old_sha256"]==PROPOSED and m["proposed_sha256"]==SEALED and m["old_keys"]==920 and m["new_keys"]==945 and m["changed_keys"]==1 and m["added_keys"]==25 and m["negative_controls"]==7 and m["metadata_applied"] is False and m["new_sha_recheck"] is False,"Maling panukala")
    require(h(pathlib.Path("DEVELOPMENT_STAGE.md").read_bytes())==PROPOSED,"Nabago ang buhay na metadata")
    pathlib.Path(os.environ["RUNNER_TEMP"],"stage45-sealed-proposal.txt").write_bytes(p)
    print("STAGE45_PROPOSAL_RECEIPT=PASS_2_CRC_EXACT_BYTES")
if __name__=="__main__": main()
