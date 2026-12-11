#!/usr/bin/env python3
"""Fail-closed whole-Stage04 evidence-consistency gate; not a live CI verifier."""
from __future__ import annotations
import argparse
import csv
import io
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

PROJECT = "PC-BRANCH-RUST-AZERBAIJANI"
F = -15055671
APPROVAL = ("audit/STAGE_04_RUST_AUTHORIZED_RECONSTRUCTION_SUBSTITUTION_2026-11-22.md",
            "e072d0f73e79dbecd354ed267782d257d539571b")
PRIOR_QA = ("audit/STAGE_04_RUST_APPROVED_SUBSTITUTION_EXACT_CI_ARTIFACT_QA_2026-11-22.md",
            "578621b5f36abbf027f88e9096e833fbb23a9486")
HISTORICAL = ("tools/stage04_rust_witness_provenance.py",
              "4969623f859827a603f88c5811d03ac9463bbd3c")

class GateError(ValueError):
    pass

def require(ok: bool, message: str) -> None:
    if not ok:
        raise GateError(message)

def offset_cases():
    return list(range(-3, 4)) + [s * (1 << bits) for bits in (127, 1025, 4096, 8192) for s in (-1, 1)]

def check_cases(cases):
    require(isinstance(cases, list) and len(cases) == 15, "fifteen differential cases required")
    for i, (delta, c) in enumerate(zip(offset_cases(), cases)):
        require(isinstance(c, dict), "case must be object")
        day = F + delta
        tag = 2 * abs(delta) + (1 if delta >= 0 else 0)
        old = tag - (1 if delta >= 0 else 0)
        required = {"index":i,"offset":str(delta),"day":str(day),
                    "legacy":str(old),"oracle":str(tag),"patched":str(tag),
                    "candidate":str(tag),"classification":"RED" if delta >= 0 else "CONTROL",
                    "pass":True}
        require(all(type(c.get(k)) is type(v) and c.get(k)==v for k,v in required.items()),
                "differential case mismatch " + str(i))
    return True

def check_evidence(root:Path, sha:str):
    require(bool(re.fullmatch(r"[0-9a-f]{40}",sha)), "exact 40-char SHA required")
    get=lambda p: (root/p).read_text(encoding="utf-8")
    j=lambda p: json.loads(get(p))
    require(get("sha.txt").splitlines() == [f"PROJECT_ID={PROJECT}",f"SHA={sha}"], "wrong SHA/project")
    require(get("exit.txt").strip()=="0", "Native exit nonzero")
    stage_result = get("result.txt")
    for marker in ("STAGE04_DISCOVERY02_ARCHIVAL_WITNESS_QA=PASS",
                   "STAGE04_DIRECT_RUNTIME_DIFFERENTIAL=PASS",
                   "STAGE04_AUTHORIZED_RECONSTRUCTION_STATIC_ADMISSION=PASS",
                   "STAGE04_CLOSURE=NOT_CLAIMED"):
        require(marker in stage_result.splitlines(), "missing stage marker "+marker)
    test_specs = (("stage04_tsv_protocol_tests.txt",6),
                  ("stage04_provenance_tests.txt",16),
                  ("stage04_callability_tests.txt",19),
                  ("stage04_substitution_unit_tests.txt",5))
    for name,count in test_specs:
        t = get(name)
        require(f"Ran {count} tests" in t and "\nOK\n" in "\n"+t+"\n"
                and "FAILED" not in t and "ERROR" not in t and "skipped=" not in t,
                "unit tests not complete: "+name)
    source=j("stage04_source_pin.json")
    require(source.get("source_pin_eligible") is True
            and source.get("historical_day_tag_route_proven") is False
            and source.get("observed_runtime_red") is False
            and source.get("stage04_closure")=="NOT_CLAIMED", "source provenance mismatch")
    call=j("stage04_old_rust_callability.json")
    require(call.get("callability_status")=="SOURCE_ONLY_NO_SUPPORTED_SIGNATURE"
            and call.get("callable_day_tag_route_verified") is False
            and call.get("observed_runtime_red") is False
            and call.get("stage04_closure")=="NOT_CLAIMED", "Rust callability claim mismatch")
    sub=j("stage04_reconstructed_substitution.json")
    require(sub.get("project_id")==PROJECT and sub.get("reconstruction_substitution_static_eligible") is True
            and sub.get("historical_pre_stage03_rust_red_proven") is False
            and sub.get("original_historical_gate_unchanged") is True
            and sub.get("native_ci_live_status_checked_by_this_script") is False
            and sub.get("independently_verified_observed_rows")==128
            and sub.get("before_foundation")==64 and sub.get("on_or_after_foundation")==64
            and sub.get("stage04_closure")=="NOT_CLAIMED", "reconstruction admission mismatch")
    diff=j("stage04_direct_runtime_report.json")
    require(diff.get("project_id")==PROJECT and diff.get("stage")=="04/DISCOVERY02"
            and diff.get("status")=="PASS" and diff.get("stage_closure")=="NOT_CLAIMED"
            and (diff.get("rust_rows"),diff.get("red"),diff.get("control"),diff.get("unexpected"),
                 diff.get("patch_ok"),diff.get("candidate_ok"))==(15,8,7,0,15,15),
            "differential summary mismatch")
    check_cases(diff.get("cases"))
    tsv=list(csv.reader(io.StringIO(get("stage04_rust_rows.tsv")),delimiter="\t"))
    require(len(tsv)==16 and tsv[0]==["index","day","oracle","candidate"], "Rust TSV shape mismatch")
    for i,(delta,row) in enumerate(zip(offset_cases(),tsv[1:])):
        tag=2*abs(delta)+(1 if delta>=0 else 0)
        require(row==[str(i),str(F+delta),str(tag),str(tag)],"Rust TSV mismatch "+str(i))
    d=get("stage04_differential_stdout.txt")
    require("STAGE04_CROSS_RUNTIME_RED=8 CONTROL=7 UNEXPECTED=0" in d
            and "STAGE04_CROSS_RUNTIME_PATCH_OK=15 CANDIDATE_OK=15" in d
            and "STAGE04_CROSS_RUNTIME_RESULT=PASS STAGE04_CLOSURE=NOT_CLAIMED" in d,
            "differential output mismatch")
    stdout=get("stdout.txt")
    for marker in ("STAGE04_DISCOVERY02_BASELINE_CASES=7",
                   "STAGE04_DISCOVERY02_ARCHIVED_RED=8 CONTROL=7 UNEXPECTED=0",
                   "STAGE02_DISCOVERY01_EXPECTED_RED=3 CONTROL=1 UNEXPECTED=0",
                   "STAGE03_PATCH01_BOUNDARY_OK=8"):
        require(marker in stdout,"Native regression marker missing")
    require("test result: FAILED" not in stdout, "Rust test failure")
    return {"stage04_completion_evidence_consistency":"PASS",
            "validated_original_rust_tsv_rows":15,"validated_reconstructed_native_observed_rows":128,
            "archived_python_red":8,"archived_python_control":7,
            "historical_pre_stage03_rust_red_proven":False,
            "live_completed_ci_checked_by_this_script":False,
            "closure_candidate":True,"stage04_closure":"ACCEPTED"}

def supported_stage_state(s):
    stage04_accepted = ("CURRENT_STAGE=4" in s
                        and "LAST_COMPLETED_STAGE=4" in s
                        and "CURRENT_KIND=DISCOVERY02" in s
                        and "EXPECTED_REPOSITORY_STATE=DISCOVERY02_STAGE04_ACCEPTED_HOLD_NO_STAGE05" in s)
    stage05_started = ("CURRENT_STAGE=5" in s
                       and "LAST_COMPLETED_STAGE=4" in s
                       and "CURRENT_KIND=PATCH02" in s
                       and "CURRENT_PATCH=PATCH02" in s
                       and "EXPECTED_REPOSITORY_STATE=PATCH02_STAGE05_PENDING_NATIVE" in s)
    stage05_accepted = ("CURRENT_STAGE=5" in s
                        and "LAST_COMPLETED_STAGE=5" in s
                        and "CURRENT_KIND=PATCH02" in s
                        and "CURRENT_PATCH=PATCH02" in s
                        and "EXPECTED_REPOSITORY_STATE=PATCH02_STAGE05_ACCEPTED_READY_STAGE06" in s)
    stage06_started = ("CURRENT_STAGE=6" in s
                       and "LAST_COMPLETED_STAGE=5" in s
                       and "CURRENT_KIND=DISCOVERY03" in s
                       and "CURRENT_PATCH=PATCH02" in s
                       and "EXPECTED_REPOSITORY_STATE=DISCOVERY03_STAGE06_PENDING_NATIVE" in s)
    stage06_accepted = ("CURRENT_STAGE=6" in s
                        and "LAST_COMPLETED_STAGE=6" in s
                        and "CURRENT_KIND=DISCOVERY03" in s
                        and "CURRENT_PATCH=PATCH02" in s
                        and "EXPECTED_REPOSITORY_STATE=DISCOVERY03_STAGE06_ACCEPTED_HOLD_NO_STAGE07" in s)
    stage07_started = ("CURRENT_STAGE=7" in s
                       and "LAST_COMPLETED_STAGE=6" in s
                       and "CURRENT_KIND=PATCH03" in s
                       and "CURRENT_PATCH=PATCH03" in s
                       and "EXPECTED_REPOSITORY_STATE=PATCH03_STAGE07_PENDING_NATIVE" in s)
    stage07_accepted = ("CURRENT_STAGE=7" in s
                        and "LAST_COMPLETED_STAGE=7" in s
                        and "CURRENT_KIND=PATCH03" in s
                        and "CURRENT_PATCH=PATCH03" in s
                        and "EXPECTED_REPOSITORY_STATE=PATCH03_STAGE07_ACCEPTED_HOLD_NO_STAGE08" in s)
    stage08_started = ("CURRENT_STAGE=8" in s
                       and "LAST_COMPLETED_STAGE=7" in s
                       and "CURRENT_KIND=DISCOVERY04" in s
                       and "CURRENT_PATCH=PATCH03" in s
                       and "EXPECTED_REPOSITORY_STATE=DISCOVERY04_STAGE08_PENDING_NATIVE" in s)
    stage08_accepted = ("CURRENT_STAGE=8" in s
                        and "LAST_COMPLETED_STAGE=8" in s
                        and "CURRENT_KIND=DISCOVERY04" in s
                        and "CURRENT_PATCH=PATCH03" in s
                        and "EXPECTED_REPOSITORY_STATE=DISCOVERY04_STAGE08_ACCEPTED_HOLD_NO_STAGE09" in s)
    stage09_started = ("CURRENT_STAGE=9" in s
                       and "LAST_COMPLETED_STAGE=8" in s
                       and "CURRENT_KIND=PATCH04" in s
                       and "CURRENT_PATCH=PATCH04" in s
                       and "EXPECTED_REPOSITORY_STATE=PATCH04_STAGE09_PENDING_NATIVE" in s)
    stage09_accepted = ("CURRENT_STAGE=9" in s
                        and "LAST_COMPLETED_STAGE=9" in s
                        and "CURRENT_KIND=PATCH04" in s
                        and "CURRENT_PATCH=PATCH04" in s
                        and "EXPECTED_REPOSITORY_STATE=PATCH04_STAGE09_ACCEPTED_HOLD_NO_STAGE10" in s)
    stage10_started = ("CURRENT_STAGE=10" in s
                       and "LAST_COMPLETED_STAGE=9" in s
                       and "CURRENT_KIND=DISCOVERY05" in s
                       and "CURRENT_PATCH=PATCH04" in s
                       and "EXPECTED_REPOSITORY_STATE=DISCOVERY05_STAGE10_PENDING_NATIVE" in s)
    stage10_accepted = ("CURRENT_STAGE=10" in s
                        and "LAST_COMPLETED_STAGE=10" in s
                        and "CURRENT_KIND=DISCOVERY05" in s
                        and "CURRENT_PATCH=PATCH04" in s
                        and "EXPECTED_REPOSITORY_STATE=DISCOVERY05_STAGE10_ACCEPTED_HOLD_NO_STAGE11" in s)
    stage11_started = ("CURRENT_STAGE=11" in s
                       and "LAST_COMPLETED_STAGE=10" in s
                       and "CURRENT_KIND=PATCH05" in s
                       and "CURRENT_PATCH=PATCH05" in s
                       and "EXPECTED_REPOSITORY_STATE=PATCH05_STAGE11_PENDING_NATIVE" in s)
    stage11_accepted = ("CURRENT_STAGE=11" in s
                       and "LAST_COMPLETED_STAGE=11" in s
                       and "CURRENT_KIND=PATCH05" in s
                       and "CURRENT_PATCH=PATCH05" in s
                       and "EXPECTED_REPOSITORY_STATE=PATCH05_STAGE11_ACCEPTED_HOLD_NO_STAGE12" in s)
    stage12_started = ("CURRENT_STAGE=12" in s
                       and "LAST_COMPLETED_STAGE=11" in s
                       and "CURRENT_KIND=DISCOVERY06" in s
                       and "CURRENT_PATCH=PATCH05" in s
                       and "EXPECTED_REPOSITORY_STATE=DISCOVERY06_STAGE12_PENDING_NATIVE" in s)
    stage12_accepted = ("CURRENT_STAGE=12" in s
                       and "LAST_COMPLETED_STAGE=12" in s
                       and "CURRENT_KIND=DISCOVERY06" in s
                       and "CURRENT_PATCH=PATCH05" in s
                       and "EXPECTED_REPOSITORY_STATE=DISCOVERY06_STAGE12_ACCEPTED_HOLD_NO_STAGE13" in s)
    stage13_started = ("CURRENT_STAGE=13" in s
                       and "LAST_COMPLETED_STAGE=12" in s
                       and "CURRENT_KIND=PATCH06" in s
                       and "CURRENT_PATCH=PATCH06" in s
                       and "EXPECTED_REPOSITORY_STATE=PATCH06_STAGE13_PENDING_NATIVE" in s)
    stage13_accepted = ("CURRENT_STAGE=13" in s
                       and "LAST_COMPLETED_STAGE=13" in s
                       and "CURRENT_KIND=PATCH06" in s
                       and "CURRENT_PATCH=PATCH06" in s
                       and "EXPECTED_REPOSITORY_STATE=PATCH06_STAGE13_ACCEPTED_HOLD_NO_STAGE14" in s)
    stage14_started = ("CURRENT_STAGE=14" in s
                       and "LAST_COMPLETED_STAGE=13" in s
                       and "CURRENT_KIND=DISCOVERY07" in s
                       and "CURRENT_PATCH=PATCH06" in s
                       and "EXPECTED_REPOSITORY_STATE=DISCOVERY07_STAGE14_PENDING_NATIVE" in s)
    stage14_accepted = ("CURRENT_STAGE=14" in s
                        and "LAST_COMPLETED_STAGE=14" in s
                        and "CURRENT_KIND=DISCOVERY07" in s
                        and "CURRENT_PATCH=PATCH06" in s
                        and "EXPECTED_REPOSITORY_STATE=DISCOVERY07_STAGE14_ACCEPTED_HOLD_NO_STAGE15" in s)
    stage15_started = ("CURRENT_STAGE=15" in s
                       and "LAST_COMPLETED_STAGE=14" in s
                       and "CURRENT_KIND=PATCH07" in s
                       and "CURRENT_PATCH=PATCH07" in s
                       and "EXPECTED_REPOSITORY_STATE=PATCH07_STAGE15_PENDING_NATIVE" in s)
    stage15_accepted = ("CURRENT_STAGE=15" in s
                        and "LAST_COMPLETED_STAGE=15" in s
                        and "CURRENT_KIND=PATCH07" in s
                        and "CURRENT_PATCH=PATCH07" in s
                        and "EXPECTED_REPOSITORY_STATE=PATCH07_STAGE15_ACCEPTED_READY_STAGE16" in s)
    stage16_started = ("CURRENT_STAGE=16" in s
                       and "LAST_COMPLETED_STAGE=15" in s
                       and "CURRENT_KIND=PATCH08" in s
                       and "CURRENT_PATCH=PATCH08" in s
                       and "EXPECTED_REPOSITORY_STATE=PATCH08_STAGE16_PENDING_NATIVE" in s)
    stage16_accepted = ("CURRENT_STAGE=16" in s
                        and "LAST_COMPLETED_STAGE=16" in s
                        and "CURRENT_KIND=PATCH08" in s
                        and "CURRENT_PATCH=PATCH08" in s
                        and "EXPECTED_REPOSITORY_STATE=PATCH08_STAGE16_ACCEPTED_READY_STAGE17" in s)
    stage18_started = ("CURRENT_STAGE=18" in s
                       and "LAST_COMPLETED_STAGE=17" in s
                       and "CURRENT_KIND=DISCOVERY09" in s
                       and "CURRENT_PATCH=PATCH08" in s
                       and "EXPECTED_REPOSITORY_STATE=DISCOVERY09_STAGE18_PENDING_NATIVE" in s)
    stage18_accepted = ("CURRENT_STAGE=18" in s
                        and "LAST_COMPLETED_STAGE=18" in s
                        and "CURRENT_KIND=DISCOVERY09" in s
                        and "CURRENT_PATCH=PATCH08" in s
                        and "EXPECTED_REPOSITORY_STATE=DISCOVERY09_STAGE18_ACCEPTED_READY_STAGE19" in s)
    stage19_started = ("CURRENT_STAGE=19" in s
                       and "LAST_COMPLETED_STAGE=18" in s
                       and "CURRENT_KIND=PATCH09" in s
                       and "CURRENT_PATCH=PATCH09" in s
                       and "EXPECTED_REPOSITORY_STATE=PATCH09_STAGE19_PENDING_NATIVE" in s)
    stage19_accepted = ("CURRENT_STAGE=19" in s
                        and "LAST_COMPLETED_STAGE=19" in s
                        and "CURRENT_KIND=PATCH09" in s
                        and "CURRENT_PATCH=PATCH09" in s
                        and "EXPECTED_REPOSITORY_STATE=PATCH09_STAGE19_ACCEPTED_READY_STAGE20" in s)
    stage20_started = ("CURRENT_STAGE=20" in s
                       and "LAST_COMPLETED_STAGE=19" in s
                       and "CURRENT_KIND=DISCOVERY10" in s
                       and "CURRENT_PATCH=PATCH09" in s
                       and "EXPECTED_REPOSITORY_STATE=DISCOVERY10_STAGE20_PENDING_NATIVE" in s)
    stage20_accepted = ("CURRENT_STAGE=20" in s
                        and "LAST_COMPLETED_STAGE=20" in s
                        and "CURRENT_KIND=DISCOVERY10" in s
                        and "CURRENT_PATCH=PATCH09" in s
                        and "EXPECTED_REPOSITORY_STATE=DISCOVERY10_STAGE20_ACCEPTED_READY_STAGE21" in s)
    stage21_accepted = ("CURRENT_STAGE=21" in s
                        and "LAST_COMPLETED_STAGE=21" in s
                        and "CURRENT_KIND=PATCH10" in s
                        and "CURRENT_PATCH=PATCH10" in s
                        and "EXPECTED_REPOSITORY_STATE=PATCH10_STAGE21_ACCEPTED_SCOPE_CLOSED" in s)
    stage23_pending = ("CURRENT_STAGE=23" in s
                       and "LAST_COMPLETED_STAGE=22" in s
                       and "CURRENT_KIND=PATCH11" in s
                       and "CURRENT_PATCH=PATCH11" in s
                       and "EXPECTED_REPOSITORY_STATE=PATCH11_STAGE23_PENDING_NATIVE" in s)
    stage23_accepted = ("CURRENT_STAGE=23" in s
                        and "LAST_COMPLETED_STAGE=23" in s
                        and "CURRENT_KIND=PATCH11" in s
                        and "CURRENT_PATCH=PATCH11" in s
                        and "EXPECTED_REPOSITORY_STATE=PATCH11_STAGE23_ACCEPTED_READY_STAGE24" in s)
    stage24_pending = ("CURRENT_STAGE=24" in s
                       and "LAST_COMPLETED_STAGE=23" in s
                       and "CURRENT_KIND=DISCOVERY12" in s
                       and "CURRENT_PATCH=PATCH12" in s
                       and "EXPECTED_REPOSITORY_STATE=DISCOVERY12_STAGE24_PENDING_NATIVE" in s)
    stage24_accepted = ("CURRENT_STAGE=24" in s
                        and "LAST_COMPLETED_STAGE=24" in s
                        and "CURRENT_KIND=DISCOVERY12" in s
                        and "CURRENT_PATCH=PATCH12" in s
                        and "EXPECTED_REPOSITORY_STATE=DISCOVERY12_STAGE24_ACCEPTED_READY_STAGE25" in s)
    stage25_accepted = ("CURRENT_STAGE=25" in s
                        and "LAST_COMPLETED_STAGE=25" in s
                        and "CURRENT_KIND=PATCH12" in s
                        and "CURRENT_PATCH=PATCH12" in s
                        and "EXPECTED_REPOSITORY_STATE=PATCH12_STAGE25_ACCEPTED_READY_STAGE26" in s)
    return (stage04_accepted or stage05_started or stage05_accepted
            or stage06_started or stage06_accepted
            or stage07_started or stage07_accepted
            or stage08_started or stage08_accepted
            or stage09_started or stage09_accepted
            or stage10_started or stage10_accepted
            or stage11_started or stage11_accepted
            or stage12_started or stage12_accepted
            or stage13_started or stage13_accepted
            or stage14_started or stage14_accepted
            or stage15_started or stage15_accepted
            or stage16_started or stage16_accepted
            or stage18_started or stage18_accepted
            or stage19_started or stage19_accepted
            or stage20_started or stage20_accepted
            or stage21_accepted or stage23_pending or stage23_accepted
            or stage24_pending or stage24_accepted or stage25_accepted)

def verify_repo(repo:Path,sha:str):
    def git(*args):
        p=subprocess.run(["git","-C",str(repo),*args],capture_output=True,text=True,timeout=15)
        require(p.returncode==0,"Git object unavailable: "+" ".join(args[:2]))
        return p.stdout.strip()
    require(git("rev-parse","HEAD")==sha,"checkout is not exact SHA")
    for path,blob in (APPROVAL,PRIOR_QA,HISTORICAL):
        require(git("rev-parse","HEAD:"+path)==blob,"pinned audit/source blob changed: "+path)
    s=(repo/"DEVELOPMENT_STAGE.md").read_text(encoding="utf-8").splitlines()
    require(supported_stage_state(s),
            "Stage04 provenance or enumerated successor state invalid")
    if "CURRENT_STAGE=21" in s or "CURRENT_STAGE=23" in s or "CURRENT_STAGE=24" in s or "CURRENT_STAGE=25" in s:
        stage21_record=(repo/"audit/STAGE_21_PATCH10_IMPLEMENTATION_CANDIDATE_2026-12-10.md").read_text(encoding="utf-8")
        require("STAGE21_CLOSURE=ACCEPTED" in stage21_record.splitlines(),
                "Stage21 closure marker missing")
    if "CURRENT_STAGE=23" in s or "CURRENT_STAGE=24" in s or "CURRENT_STAGE=25" in s:
        stage22_record=(repo/"audit/STAGE_22_DISCOVERY11_ACCEPTANCE_2026-12-11.md").read_text(encoding="utf-8").splitlines()
        for pin in (
            "STAGE22_CLOSURE=ACCEPTED",
            "STAGE22_CI_HEAD=561f519ff079245f1f16f03fd39a96747a1d0658",
            "STAGE22_CI_RUN=48663590136",
            "STAGE22_CI_JOB=149570702046",
            "STAGE22_ARTIFACT_ID=16464552679",
            "STAGE22_ARTIFACT_SHA256=05c848acab73ab5a476ad33c2bd2f48836df6d2460278543e69da2633783dff3",
            "STAGE22_ARTIFACT_BYTES=1208367",
            "STAGE22_ZIP_CRC=11/11",
            "STAGE22_NATIVE=PASS",
            "STAGE22_DIFFERENTIAL=PASS",
            "STAGE22_STRICT_RED=CONFIRMED",
            "STAGE22_STRICT_RED_EXIT=101",
            "STAGE22_STRICT_RED_MARKER=DISCOVERY11_ORDER46_OVERWRITE",
            "STAGE22_COUNTS=D46:720,POST:8640,FINAL:720",
            "STAGE22_DIFF_VECTOR=720,720,720,720,717,720,719,720,719,719,719,718",
            "STAGE22_DIVERGENCE=718",
            "STAGE22_EQUAL=2",
        ):
            require(pin in stage22_record, "Stage22 acceptance pin missing: " + pin)
        if "LAST_COMPLETED_STAGE=23" in s or "CURRENT_STAGE=24" in s or "CURRENT_STAGE=25" in s:
            stage23_record=(repo/"audit/STAGE_23_PATCH11_ORDER46_LATCH_2026-12-11.md").read_text(encoding="utf-8").splitlines()
            require("STAGE23_CLOSURE=ACCEPTED" in stage23_record,
                    "Stage23 closure marker missing")
    if "CURRENT_STAGE=24" in s or "CURRENT_STAGE=25" in s:
        stage24_record=(repo/"audit/STAGE_24_DISCOVERY12_FIXED_NEXT_BOWL_2026-12-11.md").read_text(encoding="utf-8").splitlines()
        require("STAGE24_SCOPE=FIXED_ID_NEXT_BOWL" in stage24_record,
                "Stage24 scope marker missing")
        require("PATCH12_IMPLEMENTED=NO" in stage24_record,
                "Stage24 must not include PATCH12")
        if "LAST_COMPLETED_STAGE=23" in s:
            require("STAGE24_CLOSURE=NOT_CLAIMED" in stage24_record,
                    "Stage24 pending closure marker mismatch")
        elif "LAST_COMPLETED_STAGE=24" in s or "LAST_COMPLETED_STAGE=25" in s:
            require("STAGE24_CLOSURE=ACCEPTED" in stage24_record,
                    "Stage24 accepted closure marker mismatch")
        else:
            raise AssertionError("Stage24 predecessor state invalid")
    if "CURRENT_STAGE=25" in s:
        stage25_record=(repo/"audit/STAGE_25_PATCH12_LATCHED_NEXT_BOWL_2026-12-11.md").read_text(encoding="utf-8").splitlines()
        for pin in (
            "STAGE25_CLOSURE=ACCEPTED",
            "STAGE25_CI_HEAD=1bf6750d31fb27a04124e716ff6ce8b836fbb41e",
            "STAGE25_CI_RUN=48774373866",
            "STAGE25_CI_JOB=149946335123",
            "STAGE25_ARTIFACT_ID=16518465290",
            "STAGE25_ARTIFACT_BYTES=1635003",
            "STAGE25_ARTIFACT_SHA256=dbb000413dda040670e6a499dfc2b65f4e8f051cb43228409dbb3d4ea405bba5",
            "STAGE25_ZIP_CRC=29/29",
            "STAGE25_MANIFEST=28/28",
            "STAGE25_NATIVE=PASS",
            "STAGE25_DIFFERENTIAL=PASS",
            "STAGE25_MATRIX=ROWS720_QUERIES4320_CORRECTED3456_EQUAL864",
            "STAGE25_LIFECYCLE=PASS_CASES6_WITNESS5",
            "PRODUCTION_ENTRYPOINT=UNCHANGED",
        ):
            require(pin in stage25_record, "Stage25 qəbul sübutu çatışmır: " + pin)
    record=(repo/"audit/STAGE_04_RUST_FINAL_ACCEPTANCE_2026-11-22.md").read_text(encoding="utf-8")
    for pin in ("STAGE04_FINAL_DISPOSITION=ACCEPTED", "SOURCE_CI_SHA=fd0d125a2621c99fb9b356a845d40ebb91aa3e53",
                "STAGE04_CI_RUN=45069086364", "NAMES_LOCK_RUN=45069086363",
                "ARTIFACT_SHA256=117603bb1f57a8996cba087297cefbe70b0c811f6f646e90652ed24be0ffbbfe",
                "HISTORICAL_PRE_STAGE03_RUST_RED=NOT_PROVEN",
                "SUBSTITUTE=AUTHORIZED_2026_RECONSTRUCTED_NATIVE_RED_GREEN"):
        require(pin in record,"final acceptance record pin missing: "+pin)
    lib=(repo/"src/lib.rs").read_text(encoding="utf-8")
    require("BootstrapOnly" in lib, "Rust production bootstrap boundary absent")

class UnitTests(unittest.TestCase):
    def test_canonical_cases(self):
        a=[dict(index=i,offset=str(d),day=str(F+d),legacy=str(2*abs(d)),
                oracle=str(2*abs(d)+(d>=0)),patched=str(2*abs(d)+(d>=0)),
                candidate=str(2*abs(d)+(d>=0)),classification="RED" if d>=0 else "CONTROL",
                **{"pass":True}) for i,d in enumerate(offset_cases())]
        self.assertTrue(check_cases(a))
    def test_wrong_observed_fails(self):
        a=[dict(index=i,offset=str(d),day=str(F+d),legacy=str(2*abs(d)),
                oracle=str(2*abs(d)+(d>=0)),patched=str(2*abs(d)+(d>=0)),
                candidate=str(2*abs(d)+(d>=0)),classification="RED" if d>=0 else "CONTROL",
                **{"pass":True}) for i,d in enumerate(offset_cases())]
        a[3]["candidate"]="0"
        with self.assertRaises(GateError):check_cases(a)
    def test_truncated_cases_fail(self):
        with self.assertRaises(GateError):check_cases([])
    def test_only_full_sha(self):
        import tempfile
        with tempfile.TemporaryDirectory() as x:
            with self.assertRaisesRegex(GateError,"exact 40-char"):check_evidence(Path(x),"bad")
    def test_missing_evidence_fails_closed(self):
        import tempfile
        with tempfile.TemporaryDirectory() as x:
            with self.assertRaises(FileNotFoundError):check_evidence(Path(x),"0"*40)
    def test_stage07_pending_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=7", "LAST_COMPLETED_STAGE=6",
            "CURRENT_KIND=PATCH03", "CURRENT_PATCH=PATCH03",
            "EXPECTED_REPOSITORY_STATE=PATCH03_STAGE07_PENDING_NATIVE"]))
    def test_stage07_accepted_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=7", "LAST_COMPLETED_STAGE=7",
            "CURRENT_KIND=PATCH03", "CURRENT_PATCH=PATCH03",
            "EXPECTED_REPOSITORY_STATE=PATCH03_STAGE07_ACCEPTED_HOLD_NO_STAGE08"]))
    def test_stage08_pending_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=8", "LAST_COMPLETED_STAGE=7",
            "CURRENT_KIND=DISCOVERY04", "CURRENT_PATCH=PATCH03",
            "EXPECTED_REPOSITORY_STATE=DISCOVERY04_STAGE08_PENDING_NATIVE"]))
    def test_stage08_accepted_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=8", "LAST_COMPLETED_STAGE=8",
            "CURRENT_KIND=DISCOVERY04", "CURRENT_PATCH=PATCH03",
            "EXPECTED_REPOSITORY_STATE=DISCOVERY04_STAGE08_ACCEPTED_HOLD_NO_STAGE09"]))
    def test_stage09_pending_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=9", "LAST_COMPLETED_STAGE=8",
            "CURRENT_KIND=PATCH04", "CURRENT_PATCH=PATCH04",
            "EXPECTED_REPOSITORY_STATE=PATCH04_STAGE09_PENDING_NATIVE"]))
    def test_stage09_accepted_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=9", "LAST_COMPLETED_STAGE=9",
            "CURRENT_KIND=PATCH04", "CURRENT_PATCH=PATCH04",
            "EXPECTED_REPOSITORY_STATE=PATCH04_STAGE09_ACCEPTED_HOLD_NO_STAGE10"]))
    def test_stage10_pending_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=10", "LAST_COMPLETED_STAGE=9",
            "CURRENT_KIND=DISCOVERY05", "CURRENT_PATCH=PATCH04",
            "EXPECTED_REPOSITORY_STATE=DISCOVERY05_STAGE10_PENDING_NATIVE"]))
    def test_stage10_accepted_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=10", "LAST_COMPLETED_STAGE=10",
            "CURRENT_KIND=DISCOVERY05", "CURRENT_PATCH=PATCH04",
            "EXPECTED_REPOSITORY_STATE=DISCOVERY05_STAGE10_ACCEPTED_HOLD_NO_STAGE11"]))
    def test_stage11_pending_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=11", "LAST_COMPLETED_STAGE=10",
            "CURRENT_KIND=PATCH05", "CURRENT_PATCH=PATCH05",
            "EXPECTED_REPOSITORY_STATE=PATCH05_STAGE11_PENDING_NATIVE"]))
    def test_stage11_accepted_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=11", "LAST_COMPLETED_STAGE=11",
            "CURRENT_KIND=PATCH05", "CURRENT_PATCH=PATCH05",
            "EXPECTED_REPOSITORY_STATE=PATCH05_STAGE11_ACCEPTED_HOLD_NO_STAGE12"]))
    def test_stage11_inconsistent_state_fails_closed(self):
        for last, marker in (
            (10, "PATCH05_STAGE11_ACCEPTED_HOLD_NO_STAGE12"),
            (11, "PATCH05_STAGE11_PENDING_NATIVE"),
            (9, "PATCH05_STAGE11_PENDING_NATIVE"),
            (12, "PATCH05_STAGE11_ACCEPTED_HOLD_NO_STAGE12"),
        ):
            with self.subTest(last=last, marker=marker):
                self.assertFalse(supported_stage_state([
                    "CURRENT_STAGE=11", f"LAST_COMPLETED_STAGE={last}",
                    "CURRENT_KIND=PATCH05", "CURRENT_PATCH=PATCH05",
                    f"EXPECTED_REPOSITORY_STATE={marker}"]))
    def test_stage12_pending_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=12", "LAST_COMPLETED_STAGE=11",
            "CURRENT_KIND=DISCOVERY06", "CURRENT_PATCH=PATCH05",
            "EXPECTED_REPOSITORY_STATE=DISCOVERY06_STAGE12_PENDING_NATIVE"]))
    def test_stage12_accepted_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=12", "LAST_COMPLETED_STAGE=12",
            "CURRENT_KIND=DISCOVERY06", "CURRENT_PATCH=PATCH05",
            "EXPECTED_REPOSITORY_STATE=DISCOVERY06_STAGE12_ACCEPTED_HOLD_NO_STAGE13"]))
    def test_stage12_inconsistent_state_fails_closed(self):
        for last, kind, patch, marker in (
            (11, "DISCOVERY06", "PATCH05", "DISCOVERY06_STAGE12_ACCEPTED_HOLD_NO_STAGE13"),
            (12, "DISCOVERY06", "PATCH05", "DISCOVERY06_STAGE12_PENDING_NATIVE"),
            (10, "DISCOVERY06", "PATCH05", "DISCOVERY06_STAGE12_PENDING_NATIVE"),
            (13, "DISCOVERY06", "PATCH05", "DISCOVERY06_STAGE12_ACCEPTED_HOLD_NO_STAGE13"),
            (11, "PATCH05", "PATCH05", "DISCOVERY06_STAGE12_PENDING_NATIVE"),
            (12, "DISCOVERY06", "PATCH06", "DISCOVERY06_STAGE12_ACCEPTED_HOLD_NO_STAGE13"),
        ):
            with self.subTest(last=last, kind=kind, patch=patch, marker=marker):
                self.assertFalse(supported_stage_state([
                    "CURRENT_STAGE=12", f"LAST_COMPLETED_STAGE={last}",
                    f"CURRENT_KIND={kind}", f"CURRENT_PATCH={patch}",
                    f"EXPECTED_REPOSITORY_STATE={marker}"]))
    def test_stage13_pending_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=13", "LAST_COMPLETED_STAGE=12",
            "CURRENT_KIND=PATCH06", "CURRENT_PATCH=PATCH06",
            "EXPECTED_REPOSITORY_STATE=PATCH06_STAGE13_PENDING_NATIVE"]))
    def test_stage13_accepted_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=13", "LAST_COMPLETED_STAGE=13",
            "CURRENT_KIND=PATCH06", "CURRENT_PATCH=PATCH06",
            "EXPECTED_REPOSITORY_STATE=PATCH06_STAGE13_ACCEPTED_HOLD_NO_STAGE14"]))
    def test_stage13_inconsistent_state_fails_closed(self):
        for last, kind, patch, marker in (
            (12, "PATCH06", "PATCH06", "PATCH06_STAGE13_ACCEPTED_HOLD_NO_STAGE14"),
            (13, "PATCH06", "PATCH06", "PATCH06_STAGE13_PENDING_NATIVE"),
            (11, "PATCH06", "PATCH06", "PATCH06_STAGE13_PENDING_NATIVE"),
            (14, "PATCH06", "PATCH06", "PATCH06_STAGE13_ACCEPTED_HOLD_NO_STAGE14"),
            (12, "DISCOVERY06", "PATCH06", "PATCH06_STAGE13_PENDING_NATIVE"),
            (13, "PATCH06", "PATCH05", "PATCH06_STAGE13_ACCEPTED_HOLD_NO_STAGE14"),
        ):
            with self.subTest(last=last, kind=kind, patch=patch, marker=marker):
                self.assertFalse(supported_stage_state([
                    "CURRENT_STAGE=13", f"LAST_COMPLETED_STAGE={last}",
                    f"CURRENT_KIND={kind}", f"CURRENT_PATCH={patch}",
                    f"EXPECTED_REPOSITORY_STATE={marker}"]))
    def test_stage14_pending_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=14", "LAST_COMPLETED_STAGE=13",
            "CURRENT_KIND=DISCOVERY07", "CURRENT_PATCH=PATCH06",
            "EXPECTED_REPOSITORY_STATE=DISCOVERY07_STAGE14_PENDING_NATIVE"]))

    def test_stage14_accepted_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=14", "LAST_COMPLETED_STAGE=14",
            "CURRENT_KIND=DISCOVERY07", "CURRENT_PATCH=PATCH06",
            "EXPECTED_REPOSITORY_STATE=DISCOVERY07_STAGE14_ACCEPTED_HOLD_NO_STAGE15"]))

    def test_stage14_inconsistent_state_fails_closed(self):
        for stage, last, kind, patch, marker in (
            (14, 14, "DISCOVERY07", "PATCH06", "DISCOVERY07_STAGE14_PENDING_NATIVE"),
            (14, 13, "DISCOVERY07", "PATCH06", "DISCOVERY07_STAGE14_ACCEPTED_HOLD_NO_STAGE15"),
            (13, 13, "DISCOVERY07", "PATCH06", "DISCOVERY07_STAGE14_PENDING_NATIVE"),
            (15, 14, "DISCOVERY07", "PATCH06", "DISCOVERY07_STAGE14_ACCEPTED_HOLD_NO_STAGE15"),
            (14, 13, "PATCH06", "PATCH06", "DISCOVERY07_STAGE14_PENDING_NATIVE"),
            (14, 14, "DISCOVERY07", "PATCH05", "DISCOVERY07_STAGE14_ACCEPTED_HOLD_NO_STAGE15"),
        ):
            with self.subTest(stage=stage, last=last, kind=kind, patch=patch, marker=marker):
                self.assertFalse(supported_stage_state([
                    f"CURRENT_STAGE={stage}", f"LAST_COMPLETED_STAGE={last}",
                    f"CURRENT_KIND={kind}", f"CURRENT_PATCH={patch}",
                    f"EXPECTED_REPOSITORY_STATE={marker}"]))

    def test_stage15_pending_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=15", "LAST_COMPLETED_STAGE=14",
            "CURRENT_KIND=PATCH07", "CURRENT_PATCH=PATCH07",
            "EXPECTED_REPOSITORY_STATE=PATCH07_STAGE15_PENDING_NATIVE"]))

    def test_stage15_accepted_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=15", "LAST_COMPLETED_STAGE=15",
            "CURRENT_KIND=PATCH07", "CURRENT_PATCH=PATCH07",
            "EXPECTED_REPOSITORY_STATE=PATCH07_STAGE15_ACCEPTED_READY_STAGE16"]))

    def test_stage15_inconsistent_state_fails_closed(self):
        for stage, last, kind, patch, marker in (
            (15, 15, "PATCH07", "PATCH07", "PATCH07_STAGE15_PENDING_NATIVE"),
            (15, 14, "PATCH07", "PATCH07", "PATCH07_STAGE15_ACCEPTED_READY_STAGE16"),
            (14, 14, "PATCH07", "PATCH07", "PATCH07_STAGE15_PENDING_NATIVE"),
            (15, 14, "DISCOVERY07", "PATCH06", "PATCH07_STAGE15_PENDING_NATIVE"),
            (15, 15, "PATCH07", "PATCH06", "PATCH07_STAGE15_ACCEPTED_READY_STAGE16"),
            (16, 15, "PATCH07", "PATCH07", "PATCH07_STAGE15_ACCEPTED_READY_STAGE16"),
        ):
            with self.subTest(stage=stage, last=last, kind=kind, patch=patch, marker=marker):
                self.assertFalse(supported_stage_state([
                    f"CURRENT_STAGE={stage}", f"LAST_COMPLETED_STAGE={last}",
                    f"CURRENT_KIND={kind}", f"CURRENT_PATCH={patch}",
                    f"EXPECTED_REPOSITORY_STATE={marker}"]))

    def test_stage16_pending_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=16", "LAST_COMPLETED_STAGE=15",
            "CURRENT_KIND=PATCH08", "CURRENT_PATCH=PATCH08",
            "EXPECTED_REPOSITORY_STATE=PATCH08_STAGE16_PENDING_NATIVE"]))

    def test_stage16_accepted_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=16", "LAST_COMPLETED_STAGE=16",
            "CURRENT_KIND=PATCH08", "CURRENT_PATCH=PATCH08",
            "EXPECTED_REPOSITORY_STATE=PATCH08_STAGE16_ACCEPTED_READY_STAGE17"]))

    def test_stage16_inconsistent_state_fails_closed(self):
        for last, kind, patch, marker in (
            (15, "PATCH08", "PATCH08", "PATCH08_STAGE16_ACCEPTED_READY_STAGE17"),
            (16, "PATCH08", "PATCH08", "PATCH08_STAGE16_PENDING_NATIVE"),
            (14, "PATCH08", "PATCH08", "PATCH08_STAGE16_PENDING_NATIVE"),
            (15, "PATCH07", "PATCH07", "PATCH08_STAGE16_PENDING_NATIVE"),
            (16, "PATCH08", "PATCH07", "PATCH08_STAGE16_ACCEPTED_READY_STAGE17"),
            (17, "PATCH08", "PATCH08", "PATCH08_STAGE16_ACCEPTED_READY_STAGE17"),
        ):
            with self.subTest(last=last, kind=kind, patch=patch, marker=marker):
                self.assertFalse(supported_stage_state([
                    "CURRENT_STAGE=16", f"LAST_COMPLETED_STAGE={last}",
                    f"CURRENT_KIND={kind}", f"CURRENT_PATCH={patch}",
                    f"EXPECTED_REPOSITORY_STATE={marker}"]))

    def test_stage18_pending_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=18", "LAST_COMPLETED_STAGE=17",
            "CURRENT_KIND=DISCOVERY09", "CURRENT_PATCH=PATCH08",
            "EXPECTED_REPOSITORY_STATE=DISCOVERY09_STAGE18_PENDING_NATIVE"]))

    def test_stage18_accepted_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=18", "LAST_COMPLETED_STAGE=18",
            "CURRENT_KIND=DISCOVERY09", "CURRENT_PATCH=PATCH08",
            "EXPECTED_REPOSITORY_STATE=DISCOVERY09_STAGE18_ACCEPTED_READY_STAGE19"]))

    def test_stage18_inconsistent_state_fails_closed(self):
        for last, kind, patch, marker in (
            (16, "DISCOVERY09", "PATCH08", "DISCOVERY09_STAGE18_PENDING_NATIVE"),
            (17, "DISCOVERY09", "PATCH08", "DISCOVERY09_STAGE18_ACCEPTED_READY_STAGE19"),
            (17, "DISCOVERY09", "PATCH07", "DISCOVERY09_STAGE18_PENDING_NATIVE"),
            (17, "PATCH08", "PATCH08", "DISCOVERY09_STAGE18_PENDING_NATIVE"),
            (18, "DISCOVERY09", "PATCH08", "DISCOVERY09_STAGE18_PENDING_NATIVE"),
        ):
            with self.subTest(last=last, kind=kind, patch=patch, marker=marker):
                self.assertFalse(supported_stage_state([
                    "CURRENT_STAGE=18", f"LAST_COMPLETED_STAGE={last}",
                    f"CURRENT_KIND={kind}", f"CURRENT_PATCH={patch}",
                    f"EXPECTED_REPOSITORY_STATE={marker}"]))
    def test_stage19_pending_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=19", "LAST_COMPLETED_STAGE=18",
            "CURRENT_KIND=PATCH09", "CURRENT_PATCH=PATCH09",
            "EXPECTED_REPOSITORY_STATE=PATCH09_STAGE19_PENDING_NATIVE"]))

    def test_stage19_accepted_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=19", "LAST_COMPLETED_STAGE=19",
            "CURRENT_KIND=PATCH09", "CURRENT_PATCH=PATCH09",
            "EXPECTED_REPOSITORY_STATE=PATCH09_STAGE19_ACCEPTED_READY_STAGE20"]))

    def test_stage19_inconsistent_state_fails_closed(self):
        for last, kind, patch, marker in (
            (17, "PATCH09", "PATCH09", "PATCH09_STAGE19_PENDING_NATIVE"),
            (18, "PATCH09", "PATCH09", "PATCH09_STAGE19_ACCEPTED_READY_STAGE20"),
            (19, "PATCH09", "PATCH09", "PATCH09_STAGE19_PENDING_NATIVE"),
            (20, "PATCH09", "PATCH09", "PATCH09_STAGE19_ACCEPTED_READY_STAGE20"),
            (18, "DISCOVERY09", "PATCH09", "PATCH09_STAGE19_PENDING_NATIVE"),
            (19, "PATCH09", "PATCH08", "PATCH09_STAGE19_ACCEPTED_READY_STAGE20"),
        ):
            with self.subTest(last=last, kind=kind, patch=patch, marker=marker):
                self.assertFalse(supported_stage_state([
                    "CURRENT_STAGE=19", f"LAST_COMPLETED_STAGE={last}",
                    f"CURRENT_KIND={kind}", f"CURRENT_PATCH={patch}",
                    f"EXPECTED_REPOSITORY_STATE={marker}"]))

    def test_stage20_pending_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=20", "LAST_COMPLETED_STAGE=19",
            "CURRENT_KIND=DISCOVERY10", "CURRENT_PATCH=PATCH09",
            "EXPECTED_REPOSITORY_STATE=DISCOVERY10_STAGE20_PENDING_NATIVE"]))

    def test_stage20_accepted_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=20", "LAST_COMPLETED_STAGE=20",
            "CURRENT_KIND=DISCOVERY10", "CURRENT_PATCH=PATCH09",
            "EXPECTED_REPOSITORY_STATE=DISCOVERY10_STAGE20_ACCEPTED_READY_STAGE21"]))

    def test_stage20_inconsistent_state_fails_closed(self):
        for last, kind, patch, marker in (
            (18, "DISCOVERY10", "PATCH09", "DISCOVERY10_STAGE20_PENDING_NATIVE"),
            (19, "DISCOVERY10", "PATCH09", "DISCOVERY10_STAGE20_ACCEPTED_READY_STAGE21"),
            (20, "DISCOVERY10", "PATCH09", "DISCOVERY10_STAGE20_PENDING_NATIVE"),
            (21, "DISCOVERY10", "PATCH09", "DISCOVERY10_STAGE20_ACCEPTED_READY_STAGE21"),
            (19, "PATCH09", "PATCH09", "DISCOVERY10_STAGE20_PENDING_NATIVE"),
            (20, "DISCOVERY10", "PATCH10", "DISCOVERY10_STAGE20_ACCEPTED_READY_STAGE21"),
        ):
            with self.subTest(last=last, kind=kind, patch=patch, marker=marker):
                self.assertFalse(supported_stage_state([
                    "CURRENT_STAGE=20", f"LAST_COMPLETED_STAGE={last}",
                    f"CURRENT_KIND={kind}", f"CURRENT_PATCH={patch}",
                    f"EXPECTED_REPOSITORY_STATE={marker}"]))

    def test_stage21_accepted_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=21", "LAST_COMPLETED_STAGE=21",
            "CURRENT_KIND=PATCH10", "CURRENT_PATCH=PATCH10",
            "EXPECTED_REPOSITORY_STATE=PATCH10_STAGE21_ACCEPTED_SCOPE_CLOSED"]))

    def test_stage21_inconsistent_state_fails_closed(self):
        for last, kind, patch, marker in (
            (20, "PATCH10", "PATCH10", "PATCH10_STAGE21_ACCEPTED_SCOPE_CLOSED"),
            (21, "PATCH10", "PATCH10", "PATCH10_STAGE21_PENDING_NATIVE"),
            (22, "PATCH10", "PATCH10", "PATCH10_STAGE21_ACCEPTED_SCOPE_CLOSED"),
            (21, "DISCOVERY10", "PATCH09", "PATCH10_STAGE21_ACCEPTED_SCOPE_CLOSED"),
            (21, "PATCH10", "PATCH09", "PATCH10_STAGE21_ACCEPTED_SCOPE_CLOSED"),
        ):
            with self.subTest(last=last, kind=kind, patch=patch, marker=marker):
                self.assertFalse(supported_stage_state([
                    "CURRENT_STAGE=21", f"LAST_COMPLETED_STAGE={last}",
                    f"CURRENT_KIND={kind}", f"CURRENT_PATCH={patch}",
                    f"EXPECTED_REPOSITORY_STATE={marker}"]))

    def test_stage23_pending_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=23", "LAST_COMPLETED_STAGE=22",
            "CURRENT_KIND=PATCH11", "CURRENT_PATCH=PATCH11",
            "EXPECTED_REPOSITORY_STATE=PATCH11_STAGE23_PENDING_NATIVE"]))

    def test_stage23_accepted_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=23", "LAST_COMPLETED_STAGE=23",
            "CURRENT_KIND=PATCH11", "CURRENT_PATCH=PATCH11",
            "EXPECTED_REPOSITORY_STATE=PATCH11_STAGE23_ACCEPTED_READY_STAGE24"]))

    def test_stage23_inconsistent_state_fails_closed(self):
        for last, kind, patch, marker in (
            (21, "PATCH11", "PATCH11", "PATCH11_STAGE23_PENDING_NATIVE"),
            (22, "PATCH11", "PATCH11", "PATCH11_STAGE23_ACCEPTED_READY_STAGE24"),
            (23, "PATCH11", "PATCH11", "PATCH11_STAGE23_PENDING_NATIVE"),
            (23, "PATCH10", "PATCH10", "PATCH11_STAGE23_ACCEPTED_READY_STAGE24"),
            (23, "PATCH11", "PATCH10", "PATCH11_STAGE23_ACCEPTED_READY_STAGE24"),
            (24, "PATCH11", "PATCH11", "PATCH11_STAGE23_ACCEPTED_READY_STAGE24"),
        ):
            with self.subTest(last=last, kind=kind, patch=patch, marker=marker):
                self.assertFalse(supported_stage_state([
                    "CURRENT_STAGE=23", f"LAST_COMPLETED_STAGE={last}",
                    f"CURRENT_KIND={kind}", f"CURRENT_PATCH={patch}",
                    f"EXPECTED_REPOSITORY_STATE={marker}"]))

    def test_stage24_pending_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=24", "LAST_COMPLETED_STAGE=23",
            "CURRENT_KIND=DISCOVERY12", "CURRENT_PATCH=PATCH12",
            "EXPECTED_REPOSITORY_STATE=DISCOVERY12_STAGE24_PENDING_NATIVE"]))

    def test_stage24_accepted_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=24", "LAST_COMPLETED_STAGE=24",
            "CURRENT_KIND=DISCOVERY12", "CURRENT_PATCH=PATCH12",
            "EXPECTED_REPOSITORY_STATE=DISCOVERY12_STAGE24_ACCEPTED_READY_STAGE25"]))

    def test_stage24_inconsistent_state_fails_closed(self):
        for last, kind, patch, marker in (
            (22, "DISCOVERY12", "PATCH12", "DISCOVERY12_STAGE24_PENDING_NATIVE"),
            (23, "DISCOVERY12", "PATCH12", "DISCOVERY12_STAGE24_ACCEPTED_READY_STAGE25"),
            (24, "DISCOVERY12", "PATCH12", "DISCOVERY12_STAGE24_PENDING_NATIVE"),
            (24, "PATCH11", "PATCH11", "DISCOVERY12_STAGE24_ACCEPTED_READY_STAGE25"),
            (24, "DISCOVERY12", "PATCH11", "DISCOVERY12_STAGE24_ACCEPTED_READY_STAGE25"),
            (25, "DISCOVERY12", "PATCH12", "DISCOVERY12_STAGE24_ACCEPTED_READY_STAGE25"),
        ):
            with self.subTest(last=last, kind=kind, patch=patch, marker=marker):
                self.assertFalse(supported_stage_state([
                    "CURRENT_STAGE=24", f"LAST_COMPLETED_STAGE={last}",
                    f"CURRENT_KIND={kind}", f"CURRENT_PATCH={patch}",
                    f"EXPECTED_REPOSITORY_STATE={marker}"]))

    def test_stage25_accepted_is_supported_successor(self):
        self.assertTrue(supported_stage_state([
            "CURRENT_STAGE=25", "LAST_COMPLETED_STAGE=25",
            "CURRENT_KIND=PATCH12", "CURRENT_PATCH=PATCH12",
            "EXPECTED_REPOSITORY_STATE=PATCH12_STAGE25_ACCEPTED_READY_STAGE26"]))

    def test_stage25_inconsistent_state_fails_closed(self):
        for last, kind, patch, marker in (
            (24, "PATCH12", "PATCH12", "PATCH12_STAGE25_ACCEPTED_READY_STAGE26"),
            (25, "DISCOVERY12", "PATCH12", "PATCH12_STAGE25_ACCEPTED_READY_STAGE26"),
            (25, "PATCH12", "PATCH11", "PATCH12_STAGE25_ACCEPTED_READY_STAGE26"),
            (25, "PATCH12", "PATCH12", "PATCH12_STAGE25_PENDING_NATIVE"),
            (26, "PATCH12", "PATCH12", "PATCH12_STAGE25_ACCEPTED_READY_STAGE26"),
        ):
            with self.subTest(last=last, kind=kind, patch=patch, marker=marker):
                self.assertFalse(supported_stage_state([
                    "CURRENT_STAGE=25", f"LAST_COMPLETED_STAGE={last}",
                    f"CURRENT_KIND={kind}", f"CURRENT_PATCH={patch}",
                    f"EXPECTED_REPOSITORY_STATE={marker}"]))

    def test_unknown_successor_state_fails_closed(self):
        self.assertFalse(supported_stage_state([
            "CURRENT_STAGE=11", "LAST_COMPLETED_STAGE=10",
            "CURRENT_KIND=UNKNOWN", "CURRENT_PATCH=UNKNOWN",
            "EXPECTED_REPOSITORY_STATE=UNRECOGNIZED"]))

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--self-test",action="store_true")
    p.add_argument("--repo",type=Path,default=Path("."))
    p.add_argument("--evidence",type=Path,default=Path("evidence"))
    p.add_argument("--branch-head")
    a=p.parse_args()
    if a.self_test:
        suite=unittest.defaultTestLoader.loadTestsFromTestCase(UnitTests)
        result=unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1
    try:
        require(bool(a.branch_head), "missing --branch-head")
        verify_repo(a.repo,a.branch_head)
        result=check_evidence(a.evidence,a.branch_head)
        result["project_id"]=PROJECT
        result["verified_checkout_sha"]=a.branch_head
        print(json.dumps(result,sort_keys=True))
        return 0
    except (GateError,OSError,ValueError,subprocess.TimeoutExpired) as exc:
        print(json.dumps({"project_id":PROJECT,"closure_candidate":False,
                          "stage04_closure":"NOT_CLAIMED","reason":str(exc)},sort_keys=True))
        return 2

if __name__=="__main__":
    sys.exit(main())
