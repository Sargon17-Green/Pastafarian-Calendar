"""Stage29 ayrıca QA və dəqiq qəbul ağacının yoxlanması."""
import base64
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stage27_successor as p
import stage28_domain as d

BASE = "276a114e85caee8a16092642bd1da89acb629492"
BASE_TREE = "8eaec0d5f4eb27f41adfb23a9829306378f96238"
S28 = "d8d0d107e0dd50d565481049184358442407bbde"
S28_TREE = "e788d7781da28db1152d61083735a30f32a174a7"
QA = "5429479c782d0e3d7780a3028b1cebeadb262478"
QA_TREE = "4e6dc4aa622b9cd3082e8d5f56ce6e4b8208f1d0"
DOC = "538060a70b714db06cd23a07a49121877b003f19"
DOC_TREE = "fb887291af8a18c90b8b2c74d97a70aca8642b5c"
QA_BRANCH = "qa/rust-az-stage29-patch14-v2-20261212"
NAMES = ".github/workflows/canonical-names-lock.yml"
FLOW = ".github/workflows/rust-az-stage29-acceptance.yml"
CALL = ".github/workflows/rust-az-stage29-inherit.yml"
SCRIPT = "tools/stage29_acceptance.py"
CONTRACT = "audit/STAGE_29_PATCH14_ACCEPTANCE_CONTRACT_2026-12-13.md"
PLAN = "audit/STAGE_29_PATCH14_ACCEPTANCE_PLAN.json"
NEW = {FLOW, CALL, SCRIPT, CONTRACT}
QA_ADDED = {
    ".github/workflows/rust-az-stage29-patch14-qa.yml": "53feb70abb6ff0797962ad511bfc9e8cccc8bbae",
    "audit/STAGE_29_PATCH14_ISOLATED_DISPATCH_2026-12-12.md": "306b7a854b81ec438cd1207b02b563ce36408e94",
    "qa/stage29_patch14/Cargo.lock": "4fe433bc67bc5e0fe69ddebe38b1e43b3a6a7322",
    "qa/stage29_patch14/Cargo.toml": "ec64b64b0cf4e2cf8898d07fd23ddc99a6ea5949",
    "qa/stage29_patch14/src/lib.rs": "1f65466e0df47fa8e216a3967fe59f98bc0e4cf8",
    "qa/stage29_patch14/src/main.rs": "40fa8af0d9722dd8ff09033358499cf9b85117db",
    "qa/stage29_patch14/verify.py": "5b598e16f7948d3edfd5dfc42d4e4931c1137833",
}
QA_RESULT = "audit/STAGE_29_PATCH14_ISOLATED_RESULT_2026-12-12.md"
QA_RESULT_BLOB = "0a7469212ddd61dade72bc3213e457c7aae050f0"
S28_RUNS = {48989190889,48989190790,48989190685,48989190863,48989190797,
            48989190786,48989190776,48989190555,48989190774,48989190793,
            48989190802,48989190579,48989190690,48989190878,48989190748,
            48989190766,48989190624,48989190687,48989190580,48989190564,
            48989190610,48989190577,48989190842,48989190568}


def remote_tree(tree):
    r = p.api(f"git/trees/{tree}?recursive=1")
    p.need(not r["truncated"] and r["sha"] == tree, "uzaq ağac")
    return {x["path"]: f'{x["mode"]} {x["type"]} {x["sha"]}'
            for x in r["tree"] if x["type"] != "tree"}


def remote_commit(commit, tree, parent):
    r = p.api(f"git/commits/{commit}")
    p.need(r["sha"] == commit and r["tree"]["sha"] == tree and
           [x["sha"] for x in r["parents"]] == [parent], "uzaq commit")


def blob(sha):
    r = p.api(f"git/blobs/{sha}")
    data = base64.b64decode(r["content"])
    p.need(r["sha"] == sha and r["encoding"] == "base64" and
           p.entry(data) == "100644 blob " + sha, "blob SHA")
    return data


def run_job(run, head, branch, job):
    r = p.api(f"actions/runs/{run}")
    p.need((r["head_sha"],r["head_branch"],r["run_attempt"],r["status"],r["conclusion"]) ==
           (head,branch,1,"completed","success"), "icra")
    jobs = p.api(f"actions/runs/{run}/attempts/1/jobs")["jobs"]
    p.need(len(jobs) == 1 and jobs[0]["id"] == job and
           jobs[0]["conclusion"] == "success", "iş")


def get_zip(run, artifact, size, digest, name):
    arts = p.api(f"actions/runs/{run}/artifacts")["artifacts"]
    p.need(len(arts) == 1, "artefakt sayı")
    a = arts[0]
    p.need((a["id"],a["name"],a["size_in_bytes"],a["digest"],a["expired"]) ==
           (artifact,name,size,"sha256:"+digest,False), "artefakt metadata")
    raw = p.api(f"actions/artifacts/{artifact}/zip", True)
    p.need(len(raw) == size and p.sha(raw) == digest, "ZIP SHA256")
    return p.archive(raw)


def evidence():
    p.need(p.rev(BASE+"^{tree}") == BASE_TREE and p.rev(S28+"^{tree}") == S28_TREE, "baza ağacı")
    p.git("merge-base","--is-ancestor",S28,BASE)
    accepted = p.git("show",BASE+":audit/STAGE_28_DISCOVERY14_ACCEPTANCE_2026-12-12.md")
    p.need(b"STAGE28_CLOSURE=ACCEPTED" in accepted and
           b"STAGE28_TOTAL_RUNS_AT_ACCEPTED_HEAD=24/24" in accepted, "Stage28 qəbul qeydi")
    runs = p.api(f"actions/runs?head_sha={S28}&event=push&per_page=100")["workflow_runs"]
    p.need(len(runs) == 24 and {r["id"] for r in runs} == S28_RUNS, "24 sələf icrası")
    p.need(all((r["head_sha"],r["head_branch"],r["run_attempt"],r["status"],r["conclusion"]) ==
               (S28,p.BRANCH,1,"completed","success") for r in runs), "sələf nəticələri")
    run_job(48989190568,S28,p.BRANCH,150679549846)
    run_job(48989190889,S28,p.BRANCH,150679550906)
    historical = get_zip(48989190568,16622668375,1584,
                         "d91ef923c1acd0f55aac4665f4ddc4a7d13f29ab9b2464d04cd686903d88f25d",
                         "rust-az-stage28-domain")
    report = json.loads(historical["report.json"])
    p.need(report["head"] == S28 and report["target"] == S28_TREE and
           len(report["negative"]) == 48, "Stage28 qəbul ağacı")
    run_job(48989079517,"c0f4951e5c60318f523728e800282c0c3ade057f",p.BRANCH,150679193105)
    old = get_zip(48989079517,16623390107,6355,
                  "728d540f9d9381ce5f524470f0f4e621603522152cd3cce38c90819cc1f5e3a2",
                  "rust-az-stage28-domain")
    p.need(old["result.txt"] == d.check_native(old), "Stage28 RED101")
    remote_commit(QA,QA_TREE,BASE)
    remote_commit(DOC,DOC_TREE,QA)
    expected = {**p.tree(BASE), **{k:"100644 blob "+v for k,v in QA_ADDED.items()}}
    p.exact(QA,QA,expected,remote_tree(QA_TREE))
    p.exact(DOC,DOC,{**expected,QA_RESULT:"100644 blob "+QA_RESULT_BLOB},remote_tree(DOC_TREE))
    result = blob(QA_RESULT_BLOB)
    p.need(b"STAGE29_CLOSURE=NOT_ACCEPTED" in result and b"7988/7988" in result,"QA audit")
    run_job(48996239051,QA,QA_BRANCH,150702004316)
    run_job(48996239076,QA,QA_BRANCH,150702004190)
    files = get_zip(48996239051,16626285439,405189,
                    "a0bae539f333436d6f9979567c44b08c3f695545bddc02701cbc1578b9f33532",
                    "rust-az-stage29-patch14-qa")
    p.need(len(files) == 12 and files["identity.txt"].decode().splitlines() ==
           [p.PROJECT,QA,BASE,"48996239051","1"],"QA identifikatoru")
    p.need(files["Cargo.lock"] == blob(QA_ADDED["qa/stage29_patch14/Cargo.lock"]),"Cargo kilidi")
    p.need(files["toolchain.txt"].startswith(b"rustc 1.100.1 ") and
           b"cargo 1.100.1 " in files["toolchain.txt"],"Rust alətləri")
    p.need(not files["format.txt"] and not files["stderr.txt"] and
           b"3 passed; 0 failed" in files["test.txt"],"Native sübutu")
    p.need(b"Exit status: 0" in files["time.txt"],"Native çıxışı")
    p.need(files["status.txt"].splitlines() == [
        b"PATCH14_QA_CANDIDATE=PASS",b"STAGE29_CLOSURE=NOT_ACCEPTED",
        b"PRODUCTION_ENTRYPOINT=UNCHANGED"],"QA statusu")
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path/"verify.py").write_bytes(blob(QA_ADDED["qa/stage29_patch14/verify.py"]))
        (path/"rows.tsv").write_bytes(files["rows.tsv"])
        replay = subprocess.check_output([sys.executable,"-IB",str(path/"verify.py"),
                                          str(path/"rows.tsv")],timeout=60)
    p.need(replay == files["oracle.txt"] and
           b"ROWS=7988 SMALL=7836 DOMAIN=48 LARGE=104 REJECTED_SMALL=1404 MAX_DIGITS=253" in replay and
           b"'SHORT': 422, 'LITERAL': 7548, 'JUMP': 18" in replay,"xam nəticələr")
    return dict(stage28_runs=24,stage28_negative=48,strict_red=101,qa_rows=7988,
                qa_native_run=48996239051,qa_names_run=48996239076,qa_artifact=16626285439,
                qa_sha=QA,qa_doc=DOC,qa_crc=13,qa_manifest=12,
                production_changed=False,native_rerun=False)


def make_plan(candidate,snapshot):
    changes = {}
    historical = ("    if: github.event_name != 'push' || github.event.before != "
                  "'87eb97157f157a447a55d94426d520bea68b8b2f' && github.event.before != "
                  "'c0f4951e5c60318f523728e800282c0c3ade057f'")
    for n,path in {**p.workflow_paths(snapshot),28:d.FLOW}.items():
        text = p.git("show",BASE+":"+path).decode()
        job = (f"  varis29:\n    if: github.event_name == 'push' && github.event.before == '{candidate}'\n"
               f"    uses: ./{CALL}\n    with:\n      stage: '{n:02d}'\n")
        if n == 28:
            point = "jobs:\n  domain:\n"
            p.need(text.count(point) == 1,path)
            text = text.replace(point,"jobs:\n"+job+"  domain:\n"+
                                f"    if: github.event.before != '{candidate}'\n")
        else:
            p.need(text.count("  varis28:\n") == text.count(historical) == 1,path)
            text = text.replace("  varis28:\n",job+"  varis28:\n")
            text = text.replace(historical,historical+f" && github.event.before != '{candidate}'")
        changes[path] = text.encode()
    meta = p.git("show",BASE+":"+p.META).decode()
    for old,new in [
        ("CURRENT_STAGE=28","CURRENT_STAGE=29"),
        ("CURRENT_KIND=DISCOVERY14","CURRENT_KIND=PATCH14"),
        ("CURRENT_PATCH=PATCH13","CURRENT_PATCH=PATCH14"),
        ("LAST_COMPLETED_STAGE=28","LAST_COMPLETED_STAGE=29"),
        ("DISCOVERY14_STAGE28_ACCEPTED_READY_STAGE29","PATCH14_STAGE29_ACCEPTED_READY_STAGE30"),
    ]:
        p.need(meta.count(old) == 1,old)
        meta = meta.replace(old,new)
    p.need("PATCH14_IMPLEMENTED=NO" in meta and "STAGE28_CLOSURE=ACCEPTED" in meta,p.META)
    changes[p.META] = (meta.split("# SUCCESSOR_GATE_VALIDATOR_REVISION=")[0]+
        f"STAGE29_PATCH14_SCOPE=ISOLATED_QA_ONLY\nSTAGE29_NATIVE_HEAD={QA}\n"
        f"STAGE29_QA_EVIDENCE_HEAD={DOC}\nSTAGE29_CLOSURE=ACCEPTED\n"
        "STAGE29_PRODUCTION_PATCH14_IMPLEMENTED=NO\n"
        "# SUCCESSOR_GATE_VALIDATOR_REVISION=15 (Stage29 ayrıca QA)\n").encode()
    changes[PLAN] = p.encode(dict(project=p.PROJECT,base=BASE,candidate=candidate,qa=QA,
                                  qa_doc=DOC,sha256={k:p.sha(v) for k,v in changes.items()}))
    return changes


def negative(candidate,expected,changes):
    variants = [("SHA","0"*40,expected),
                ("əlavə",candidate,{**expected,"x":p.entry(b"x")}),
                ("silinmə",candidate,{k:v for k,v in expected.items() if k != FLOW}),
                ("rejim",candidate,{**expected,p.META:expected[p.META].replace("100644","100755")})]
    for key in ("CURRENT_STAGE=29","LAST_COMPLETED_STAGE=29","STAGE29_CLOSURE=ACCEPTED",
                "PATCH14_IMPLEMENTED=NO","STAGE29_PRODUCTION_PATCH14_IMPLEMENTED=NO",
                "WIDE_SELECTION_MODIFIED=NO","PRODUCTION_ENTRYPOINT=UNCHANGED"):
        data = changes[p.META]
        p.need(key.encode() in data,key)
        variants.append((key,candidate,{**expected,p.META:p.entry(data.replace(key.encode(),b"x"))}))
    for path in sorted(set(changes)|NEW|d.NEW|{d.PLAN,p.PLAN,"src/lib.rs",
                       "tests/support/normative_oracle.rs","CANONICAL_NAMES_LOCK.sha256",
                       "qa/stage26_biased_modulo/src/lib.rs","qa/stage27_canonical_ring/src/lib.rs"}):
        p.need(path in expected,path)
        variants.append((path,candidate,{**expected,path:p.entry(b"x")}))
    for name,before,snapshot in variants:
        try:
            p.exact(candidate,before,expected,snapshot)
        except ValueError:
            continue
        raise ValueError("mənfi nəzarət: "+name)
    return [name for name,_,_ in variants]


def candidate_proof(candidate,target,plan):
    runs = p.api(f"actions/runs?head_sha={candidate}&event=push&per_page=100")["workflow_runs"]
    found = {}
    for path in (FLOW,NAMES):
        ids = [r["id"] for r in runs if r["path"] == path and r["head_sha"] == candidate]
        p.need(len(ids) == 1,path)
        found[path] = dict(run=ids[0],job=p.run_info(ids[0],candidate))
    run = found[FLOW]["run"]
    arts = p.api(f"actions/runs/{run}/artifacts")["artifacts"]
    p.need(len(arts) == 1 and arts[0]["name"] == "rust-az-stage29-qebul","namizəd ZIP")
    a = arts[0]
    raw = p.api(f"actions/artifacts/{a['id']}/zip",True)
    p.need(len(raw) == a["size_in_bytes"] and a["digest"] == "sha256:"+p.sha(raw),"namizəd SHA")
    files = p.archive(raw)
    report = json.loads(files["report.json"])
    p.need(report["head"] == candidate and report["target"] == target and
           report["candidate_only"] is True and report["evidence"]["qa_rows"] == 7988 and
           report["evidence"]["stage28_runs"] == 24 and files["plan.json"] == plan,"namizəd sübutu")
    found[FLOW].update(artifact=a["id"],sha256=p.sha(raw),size=len(raw))
    return found


def main(mode,stage=None):
    head,before = p.rev("HEAD"),os.environ["BEFORE"]
    p.need(os.environ["GITHUB_SHA"] == head and os.environ["GITHUB_REF_NAME"] == p.BRANCH and
           os.environ["GITHUB_REPOSITORY"] == p.REPO and os.environ["GITHUB_RUN_ATTEMPT"] == "1","HEAD")
    p.need(p.git("show","-s","--format=%P",head).decode().strip() == before,"valideyn")
    first = before == BASE
    candidate = head if first else before
    p.need(p.rev(candidate+"^") == BASE and p.rev(BASE+"^{tree}") == BASE_TREE,"baza")
    snap,original = p.tree(candidate),p.tree(BASE)
    p.need(set(snap)-set(original) == NEW and all(snap.get(k) == v for k,v in original.items()) and
           all(snap[k].startswith("100644 blob ") for k in NEW),"namizəd ağacı")
    changes = make_plan(candidate,snap)
    target = p.simulate(candidate,changes) if first else p.rev("HEAD^{tree}")
    expected = {**snap,**{k:p.entry(v) for k,v in changes.items()}}
    p.exact(candidate,head if first else before,expected,p.tree(target))
    controls = negative(candidate,expected,changes)
    if mode == "apply":
        p.need(first and not p.git("status","--porcelain") and
               Path(stage).read_bytes() == changes[PLAN],"plan")
        for name,data in changes.items():
            Path(name).write_bytes(data)
        return
    p.E.mkdir(exist_ok=True)
    result = dict(project=p.PROJECT,head=head,before=before,candidate=candidate,target=target,
                  tree=p.rev("HEAD^{tree}"),run=os.environ["GITHUB_RUN_ID"],attempt=1,
                  stage=stage,mode=mode,candidate_only=first,negative=controls,
                  plan=p.sha(changes[PLAN]),production_changed=False,native_rerun=False)
    if mode == "inherit":
        p.need(not first and stage in {f"{n:02d}" for n in (*p.workflow_paths(snap),28)},"sələf")
    else:
        p.need(mode == "proof","rejim")
        if first:
            result["evidence"] = evidence()
            (p.E/"plan.json").write_bytes(changes[PLAN])
        else:
            result["verified"] = candidate_proof(candidate,target,changes[PLAN])
    (p.E/"report.json").write_bytes(p.encode(result))
    print(f"STAGE29_TREE_GATE=PASS HEAD={head} STAGE={stage} NEGATIVE={len(controls)} CANDIDATE_ONLY={first}")


if __name__ == "__main__":
    main(*sys.argv[1:])
