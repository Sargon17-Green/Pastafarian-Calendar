#!/usr/bin/env python3
"""إعادة اختبار القفل الجديد؛ لا قبول للمرحلة ولا ترقية إنتاجية."""
import argparse, hashlib, json, os, pathlib, subprocess, sys
ROOT=pathlib.Path.cwd()
LOCK=ROOT/"source_lock"
sys.path.insert(0,str(ROOT/"tools"))
sys.path.insert(0,str(LOCK/"tools"))
import stage23_leaf_lifetime as leaf
import stage23_full_differential_batch as batch
full,diff,measure=batch.full,batch.diff,batch.measure
OLD="422874de123623dc262eecc80e3624fc9f02c281"
NEW_BLOB="46b57a6257ee5e38b2b47707b11894ca7db616a5"
NEW_SHA256="6f33aa5732ed20b5b783918b6910c83955684f531670ee7e692650ff588017f3"
RUNTIME="eb3135565a8670cced3f6bbca4dbf7b014c45634"
RUNTIME_SHA256="a514687e12a8b400a678319b019edd59d98aa82ec3f41303ed67c3f2e78e2c0f"
OLD_CLEANUP=b"[z;0>][%z;1-z:]#"
CLEANUP=b"[z;31>]["+b"%"*32+b"z;32-z:]#"+OLD_CLEANUP
GUARD=b'\xc2\xa70=~["S23_NONEMPTY"0 0/]?\n'
def sha(b): return hashlib.sha256(b).hexdigest()
def git(*a,cwd=ROOT):
    return subprocess.check_output(["git",*a],cwd=cwd,timeout=30).decode().strip()
def dump(p,o):
    p.write_text(json.dumps(o,indent=2,sort_keys=True,ensure_ascii=False)+"\n",encoding="utf-8")
def locked(out):
    assert __debug__
    head=os.environ["GITHUB_SHA"]
    assert head==os.environ["SOURCE_PIN"]==git("rev-parse","HEAD")
    assert os.environ["GITHUB_REF"]=="refs/heads/FALSE+العربية"
    assert os.environ["GITHUB_RUN_ATTEMPT"]=="1"
    assert git("rev-parse","HEAD",cwd=LOCK)==OLD==leaf.SOURCE==batch.SOURCE
    assert git("rev-parse","HEAD",cwd=ROOT/"upstream_src")==RUNTIME==measure.RT
    assert os.environ["RUNTIME_PIN"]==RUNTIME
    assert measure.LIMIT==2*1024**3==batch.LIMIT and batch.TIMEOUT==600
    assert git("diff","--name-only",OLD,head,"--","src")=="src/bigint.false"
    assert git("rev-parse",head+":src/bigint.false")==NEW_BLOB
    assert PathImportCheck()
    full.E=out
    big=full.pinned("src/bigint.false","1e8de1147ba46cd0eb75a47f24673bbd9783946f")
    boot=full.pinned("src/monster_bootstrap.false","f3e51dabc3c4afc95ad75ea79c572f5024f75a38")
    js=full.pinned("tools/preintegration_op57_design_oracle.mjs","c04b450b40ec6b093fbc48e5f4c4212c427a2eca")
    for name in ("test/normative_reference.false","tools/stage23_measure.py","tools/stage23_differential.py"):
        full.pinned(name)
    candidate,changes=leaf.transform(big)
    actual=(ROOT/"src/bigint.false").read_bytes()
    assert actual==candidate and leaf.blob(actual)==NEW_BLOB and sha(actual)==NEW_SHA256
    assert [c["op"] for c in changes]==[1,2,3,4]
    reverse=actual.decode()
    for c in reversed(changes):
        assert reverse.count(c["new"])==1
        reverse=reverse.replace(c["new"],c["old"],1)
    assert reverse.encode()==big
    assert (ROOT/"src/monster_bootstrap.false").read_bytes()==boot
    (out/"new-bigint.false").write_bytes(actual)
    dump(out/"reverse-diff.json",changes)
    qa={}
    pins={"tools/stage23_leaf_lifetime.py":"3b21e5f95d7ce835752218cbed4a25198beeb8d9",
          "tools/stage23_full_differential.py":"611f4b2f1a6868e6c6fa82217f208b83065ffe67",
          "tools/stage23_full_differential_batch.py":"9159c01b3430d73a923a81b9dcf5aa33d42d6606"}
    for name in (*pins,"tools/stage23_new_source_matrix.py",".github/workflows/false-arabic-stage23-new-source-matrix.yml","qa/STAGE23_NEW_SOURCE_CONTRACT_20261211.md"):
        data=(ROOT/name).read_bytes()
        assert leaf.blob(data)==git("rev-parse",head+":"+name)
        if name in pins: assert leaf.blob(data)==pins[name]
        p=out/"qa-source"/name
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(data);qa[name]=sha(data)
    runtime=ROOT/"upstream/false_int"
    assert sha(runtime.read_bytes())==RUNTIME_SHA256
    stones,records,extended=full.corpus(js)
    assert len(records)==55 and extended==batch.EXTENDED_ORACLE_SHA
    assert sha((out/"corpus.json").read_bytes())==batch.CORPUS_SHA
    info={"project_id":"PC-BRANCH-FALSE-ARABIC","source_lock":head,"historical_oracle_lock":OLD,
          "new_bigint_blob":NEW_BLOB,"new_bigint_sha256":NEW_SHA256,"runtime_pin":RUNTIME,
          "runtime_sha256":RUNTIME_SHA256,"qa_source_sha256":qa,"corpus_sha256":batch.CORPUS_SHA,
          "extended_oracle_sha256":extended,"independent_math_agreement_pairs":55,
          "reverse_diff_exact":True,"transitive_table_lifetime_proven":False,"stage_acceptance":False,
          "production_promotion":False,"github_run_id":os.environ["GITHUB_RUN_ID"],
          "github_run_attempt":os.environ["GITHUB_RUN_ATTEMPT"]}
    return big,actual,boot,stones,records,info
def PathImportCheck():
    return (pathlib.Path(diff.__file__).resolve()==LOCK/"tools/stage23_differential.py"
            and pathlib.Path(measure.__file__).resolve()==LOCK/"tools/stage23_measure.py"
            and full.diff is diff and diff.measure is measure)
def preflight(out,big,new,boot):
    leaf.E=out
    checks=[]
    for name,source,mode,stale,expected,code in (
          ("old-positive",big,False,False,b"LIFE_OK",0),
          ("new-positive",new,True,False,b"LIFE_OK",0),
          ("new-stale-negative",new,True,True,b"LIFE_STALE_REFERENCE",1)):
        body,count,heap=leaf.fixture(mode,stale)
        assert count==49
        r=leaf.run(name,source+b"\n"+boot+b"\n"+body,expected,code)
        checks.append(r)
        assert r["pass_control"]
    runtime=ROOT/"upstream/false_int"
    cleanup=[]
    for n in (0,1,31,32,33,63,64,65,262144):
        p=out/f"cleanup_{n}.false"
        p.write_bytes(f"0z:[z;{n}<][7z;1+z:]#".encode()+CLEANUP+b'z;0=~["Z_BAD"0 0/]?'+GUARD+b'"BLOCK_OK"\n')
        x=subprocess.run([str(runtime),"-e",str(p)],capture_output=True,timeout=15,preexec_fn=measure.limits)
        cleanup.append({"n":n,"exit":x.returncode,"stdout":x.stdout.decode(),"stderr":x.stderr.decode(),"sha256":sha(p.read_bytes())})
        assert x.returncode==0 and x.stdout==b"BLOCK_OK" and not x.stderr
    p=out/"cleanup_short_drop_mutant.false"
    p.write_bytes(b"0z:[z;65<][7z;1+z:]#"+CLEANUP.replace(b"%"*32,b"%"*31,1)+GUARD+b'"BLOCK_OK"\n')
    x=subprocess.run([str(runtime),"-e",str(p)],capture_output=True,timeout=15,preexec_fn=measure.limits)
    cleanup.append({"mutant":True,"exit":x.returncode,"stdout":x.stdout.decode(),"stderr":x.stderr.decode(),"sha256":sha(p.read_bytes())})
    assert x.returncode==1 and x.stdout==b"S23_NONEMPTY"
    dump(out/"preflight.json",{"leaf_checks":checks,"cleanup_checks":cleanup,"pass":True})
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--mode",choices=("instrumented","original"),required=True)
    p.add_argument("--pair-index",type=int,required=True)
    p.add_argument("--preflight",action="store_true")
    a=p.parse_args()
    assert 0<=a.pair_index<55
    assert not a.preflight or (a.mode,a.pair_index)==("instrumented",8)
    out=ROOT/"evidence/stage23_new_source"/f"{a.mode}_{a.pair_index:02d}"
    out.mkdir(parents=True,exist_ok=False)
    big,new,boot,stones,records,info=locked(out)
    if a.preflight: preflight(out,big,new,boot)
    row=records[a.pair_index]
    body,outer=measure.fixture(row)
    scalar=inline=extra=0
    if a.mode=="instrumented":
        instrumented,inline,scalar=diff.instrument(boot.decode(),stones,row)
        assert scalar==318
        anchor="o;1+g;!v:o;2+g;!u:\n"
        add=['v;y;<["S23_FULL_BOWLS_FRESH"0 0/]?','u;y;<["S23_FULL_ORDER_FRESH"0 0/]?',
             'v;o;=["S23_FULL_BOWLS_ROOT_ALIAS"0 0/]?','u;o;=["S23_FULL_ORDER_ROOT_ALIAS"0 0/]?']
        assert body.count(anchor)==1
        body=body.replace(anchor,anchor+"\n".join(add)+"\n",1)
        extra=len(add)
        bs=instrumented.encode()
    else:
        bs=boot
    suffix=b"\n"+bs+b"\n"+body.encode()
    assert suffix.endswith(OLD_CLEANUP+b"\n") and suffix.count(OLD_CLEANUP)==1
    original_program=big+suffix
    single=new+suffix+GUARD
    program=single.replace(OLD_CLEANUP,CLEANUP,1)
    assert program.count(CLEANUP)==1 and program.replace(CLEANUP,OLD_CLEANUP,1)==single
    assert program.endswith(GUARD) and program.count(GUARD)==1
    assert big+single[len(new):-len(GUARD)]==original_program
    for name,data in (("historical_program.false",original_program),("new_single_cleanup.false",single),("program.false",program)):
        (out/name).write_bytes(data)
    rec={**info,"mode":a.mode,"pair_index":a.pair_index,"pair":row["pair"],
         "scalar_checkpoints":scalar,"inline_cell_assertions":inline,"fixture_assertions":outer,
         "additional_table_assertions":extra,"outer_assertions":outer+extra+1,
         "historical_program_sha256":sha(original_program),"new_single_cleanup_sha256":sha(single),
         "program_sha256":sha(program),"cleanup_reverse_diff_exact":True,"stack_empty_guard":True,
         "cleanup_block":32,"modified_qa_cleanup":True,"original_old_lock_coverage_credit":False,
         "new_source_native_coverage_credit":False,"native_executed":False,"probe_pass":False,
         "timeout_seconds":600,"address_space_limit_bytes":2*1024**3}
    dump(out/"receipt.json",rec)
    rec.update(batch.run_native(out/"program.false",out))
    rec["new_source_native_coverage_credit"]=bool(rec["probe_pass"])
    dump(out/"receipt.json",rec)
    print(json.dumps(rec,ensure_ascii=False,sort_keys=True),flush=True)
    assert rec["probe_pass"]
if __name__=="__main__": main()
