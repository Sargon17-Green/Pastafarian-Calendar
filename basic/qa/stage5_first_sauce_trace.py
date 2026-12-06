#!/usr/bin/env python3
"""One cold first-Sauce diagnostic with calibrated external monotonic observer, instrumenting a temporary copy only.

Diagnostic only. No acceptance of Stage 5 or production calendar, and no source
changes: diagnostic Basic functions exist only in a fresh temporary LO profile.
"""
import argparse
import csv
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import threading
import time
import traceback

import stage3_native_ci as office
import stage5_calendar_semantic_ci as s5

# Diagnostic phase order scales one exact-source recurrence clone in an owned
# temporary Basic profile. No production source file or stage acceptance changes.
PHASES = [("cold_first_sauce", "S5TraceSauceOnce", 240)]
PROBE = "Public Function S5TraceClockCalibration() As String\n Oracle.S5TraceLog \"CLOCK_0\", \"0\"\n Wait 300\n Oracle.S5TraceLog \"CLOCK_1\", \"300\"\n Wait 600\n Oracle.S5TraceLog \"CLOCK_2\", \"600\"\n S5TraceClockCalibration = \"CLOCK_OK\"\nEnd Function\nPublic Function S5TraceSauceOnce() As String\n Dim v As Variant\n If Not Oracle.S5TraceCold() Then\n  S5TraceSauceOnce = \"NOT_COLD\"\n  Exit Function\n End If\n v = OracleSauce(\"-15055671\", \"-15055672\")\n S5TraceSauceOnce = \"SAUCE_RETURNED\"\nEnd Function\n"
HELPERS = "\nPublic Sub S5TraceLog(ByVal evt As String, ByVal detail As String)\n    Dim fh As Integer\n    fh = FreeFile\n    Open \"__TRACE_PATH__\" For Append As #fh\n    Print #fh, evt & Chr(9) & detail\n    Close #fh\nEnd Sub\nPublic Function S5TraceCold() As Boolean\n    S5TraceCold = (Not gateReady And Not oracleStoneReady)\n    If S5TraceCold Then\n        S5TraceLog \"COLD_CACHE\", \"gate=false;stone=false\"\n    Else\n        S5TraceLog \"NOT_COLD\", \"refused\"\n    End If\nEnd Function\n"
POINTS = [
    ("    counts = OracleWorkCounts(calculationDay, targetDay)\n    stones = OracleGetStoneTable()", "    S5TraceLog \"SAUCE_ENTER\", targetDay\n    counts = OracleWorkCounts(calculationDay, targetDay)\n    S5TraceLog \"STONES_ENTER\", targetDay\n    stones = OracleGetStoneTable()\n    S5TraceLog \"STONES_EXIT\", targetDay"),
    ("    hidden = OracleBuildHidden(counts, stones)\n    visible = OracleBuildVisible(counts, stones, hidden)", "    S5TraceLog \"HIDDEN_ENTER\", targetDay\n    hidden = OracleBuildHidden(counts, stones)\n    S5TraceLog \"HIDDEN_EXIT\", targetDay\n    S5TraceLog \"VISIBLE_ENTER\", targetDay\n    visible = OracleBuildVisible(counts, stones, hidden)\n    S5TraceLog \"VISIBLE_EXIT\", targetDay"),
    ("    bowls = OracleInitialBowls(counts)\n    afterDrops = OracleApplyDropsToBowls(bowls, visible, stones)\n    result(0) = OraclePostStir12(afterDrops(0))", "    S5TraceLog \"BOWLS_ENTER\", targetDay\n    bowls = OracleInitialBowls(counts)\n    S5TraceLog \"BOWLS_EXIT\", targetDay\n    S5TraceLog \"DROPS_ENTER\", targetDay\n    afterDrops = OracleApplyDropsToBowls(bowls, visible, stones)\n    S5TraceLog \"DROPS_EXIT\", targetDay\n    S5TraceLog \"STIR_ENTER\", targetDay\n    result(0) = OraclePostStir12(afterDrops(0))\n    S5TraceLog \"STIR_EXIT\", targetDay"),
    ("    OracleSauce = result\nEnd Function", "    OracleSauce = result\n    S5TraceLog \"SAUCE_EXIT\", targetDay\nEnd Function"),
    ("    If Not oracleStoneReady Then\n        oracleStoneTable = OracleBuildStones()\n        oracleStoneReady = True\n    End If", "    If Not oracleStoneReady Then\n        S5TraceLog \"CACHE_MISS\", \"stones\"\n        oracleStoneTable = OracleBuildStones()\n        oracleStoneReady = True\n    Else\n        S5TraceLog \"CACHE_HIT\", \"stones\"\n    End If"),
    ("    For i = 1 To 46\n        drop = CStr(visible(i))", "    For i = 1 To 46\n        S5TraceLog \"DROP_ROW_ENTER\", Trim(Str(i))\n        drop = CStr(visible(i))"),
    ("        If i = 46 Then order46 = order\n    Next i", "        If i = 46 Then order46 = order\n        S5TraceLog \"DROP_ROW_EXIT\", Trim(Str(i))\n    Next i"),
]

def inject_owned(profile_target, out):
    marker = "]]></script:module>"
    tests = profile_target / "Standard" / "Tests.xba"
    source = tests.read_text(encoding="utf-8")
    if source.count(marker) != 1 or "S5TraceSauceOnce" in source:
        raise AssertionError("PROBE_INJECTION_REFUSED")
    injected_tests = source.replace(marker, PROBE + marker, 1)
    if injected_tests.replace(PROBE + marker, marker, 1) != source:
        raise AssertionError("TEST_REVERSE_DIFF_FAIL")
    tests.write_text(injected_tests, encoding="utf-8")
    path = profile_target / "Standard" / "Oracle.xba"
    original = path.read_text(encoding="utf-8")
    instrumented = original
    for before, after in POINTS:
        if instrumented.count(before) != 1:
            raise AssertionError("TRACE_ANCHOR_REFUSED")
        instrumented = instrumented.replace(before, after, 1)
    trace_path = str((out / "native-events.tsv").resolve())
    if any(c in trace_path for c in ('"', '\\n', '\\r')):
        raise AssertionError("UNSAFE_TRACE_PATH")
    helpers = HELPERS.replace("__TRACE_PATH__", trace_path)
    if instrumented.count(marker) != 1:
        raise AssertionError("TRACE_MODULE_REFUSED")
    instrumented = instrumented.replace(marker, helpers + marker, 1)
    recovered = instrumented.replace(helpers + marker, marker, 1)
    for before, after in reversed(POINTS):
        if recovered.count(after) != 1:
            raise AssertionError("TRACE_REVERSE_REFUSED")
        recovered = recovered.replace(after, before, 1)
    if recovered != original:
        raise AssertionError("TRACE_REVERSE_DIFF_FAIL")
    path.write_text(instrumented, encoding="utf-8")
    (out / "injection.json").write_text(json.dumps({
        "original_blob": s5.sha(original.encode("utf-8")),
        "instrumented_blob": s5.sha(instrumented.encode("utf-8")),
        "reverse_diff_exact": True, "anchors": len(POINTS),
        "probe": "OracleSauce(-15055671,-15055672)", "profile_only": True,
        "tests_original_blob": s5.sha(source.encode("utf-8")),
        "tests_instrumented_blob": s5.sha(injected_tests.encode("utf-8")), "tests_reverse_diff_exact": True
    }, indent=2)+"\n", encoding="utf-8")


class Observer:
    """External monotonic time of line visibility, not exact instruction time."""
    def __init__(self,path):
        self.path=path
        self.records=[]
        self.previous=time.monotonic_ns()
        self.stop=threading.Event()
        self.lock=threading.Lock()
        self.error=None
        self.thread=threading.Thread(target=self.loop,daemon=True)
    def poll(self):
        with self.lock:
            before=time.monotonic_ns()
            raw=self.path.read_bytes() if self.path.exists() else b""
            after=time.monotonic_ns()
            assert len(raw)<=65536, "TRACE_CAP"
            lines=[x.rstrip(b"\r\n").decode("utf-8") for x in raw.splitlines(keepends=True) if x.endswith(b"\n")]
            assert lines[:len(self.records)]==[x["raw"] for x in self.records],"TRACE_REWRITE"
            added=lines[len(self.records):]
            for line in added:
                self.records.append({"seq":len(self.records)+1,"raw":line,"lower_ns":self.previous,
                                     "upper_ns":after,"poll_batch_size":len(added)})
            self.previous=before
    def loop(self):
        try:
            while not self.stop.is_set():
                self.poll()
                self.stop.wait(0.005)
        except Exception as e:
            self.error=repr(e)
    def snapshot(self):
        self.poll()
        assert self.error is None,self.error
        with self.lock:
            return list(self.records)
    def finish(self):
        self.stop.set()
        self.thread.join(2)
        assert not self.thread.is_alive(),"OBSERVER_STALLED"
        return self.snapshot()

def calibrate(records):
    assert [r["raw"] for r in records]==["CLOCK_0\t0","CLOCK_1\t300","CLOCK_2\t600"],"CLOCK_MARKERS"
    assert all(r["poll_batch_size"]==1 and r["upper_ns"]-r["lower_ns"]<=100_000_000 for r in records),"CLOCK_UNCERTAINTY"
    intervals=[]
    for a,b,expected in zip(records,records[1:],(300,600)):
        lo=(b["lower_ns"]-a["upper_ns"])/1e6
        hi=(b["upper_ns"]-a["lower_ns"])/1e6
        assert lo>=expected-100 and hi<=expected+250,"CLOCK_CALIBRATION_DRIFT"
        intervals.append({"expected_ms":expected,"lower_ms":lo,"upper_ms":hi})
    return {"clock":"Python time.monotonic_ns","resolution_s":time.get_clock_info("monotonic").resolution,
            "intervals":intervals,"passed":True,"scope":"flushed-line visibility bounds, not exact instruction timestamps"}


def run(basic, out):
    out.mkdir(parents=True, exist_ok=True)
    progress_path = out / "progress.log"
    rows = []
    errors = []
    outcome = "DIAGNOSTIC_INCOMPLETE"
    source_locked = False
    observer = None
    calibration = None
    observed = []
    def log(msg):
        line = "%.3f\t%s\n" % (time.time(), msg)
        with progress_path.open("a", encoding="utf-8") as f:
            f.write(line)
            f.flush()
            os.fsync(f.fileno())
        print("[STAGE5-DIAG] " + msg, flush=True)
    log("DIAG_START")
    try:
        s5.preflight(basic)
        source_locked = True
        log("PREFLIGHT_LOCKS_PASS")
        with tempfile.TemporaryDirectory(prefix="pc-punjabi-gate-diagnostic-") as root:
            profile = Path(root) / "isolated-lo-profile"
            log("PROFILE_INIT_START")
            proc, context = s5.managed_office_session(office, profile, out / "lo-startup.log")
            s5.close_managed_office(office, proc, context)
            target = profile / "user" / "basic"
            if target.exists():
                shutil.rmtree(target)  # New, exclusively owned profile only.
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(basic, target)
            inject_owned(target, out)
            log("TEMPORARY_PROBE_REGISTERED")
            proc, context = s5.managed_office_session(office, profile, out / "lo-startup.log")
            tainted = False
            try:
                factory = context.ServiceManager.createInstanceWithContext(
                    "com.sun.star.script.provider.MasterScriptProviderFactory", context
                )
                provider = factory.createScriptProvider("")
                observer=Observer(out/"native-events.tsv")
                observer.thread.start()
                expired_clock=threading.Event()
                def clock_watchdog():
                    expired_clock.set()
                    s5.kill_owned_office_group(proc)
                clock_timer=threading.Timer(15,clock_watchdog)
                clock_timer.daemon=True
                clock_timer.start()
                try:
                    clock_script=provider.getScript("vnd.sun.star.script:Standard.Tests.S5TraceClockCalibration?language=Basic&location=application")
                    clock_value=clock_script.invoke((),(),())[0]
                finally:
                    clock_timer.cancel()
                    if expired_clock.is_set():
                        tainted=True
                assert not expired_clock.is_set() and clock_value=="CLOCK_OK","CLOCK_PREFLIGHT_FAILED"
                calibration=calibrate(observer.snapshot())
                (out/"clock-calibration.json").write_text(json.dumps(calibration,indent=2)+"\n")
                log("CLOCK_CALIBRATION_PASS")
                for phase, function, timeout in PHASES:
                    log("PHASE_START %s timeout_s=%d" % (phase, timeout))
                    finished = threading.Event()
                    expired = threading.Event()
                    def watchdog():
                        if finished.is_set():
                            return
                        expired.set()
                        log("WATCHDOG_KILL_GROUP " + phase)
                        s5.kill_owned_office_group(proc)
                    timer = threading.Timer(timeout, watchdog)
                    timer.daemon = True
                    timer.start()
                    value, call_error = None, None
                    start = time.monotonic()
                    try:
                        script = provider.getScript(
                            "vnd.sun.star.script:Standard.Tests.%s?language=Basic&location=application" % function
                        )
                        value = script.invoke((), (), ())[0]
                    except Exception as exc:
                        call_error = exc
                    finally:
                        finished.set()
                        timer.cancel()
                    seconds = round(time.monotonic() - start, 3)
                    if expired.is_set():
                        tainted = True
                        rows.append([phase, function, timeout, seconds, "TIMEOUT", ""])
                        log("PHASE_TIMEOUT %s elapsed_s=%.3f" % (phase, seconds))
                        outcome = "DIAGNOSTIC_TIMEOUT_CAPTURED"
                        break
                    if call_error is not None:
                        rows.append([phase, function, timeout, seconds, "ERROR", type(call_error).__name__])
                        errors.append("%s: %r" % (phase, call_error))
                        log("PHASE_ERROR %s %s" % (phase, type(call_error).__name__))
                        outcome = "DIAGNOSTIC_NATIVE_ERROR_CAPTURED"
                        break
                    if value != "SAUCE_RETURNED":
                        rows.append([phase, function, timeout, seconds, "NONSTRING", repr(value)])
                        errors.append("%s: non-string UNO return" % phase)
                        outcome = "DIAGNOSTIC_NATIVE_ERROR_CAPTURED"
                        break
                    rows.append([phase, function, timeout, seconds, "RETURNED", value])
                    log("PHASE_RETURNED %s elapsed_s=%.3f" % (phase, seconds))
                else:
                    outcome = "DIAGNOSTIC_ALL_PHASES_RETURNED"
            finally:
                try:
                    if observer is not None:
                        observed=observer.finish()
                finally:
                    s5.close_managed_office(office, proc, context, tainted=tainted)
    except Exception as exc:
        outcome = "DIAGNOSTIC_INFRASTRUCTURE_FAILED"
        errors.append("%s: %s" % (type(exc).__name__, exc))
        (out / "error.txt").write_text(traceback.format_exc(), encoding="utf-8")
        log("DIAG_EXCEPTION %s" % type(exc).__name__)
    finally:
        with (out / "timings.tsv").open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(("phase", "function", "timeout_s", "elapsed_s", "outcome", "returned_value"))
            w.writerows(rows)
        trace = out / "native-events.tsv"
        events = [line.split("\t") for line in trace.read_text(encoding="utf-8").splitlines()] if trace.is_file() else []
        names = [row[0] for row in events if len(row) == 2]
        (out/"monotonic-events.json").write_text(json.dumps(observed,indent=2)+"\n")
        trace_exact = bool(events) and [x["raw"] for x in observed]==["\t".join(x) for x in events]
        phase_names=names[3:]
        expected_names=["COLD_CACHE","SAUCE_ENTER","STONES_ENTER","CACHE_MISS","STONES_EXIT",
                        "HIDDEN_ENTER","HIDDEN_EXIT","VISIBLE_ENTER","VISIBLE_EXIT",
                        "BOWLS_ENTER","BOWLS_EXIT","DROPS_ENTER"]
        for i in range(1,47):
            expected_names+=["DROP_ROW_ENTER","DROP_ROW_EXIT"]
        expected_names+=["DROPS_EXIT","STIR_ENTER","STIR_EXIT","SAUCE_EXIT"]
        prefix_ok=phase_names==expected_names[:len(phase_names)]
        drop_events=[tuple(row) for row in events if len(row)==2 and row[0].startswith("DROP_ROW_")]
        expected_drops=[(kind,str(i)) for i in range(1,47) for kind in ("DROP_ROW_ENTER","DROP_ROW_EXIT")]
        prefix_ok=prefix_ok and drop_events==expected_drops[:len(drop_events)]
        prefix_ok=prefix_ok and all(row[1]=="-15055672" for row in events if len(row)==2 and row[0] in ("SAUCE_ENTER","SAUCE_EXIT"))
        if not (calibration and trace_exact and prefix_ok and names.count("SAUCE_ENTER")==1):
            outcome="DIAGNOSTIC_INFRASTRUCTURE_FAILED"
        if outcome=="DIAGNOSTIC_ALL_PHASES_RETURNED" and phase_names!=expected_names:
            outcome="DIAGNOSTIC_INFRASTRUCTURE_FAILED"
        uncertainty_ok=all(x["upper_ns"]-x["lower_ns"]<=100_000_000 for x in observed)
        intervals=[]
        opened={}
        for x in observed[3:]:
            event,detail=x["raw"].split("\t",1)
            key=(event[:-6],detail) if event.endswith("_ENTER") else (event[:-5],detail)
            if event.endswith("_ENTER"):
                opened[key]=x
            elif event.endswith("_EXIT") and key in opened:
                a=opened.pop(key)
                intervals.append({"phase":key[0],"detail":detail,
                                  "lower_ms":max(0,(x["lower_ns"]-a["upper_ns"])/1e6),
                                  "upper_ms":(x["upper_ns"]-a["lower_ns"])/1e6,
                                  "coalesced":a["poll_batch_size"]>1 or x["poll_batch_size"]>1})
        (out/"phase-intervals.json").write_text(json.dumps(intervals,indent=2)+"\n")
        report = {
            "scope": "QA_NATIVE_DIAGNOSTIC_ONLY_NOT_STAGE5_ACCEPTANCE",
            "project": "PC-BRANCH-BASIC-PUNJABI",
            "source_stage3_lock": "74aa087b81094f34eab9a0e04e395cc693dd83b1",
            "candidate_commit": os.getenv("GITHUB_SHA", "LOCAL"),
            "full_production_calendar": "NOT_IMPLEMENTED",
            "complete_stage5_probes": 0,
            "targeted_gate_probes": 0,
            "targeted_sauce_probes": 1 if rows else 0,
            "clock_calibrated": bool(calibration), "trace_exact": trace_exact,
            "trace_prefix_valid": prefix_ok, "visibility_uncertainty_le_100ms": uncertainty_ok,
            "drop_rows_completed": names.count("DROP_ROW_EXIT"),
            "trace_events": len(events),
            "sauce_enter": names.count("SAUCE_ENTER"),
            "sauce_exit": names.count("SAUCE_EXIT"),
            "last_event": names[-1] if names else None,
            "cold_cache": phase_names[:2] == ["COLD_CACHE", "SAUCE_ENTER"],
            "full_suite_run": False,
            "outcome": outcome,
            "phases_attempted": len(rows),
            "phases_total": len(PHASES),
            "errors": errors,
            "phase_results": [dict(zip(("phase", "function", "timeout_s", "elapsed_s", "outcome", "returned_value"), r)) for r in rows],
        }
        (out / "diagnostic.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (out / "source_metadata.json").write_text(json.dumps({
            "locks": s5.LOCKS,
            "source_sha_locked": source_locked,
            "source_stage3_lock": report["source_stage3_lock"],
            "candidate_commit": report["candidate_commit"],
            "profile": "temporary_isolated_owned_posix_process_group",
            "production_changed": False,
        }, indent=2) + "\n", encoding="utf-8")
        (out / "status.txt").write_text(outcome + "\n", encoding="utf-8")
        log("DIAG_END outcome=" + outcome)
    return 1 if outcome == "DIAGNOSTIC_INFRASTRUCTURE_FAILED" else 0


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--self-test", action="store_true")
    p.add_argument("--basic-dir", type=Path)
    p.add_argument("--output-dir", type=Path)
    a = p.parse_args()
    if a.self_test:
        assert PHASES == [("cold_first_sauce","S5TraceSauceOnce",240)]
        assert len(POINTS)==7 and PROBE.count('OracleSauce("-15055671", "-15055672")')==1
        assert "S5Gate(" not in PROBE and "Timer" not in HELPERS
        sample=[{"raw":x,"lower_ns":t,"upper_ns":t+1_000_000,"poll_batch_size":1} for x,t in zip(("CLOCK_0\t0","CLOCK_1\t300","CLOCK_2\t600"),(0,300_000_000,900_000_000))]
        assert calibrate(sample)["passed"]
        try:
            calibrate(sample[:2])
        except AssertionError:
            pass
        else:
            raise AssertionError("NEGATIVE_CALIBRATION_NOT_REJECTED")
        print("STAGE5_FIRST_SAUCE_TRACE_SELFTEST_PASS")
        return 0
    if a.basic_dir is None or a.output_dir is None:
        p.error("--basic-dir and --output-dir are required")
    return run(a.basic_dir.resolve(), a.output_dir.resolve())

if __name__ == "__main__":
    sys.exit(main())
