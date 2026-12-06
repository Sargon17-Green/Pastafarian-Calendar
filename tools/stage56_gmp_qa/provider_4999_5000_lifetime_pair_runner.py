#!/usr/bin/env python3
"""Run the existing source-bound buildVerified harness in a disposable worktree.
QA only. Pair baseline/GMP on the same runner; timeout is not a speedup.
"""
import argparse, hashlib, json, os, subprocess, sys, zipfile
from pathlib import Path
PROD="fcaf1674d2c4125b6794fd37312f68d11aa2a8dd"
CANON="cc2cf0b422757a5e7c33218ce30cffa8f99c6786"
EXT="27f6de6de2ff525e32d5d5f7bc55ce41ebeae9d488212f5c07a6a74ee800b500"
B="src/BigInt.php"
M="src/Patches/MonthWeavingInterleaving56.php"
M_PIN="05a348188f1752c8f10699ea7b76ecd24ad44238"
LIFETIME_PAIRS=[["        $this->rebuildSuffix($lastSeen, $q);","        // QA memory prototype: stale local row aliases must not outlive eviction.\n        unset($cached, $checkpoint);\n        $this->rebuildSuffix($lastSeen, $q);"],["        // A covering checkpoint is the exact same DP row, possibly with extra","        // QA memory prototype: obsolete checkpoints cannot cover a forward suffix.\n        // On a later backward request, absent rows are recomputed by the original recurrence.\n        foreach (array_keys($this->suffixCheckpoints) as $oldIndex) {\n            if ($oldIndex < $start) unset($this->suffixCheckpoints[$oldIndex]);\n        }\n        // A covering checkpoint is the exact same DP row, possibly with extra"],["        // At most five absolute checkpoints (8,16,24,32,40); reserve","        // Release the search alias; $following owns the selected row, if any.\n        unset($checkpoint);\n        // At most five absolute checkpoints (8,16,24,32,40); reserve"]]
def lifetime_patch(raw):
    need(blob(raw)==M_PIN,"LIFETIME_SOURCE_PIN")
    patched=raw
    for old,new in LIFETIME_PAIRS:
        patched=replace(patched,old.encode(),new.encode())
    restored=patched
    for old,new in reversed(LIFETIME_PAIRS):
        restored=replace(restored,new.encode(),old.encode())
    need(restored==raw,"LIFETIME_REVERSE_DIFF")
    return patched
P="src/Patches/YearStructureProvider56.php"
H="tests/stage56_source_bound_php_year.php"
BASELINE_BIGINT_BLOB="3ec9a816ed2c704998018abab36efa5a8e98d20c"
BASELINE_BIGINT_SHA256="85c94eda4bb3d046954ac7561a322da26191548d7deabb423b3b40e1e4c0cefe"
CANDIDATE_BIGINT_BLOB="049bdf73242b24a51357da1ab832df6c92c69d83"
CANDIDATE_BIGINT_SHA256="db465b10a1c3e1177a049caed9532a7128f107a2c76bbd52c6be590b0fc883b0"
PINS={
 B:BASELINE_BIGINT_BLOB,
 P:"8d4afe6838a31f76a8a94f5196c8f6c9e30fe73d",
 H:"020ee3cf81b4e7291bcb4b7ad4805eb385e08528",
 "provider_gmp_adapter.php":"df4df92059bb448067d85fea2d620e3ae037330b",
 "source_shape_gmp_worker.php":"09fbb522f1d1c7c0333e1484d26090380ee1d8c1"}
WITNESSES={
 "reference.json":"46b2f316eb2b08c2dc99fd827d8e0a227061c9b97bbb708842318c08a7bf1880",
 "external-gates.json":"f2d5c4275dcc4294bd892b8699f8a41b07852940906c13c8f8e43229fefa46c1",
 "scroll-gates-report.json":"ea04f4e97a6e3dac3ed3f7070f977fe10e1d30768c3b0a7b2727fec8ba87e7ad"}
WALL=900
RAM=536870912
DISK=2147483648

def need(ok,msg):
    if not ok: raise RuntimeError(msg)
def sha(b): return hashlib.sha256(b).hexdigest()
def file_sha(p):
    with p.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()
def blob(b): return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def git(r,*args):
    return subprocess.run(["git","-C",str(r),*args],capture_output=True,
                          check=True,timeout=90).stdout
def clean(r,head):
    need(git(r,"rev-parse","HEAD").decode().strip()==head,"HEAD_MISMATCH")
    need(not git(r,"status","--porcelain","--untracked-files=all"),"DIRTY_CHECKOUT")
def replace(b,old,new):
    need(b.count(old)==1,"ANCHOR_DRIFT")
    c=b.replace(old,new,1)
    need(c.count(new)==1 and c.replace(new,old,1)==b,"REVERSE_DIFF")
    return c
def save(p,d): p.write_text(json.dumps(d,indent=2,sort_keys=True)+"\n")

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for flag in ("php-root","canonical-root","external-zip","output"):
        ap.add_argument("--"+flag,type=Path,required=True)
    ap.add_argument("--year",type=int,choices=[4999,5000],required=True)
    ap.add_argument("--backend",choices=["baseline","gmp"],required=True)
    a=ap.parse_args()
    prod=a.php_root.resolve(strict=True); canon=a.canonical_root.resolve(strict=True)
    qa=Path(__file__).resolve().parents[2]; out=a.output.resolve()
    need(len({prod,canon,qa})==3,"SEPARATE_CHECKOUTS")
    for r in (prod,canon,qa): need(out!=r and r not in out.parents,"OUTPUT_INSIDE_CHECKOUT")
    qhead=git(qa,"rev-parse","HEAD").decode().strip()
    for r,h in ((prod,PROD),(canon,CANON),(qa,qhead)): clean(r,h)
    adapter=Path(__file__).resolve().with_name("provider_gmp_adapter.php")
    worker=adapter.with_name("source_shape_gmp_worker.php")
    candidate_bigint=(qa/B).read_bytes()
    need(blob(candidate_bigint)==CANDIDATE_BIGINT_BLOB and
         sha(candidate_bigint)==CANDIDATE_BIGINT_SHA256,"QA_BIGINT_CANDIDATE")
    for f,k in ((prod/B,B),(prod/P,P),(prod/H,H),(adapter,adapter.name),(worker,worker.name)):
        need(blob(f.read_bytes())==PINS[k],"BLOB_"+k)
    need(sha((prod/B).read_bytes())==BASELINE_BIGINT_SHA256,"BASELINE_BIGINT_SHA256")
    archive=a.external_zip.resolve(strict=True)
    need(archive.stat().st_size<=DISK and file_sha(archive)==EXT,"EXTERNAL_ZIP")
    out.mkdir(parents=True,exist_ok=False)
    record={"project_id":"PC-BRANCH-PHP-MALAY","year":a.year,"backend":a.backend,
            "production_base":PROD,"canonical_head":CANON,"qa_head":qhead,
            "adapter_blob":PINS[adapter.name],"worker_blob":PINS[worker.name],
            "baseline_bigint_blob":BASELINE_BIGINT_BLOB,
            "baseline_bigint_sha256":BASELINE_BIGINT_SHA256,
            "candidate_bigint_blob":CANDIDATE_BIGINT_BLOB,
            "candidate_bigint_sha256":CANDIDATE_BIGINT_SHA256,
            "candidate_bigint_applied_to_both_backends":True,
            "external_zip_sha256":EXT,"witness_sha256":WITNESSES,
            "wall_s":WALL,"cpu_s":WALL,"address_space_bytes":RAM,
            "per_file_bytes":DISK,"aggregate_peak_disk_hard_cap":False,
            "stage56_accepted":False,"provider_accepted":False}
    rc=99; root=prod; overlay=out/"candidate-worktree"; created=False
    save(out/"provenance.json",record)
    try:
        with zipfile.ZipFile(archive) as z:
            need(sum(i.file_size for i in z.infolist())<=DISK and z.testzip() is None,"ZIP_CRC_SIZE")
            for n,h in WITNESSES.items():
                entry="stage56-external-evidence/"+n
                need(z.namelist().count(entry)==1,"ZIP_ENTRY")
                raw=z.read(entry); need(sha(raw)==h,"WITNESS_"+n); (out/n).write_bytes(raw)

        # Both backends run from separate disposable worktrees based on the
        # pinned production tree, with the exact same QA BigInt candidate.
        # Only the GMP backend receives the provider/harness adapter overlay.
        git(prod,"worktree","add","--detach",str(overlay),PROD); created=True
        root=overlay; clean(root,PROD)
        b0=(root/B).read_bytes(); p0=(root/P).read_bytes(); h0=(root/H).read_bytes()
        need(blob(b0)==BASELINE_BIGINT_BLOB and sha(b0)==BASELINE_BIGINT_SHA256,
             "OVERLAY_BASELINE_BIGINT")
        need(blob(p0)==PINS[P] and blob(h0)==PINS[H],"OVERLAY_PROVIDER_BASELINE")
        (root/B).write_bytes(candidate_bigint)
        expected_files={B:candidate_bigint}
        overlay_files={B:{
            "before_blob":blob(b0),"before_sha256":sha(b0),
            "after_blob":blob(candidate_bigint),"after_sha256":sha(candidate_bigint)}}
        m0=(root/M).read_bytes(); m1=lifetime_patch(m0)
        need(blob(m1)=="a522a7b18a48a711da4b1803aa75da86802255c0" and sha(m1)=="9954116963b1b0470b3eb38f1f8b9c4a25a942d2fa020da00cb377a73ecf84c9","ACCEPTED_5001_LIFETIME_BYTES")
        (root/M).write_bytes(m1); expected_files[M]=m1
        overlay_files[M]={"before_blob":blob(m0),"after_blob":blob(m1),"before_sha256":sha(m0),"after_sha256":sha(m1),"reverse_diff_exact":True}
        if a.backend=="gmp":
            p1=replace(p0,b"private MonthWeavingRanker56 $ranker;",b"private \\Stage56GmpQaAdapter $ranker;")
            p1=replace(p1,b"$this->ranker=new MonthWeavingRanker56();",b"$this->ranker=new \\Stage56GmpQaAdapter();")
            h1=replace(h0,b"$ranker=new MonthWeavingRanker56();",b"$ranker=new \\Stage56GmpQaAdapter();")
            (root/P).write_bytes(p1); (root/H).write_bytes(h1)
            expected_files[P]=p1; expected_files[H]=h1
            overlay_files[P]={"before_blob":blob(p0),"after_blob":blob(p1)}
            overlay_files[H]={"before_blob":blob(h0),"after_blob":blob(h1)}
        expected_paths=set(expected_files)
        need(set(git(root,"diff","--name-only").decode().splitlines())==expected_paths,
             "OVERLAY_SCOPE")
        (out/"overlay.diff").write_bytes(git(root,"diff","--binary"))
        record["overlay"]={"changed_paths":sorted(expected_paths),"files":overlay_files}
        save(out/"provenance.json",record)

        with (out/"lint.txt").open("wb") as log:
            lint_files=[root/B,root/P,root/H,root/M]+([adapter] if a.backend=="gmp" else [])
            for f in lint_files:
                subprocess.run(["php","-l",str(f)],check=True,stdout=log,stderr=subprocess.STDOUT,timeout=30)
            subprocess.run(["php","--ri","gmp"],check=True,stdout=log,stderr=subprocess.STDOUT,timeout=30)
        tmp=out/"tmp"; tmp.mkdir()
        env=dict(os.environ,GITHUB_SHA=PROD,TMPDIR=str(tmp),PYTHONDONTWRITEBYTECODE="1")
        cmd=["/usr/bin/time","-v","-o",str(out/"resource.txt"),
             "timeout","-k","2s",str(WALL)+"s","strace","-f","-qq","-e","trace=mmap,mremap,brk","-o",str(out/"allocation-syscalls.txt"),"prlimit","--as="+str(RAM),
             "--cpu="+str(WALL),"--fsize="+str(DISK),"--","php","-d","memory_limit=512M"]
        if a.backend=="gmp": cmd += ["-d","auto_prepend_file="+str(adapter)]
        cmd += [str(root/H),str(canon),str(out/"reference.json"),str(out/"external-gates.json"),
                str(out/"scroll-gates-report.json"),str(a.year),str(out/"structure.json")]
        with (out/"stdout.txt").open("wb") as so,(out/"stderr.txt").open("wb") as se:
            rc=subprocess.run(cmd,cwd=root,env=env,stdout=so,stderr=se,timeout=WALL+15).returncode
        for rel,data in expected_files.items():
            need((root/rel).read_bytes()==data,"OVERLAY_MUTATED_"+rel)
        need(set(git(root,"diff","--name-only").decode().splitlines())==expected_paths,
             "OVERLAY_SCOPE_AFTER")
        need(not git(root,"ls-files","--others","--exclude-standard"),"OVERLAY_UNTRACKED")
        record["php_exit"]=rc
        trace=(out/"allocation-syscalls.txt").read_text()
        record["allocation_trace_bytes"]=len(trace.encode())
        record["enomem_events"]=sum("= -1 ENOMEM" in line for line in trace.splitlines())
        need(trace and record["enomem_events"]==0 and not any("= -1" in line for line in trace.splitlines()),"ALLOCATION_FAILURE_OR_MISSING_TRACE")
        if rc==0:
            d=json.loads((out/"structure.json").read_text())
            need(d["status"]=="PHP_REAL_YEAR_QA_PASS_NOT_STAGE56_ACCEPTANCE" and
                 d["year"]==a.year and d["branch_sha"]==PROD and
                 d["month_differential"]=="PASS" and d["rank_roundtrip"]=="PASS" and
                 not (out/"stderr.txt").stat().st_size,"HARNESS_RESULT")
    except BaseException as e:
        record["error"]=str(e); rc=99
    finally:
        if created:
            try: git(prod,"worktree","remove","--force",str(overlay))
            except BaseException as e: record["cleanup_error"]=str(e); rc=99
        for r,h in ((prod,PROD),(canon,CANON),(qa,qhead)):
            try: clean(r,h)
            except BaseException as e: record["source_postcheck_error"]=str(e); rc=99
        record["worktree_removed_and_sources_clean"]=created and not overlay.exists() and not any(k in record for k in ("cleanup_error","source_postcheck_error"))
        if not record["worktree_removed_and_sources_clean"]: rc=99
        # Final aggregate is recorded, not claimed to be a peak hard quota.
        size=sum(f.stat().st_size for f in out.rglob("*") if f.is_file())
        record["final_evidence_bytes"]=size
        if size>DISK: rc=99
        record["runner_exit"]=rc; save(out/"provenance.json",record)
        (out/"exit.txt").write_text(str(rc)+"\n")
        with (out/"SHA256SUMS").open("w") as m:
            for f in sorted(out.rglob("*")):
                if f.is_file() and f.name!="SHA256SUMS":
                    m.write(file_sha(f)+"  "+f.relative_to(out).as_posix()+"\n")
    return rc

if __name__=="__main__":
    try: sys.exit(main())
    except (OSError,RuntimeError,ValueError,subprocess.SubprocessError) as e:
        print("QA_PROVIDER_PREFLIGHT_ERROR:",e,file=sys.stderr); sys.exit(99)
