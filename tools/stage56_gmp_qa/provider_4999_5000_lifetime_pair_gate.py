#!/usr/bin/env python3
"""Independent translated choice and ordered-structure comparison, QA only.
Use pinned canonical core and existing externally produced full weave witness.
Does not derive expected count/rank/stream from PHP candidate output.
"""
import argparse, hashlib, importlib.util, json, math, subprocess, sys, zipfile
from pathlib import Path
from provider_4999_5000_lifetime_pair_runner import (PROD,CANON,WITNESSES,blob,clean,need,sha,
    B,P,H,M,M_PIN,BASELINE_BIGINT_BLOB,BASELINE_BIGINT_SHA256,
    CANDIDATE_BIGINT_BLOB,CANDIDATE_BIGINT_SHA256)

COUNT_PINS={
 4999:"21b3283a6083ed085deb3d0da4b85b992794159f306c33ab314f2be46fc25b34",
 5000:"2be2742413ac1c6f9ad5a26fe01acb053b94ee8d1580307484f58b2c28d0859c",
 5001:"2c3dc8d8096e6e826772e9560af837fcb301d66117fe3395fc4081b0c62236be"}
C=-13334246
CORE="implementations/python/pastafari_calendar/core.py"
CORE_BLOB="e99f6a6b2413bed2f972ef24360a466df59e34cd"
def load_json(p): return json.loads(p.read_bytes())
def digest_decimal(n): return sha(json.dumps(str(n),separators=(",",":")).encode())
def expected(canon,evidence,year):
    for n,pin in WITNESSES.items(): need(sha((evidence/n).read_bytes())==pin,"WITNESS_"+n)
    ref=load_json(evidence/"reference.json")
    gates=load_json(evidence/"external-gates.json")
    core_file=canon/CORE; data=core_file.read_bytes()
    need(blob(data)==CORE_BLOB and sha(data)==ref["source"]["provider"]["sha256"],"CANONICAL_CORE")
    sys.dont_write_bytecode=True
    spec=importlib.util.spec_from_file_location("stage56_pinned_core",core_file)
    core=importlib.util.module_from_spec(spec); sys.modules[spec.name]=core; spec.loader.exec_module(core)
    need(core.FOUNDATION_JDN==C,"FOUNDATION")
    y=gates["years"][year-4999]; r=ref["years"][year-4999]
    pos={int(k):v for k,v in gates["gate_positions"].items()}
    p,q=y["openGateIndex"],y["closeGateIndex"]
    days=y["closeGateDay"]-y["openGateDay"]; g=q-p
    sauce=core.sauce(C,y["openGateDay"]+1)
    trace={}
    def choice(stage,bowl,seal,count):
        need(type(count)==int and count>0,"COUNT_TYPE")
        desc=core.response_descriptor(sauce,bowl-1,seal)
        rank=core.choose_uniform(sauce,bowl-1,seal,count)
        trace[stage]={"bowl":bowl,"seal":seal,"count":str(count),
                      "stream_first":str(desc.first),"stream_step":desc.step,"rank":str(rank)}
        return rank
    k=5+choice("cutlet_count_choice",2,20,min(17,g)-5)
    forced=next((i-p for i in range(p+1,q) if pos[i]==C),None) if y["openGateDay"]<C<=y["closeGateDay"] else None
    partition_count=math.comb(g-1,k-1) if forced is None else math.comb(g-2,k-2)
    part=list(core.unrank_composition(g,k,forced,choice("cutlet_partition_choice",2,21,partition_count)))
    cn=core.unrank_permutation_names(core.CUTLET_NAMES,k,choice("cutlet_names_choice",5,22,math.perm(len(core.CUTLET_NAMES),k)))
    cut_names=[core.CUTLET_NAMES.index(n)+1 for n in cn]
    cuts=[]; cursor=p
    for n,size in zip(cut_names,part):
        old=cursor; cursor+=size
        cuts.append({"canonicalIndex":n,"openGateIndex":old,"closeGateIndex":cursor,
                     "firstDay":pos[old]+1,"lastDay":pos[cursor]})
    need(cursor==q,"CUTLET_COVERAGE")
    lo=(days+122)//123; hi=min(47,days//4)
    m=lo-1+choice("month_count_choice",3,30,hi-lo+1)
    lengths=list(core.unrank_month_lengths(days,m,choice("month_lengths_choice",3,31,
                   core.bounded_month_length_count(days,m))))
    need(lengths==r["month_lengths"],"CANONICAL_REFERENCE_LENGTHS")
    count=core.interleaving_count(lengths)
    need(digest_decimal(count)==COUNT_PINS[year],"INDEPENDENT_FULL_COUNT_PIN")
    choice("month_weaving_choice",4,32,count)
    names=core.unrank_permutation_names(core.MONTH_NAMES,m,choice("month_names_choice",5,33,math.perm(len(core.MONTH_NAMES),m)))
    structure={"cutletCount":k,"cutletPartition":part,"cutletNameIndices":cut_names,
               "cutlets":cuts,"monthCount":m,"monthLengths":lengths,
               "monthWeaving":r["month_weaving"],
               "monthNameIndices":[core.MONTH_NAMES.index(n)+1 for n in names]}
    return trace,structure

def compare(directory,trace,structure,year,backend):
    p=load_json(directory/"provenance.json")
    need(p["backend"]==backend and p["year"]==year and p["production_base"]==PROD
         and p["canonical_head"]==CANON,"PAIR_PROVENANCE")
    need(p.get("candidate_bigint_applied_to_both_backends") is True and
         p.get("baseline_bigint_blob")==BASELINE_BIGINT_BLOB and
         p.get("baseline_bigint_sha256")==BASELINE_BIGINT_SHA256 and
         p.get("candidate_bigint_blob")==CANDIDATE_BIGINT_BLOB and
         p.get("candidate_bigint_sha256")==CANDIDATE_BIGINT_SHA256,
         "PATCHED_BIGINT_PAIR_PROVENANCE")
    overlay=p.get("overlay")
    expected_paths=sorted([B,M] if backend=="baseline" else [B,M,P,H])
    need(isinstance(overlay,dict) and overlay.get("changed_paths")==expected_paths,
         "PATCHED_BIGINT_OVERLAY_SCOPE")
    files=overlay.get("files")
    need(isinstance(files,dict) and B in files,"PATCHED_BIGINT_OVERLAY_FILES")
    life=files[M]
    need(life["before_blob"]==M_PIN and life["after_blob"]=="a522a7b18a48a711da4b1803aa75da86802255c0" and life["after_sha256"]=="9954116963b1b0470b3eb38f1f8b9c4a25a942d2fa020da00cb377a73ecf84c9" and life["reverse_diff_exact"] is True,"LIFETIME_PATCH_RECEIPT")
    need(p["worktree_removed_and_sources_clean"] is True and p["enomem_events"]==0 and p["allocation_trace_bytes"]>0,"CLEANUP_OR_ENOMEM")
    need(p["address_space_bytes"]==536870912 and p["cpu_s"]==p["wall_s"]==900,"LIMITS")
    need((directory/"stderr.txt").stat().st_size==0,"STDERR")
    bigint=files[B]
    need(bigint.get("before_blob")==BASELINE_BIGINT_BLOB and
         bigint.get("before_sha256")==BASELINE_BIGINT_SHA256 and
         bigint.get("after_blob")==CANDIDATE_BIGINT_BLOB and
         bigint.get("after_sha256")==CANDIDATE_BIGINT_SHA256,
         "PATCHED_BIGINT_OVERLAY_BYTES")
    if backend=="gmp":
        need(files[P].get("before_blob")=="8d4afe6838a31f76a8a94f5196c8f6c9e30fe73d" and
             files[H].get("before_blob")=="020ee3cf81b4e7291bcb4b7ad4805eb385e08528" and
             files[P].get("after_blob")!=files[P].get("before_blob") and
             files[H].get("after_blob")!=files[H].get("before_blob"),
             "GMP_PROVIDER_OVERLAY_SCOPE")
    if p["runner_exit"]!=0: return {"exit":p["runner_exit"],"status":"NOT_PASS"}
    d=load_json(directory/"structure.json")
    need(d["structure"]==structure,"ORDERED_STRUCTURE_MISMATCH_"+backend)
    need(d["month_differential"]==d["rank_roundtrip"]=="PASS","ROUNDTRIP")
    actual={}
    for line in (directory/"structure.json.profile.jsonl").read_text().splitlines():
        row=json.loads(line); stage=row["stage"]
        if row["type"]=="end" and stage in trace:
            need(stage not in actual and row["status"]=="ok","CHOICE_PROFILE_DUP_OR_ERROR")
            actual[stage]={k:row[k] for k in trace[stage]}
    need(actual==trace,"CHOICE_TRACE_MISMATCH_"+backend)
    t=d["provider_seconds"]
    need(type(t) in (float,int) and math.isfinite(t) and t>0,"PROVIDER_TIME")
    return {"exit":0,"status":"INDEPENDENT_CHOICES_AND_STRUCTURE_PASS",
            "provider_seconds":t,"choice_count":len(trace)}

def main():
    sys.set_int_max_str_digits(20000)
    ap=argparse.ArgumentParser(description=__doc__)
    for flag in ("canonical-root","baseline","gmp","output"):
        ap.add_argument("--"+flag,type=Path,required=True)
    ap.add_argument("--year",type=int,choices=[4999,5000],required=True)
    ap.add_argument("--frozen-pair-zip",type=Path,required=True)
    a=ap.parse_args(); canon=a.canonical_root.resolve(strict=True)
    clean(canon,CANON)
    trace,structure=expected(canon,a.gmp,a.year)
    frozen_pins={4999:"3390ce71c5915c63a0725a52cdda67f1f7770eaeca7d315a8aa793c2f995ddcc",5000:"f0867747ff6ca1f6c03f019be572fdd19ea71994b2f0224a3b2768f2bad03a50"}
    need(sha(a.frozen_pair_zip.read_bytes())==frozen_pins[a.year],"FROZEN_PRIOR_ZIP")
    with zipfile.ZipFile(a.frozen_pair_zip) as z:
        need(z.testzip() is None and z.namelist().count("paired.json")==1,"FROZEN_PRIOR_CRC")
        prior=json.loads(z.read("paired.json"))
    need(prior["year"]==a.year and prior["source_commit"]==CANON and prior["provider_speed_gate"]=="PAIRED_YEAR_PASS","FROZEN_PRIOR_ID")
    need(prior["expected_choices"]==trace,"FROZEN_CHOICES")
    need(prior["expected_structure_sha256"]==sha(json.dumps(structure,sort_keys=True,separators=(",",":")).encode()),"FROZEN_STRUCTURE")

    b=load_json(a.baseline/"provenance.json"); g=load_json(a.gmp/"provenance.json")
    need(b["overlay"]["files"][M]==g["overlay"]["files"][M],"SAME_LIFETIME_PATCH")
    out={"project_id":"PC-BRANCH-PHP-MALAY","year":a.year,"source_commit":CANON,
         "raw_parity":False,"stage56_accepted":False,"frozen_prior_zip_sha256":frozen_pins[a.year],"expected_choices":trace,
         "expected_structure_sha256":sha(json.dumps(structure,sort_keys=True,separators=(",",":")).encode())}
    for backend,root in (("baseline",a.baseline),("gmp",a.gmp)):
        try: out[backend]=compare(root,trace,structure,a.year,backend)
        except (OSError,ValueError,RuntimeError,KeyError,TypeError) as e:
            out[backend]={"status":"NOT_PASS","error":str(e)}
    clean(canon,CANON)
    both=all(out[b]["status"]=="INDEPENDENT_CHOICES_AND_STRUCTURE_PASS" for b in ("baseline","gmp"))
    out["provider_speed_gate"]="NOT_ACCEPTED"
    if both:
        b=out["baseline"]["provider_seconds"]; g=out["gmp"]["provider_seconds"]
        out["paired_speedup_fraction"]=1-g/b
        if g<=0.8*b: out["provider_speed_gate"]="PAIRED_YEAR_PASS"
    with a.output.open("x") as f: json.dump(out,f,indent=2,sort_keys=True);f.write("\n")
    return 0 if out["provider_speed_gate"]=="PAIRED_YEAR_PASS" else 1

if __name__=="__main__":
    try: sys.exit(main())
    except (OSError,ValueError,RuntimeError,KeyError,TypeError,subprocess.SubprocessError) as e:
        print("QA_CHOICE_TRACE_ERROR:",e,file=sys.stderr);sys.exit(2)
