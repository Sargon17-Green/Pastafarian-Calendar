#!/usr/bin/env python3
"""One cold-cache S5Gate(-3) diagnostic, instrumenting a temporary copy only.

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
PHASES = [("cold_gate_minus3", "S5TraceGateOnce", 240)]
PROBE = "Public Function S5Gate(ByVal k As String) As String\n Dim a As String, b As String\n a=OracleGateDay(k)\n b=OracleGateDay(BI_AddSmall(k,1))\n S5Gate=a & \"|\" & b & \"|\" & OracleGateIndexAtOrBefore(BI_AddSmall(a,-1)) & \"|\" & OracleGateIndexAtOrBefore(a) & \"|\" & OracleGateIndexAtOrBefore(BI_AddSmall(a,1)) & \"|\" & OracleGateIndexAtOrBefore(b)\nEnd Function\nPublic Function S5TraceGateOnce() As String\n If Not Oracle.S5TraceCold() Then\n  S5TraceGateOnce = \"NOT_COLD\"\n  Exit Function\n End If\n Oracle.S5TraceLog \"GATE_ENTER\", \"-3\"\n S5TraceGateOnce = S5Gate(\"-3\")\n Oracle.S5TraceLog \"GATE_EXIT\", \"-3\"\nEnd Function\n"
HELPERS = "\nPublic Sub S5TraceLog(ByVal evt As String, ByVal detail As String)\n    Dim fh As Integer\n    fh = FreeFile\n    Open \"__TRACE_PATH__\" For Append As #fh\n    Print #fh, evt & Chr(9) & CStr(Timer) & Chr(9) & detail\n    Close #fh\nEnd Sub\nPublic Function S5TraceCold() As Boolean\n    S5TraceCold = (Not gateReady And Not oracleStoneReady)\n    If S5TraceCold Then\n        S5TraceLog \"COLD_CACHE\", \"gate=false;stone=false\"\n    Else\n        S5TraceLog \"NOT_COLD\", \"refused\"\n    End If\nEnd Function\n"
POINTS = [
    ("    counts = OracleWorkCounts(calculationDay, targetDay)\n    stones = OracleGetStoneTable()", "    S5TraceLog \"SAUCE_ENTER\", targetDay\n    counts = OracleWorkCounts(calculationDay, targetDay)\n    S5TraceLog \"STONES_ENTER\", targetDay\n    stones = OracleGetStoneTable()\n    S5TraceLog \"STONES_EXIT\", targetDay"),
    ("    hidden = OracleBuildHidden(counts, stones)\n    visible = OracleBuildVisible(counts, stones, hidden)", "    S5TraceLog \"HIDDEN_ENTER\", targetDay\n    hidden = OracleBuildHidden(counts, stones)\n    S5TraceLog \"HIDDEN_EXIT\", targetDay\n    S5TraceLog \"VISIBLE_ENTER\", targetDay\n    visible = OracleBuildVisible(counts, stones, hidden)\n    S5TraceLog \"VISIBLE_EXIT\", targetDay"),
    ("    bowls = OracleInitialBowls(counts)\n    afterDrops = OracleApplyDropsToBowls(bowls, visible, stones)\n    result(0) = OraclePostStir12(afterDrops(0))", "    S5TraceLog \"BOWLS_ENTER\", targetDay\n    bowls = OracleInitialBowls(counts)\n    S5TraceLog \"BOWLS_EXIT\", targetDay\n    S5TraceLog \"DROPS_ENTER\", targetDay\n    afterDrops = OracleApplyDropsToBowls(bowls, visible, stones)\n    S5TraceLog \"DROPS_EXIT\", targetDay\n    S5TraceLog \"STIR_ENTER\", targetDay\n    result(0) = OraclePostStir12(afterDrops(0))\n    S5TraceLog \"STIR_EXIT\", targetDay"),
    ("    OracleSauce = result\nEnd Function", "    OracleSauce = result\n    S5TraceLog \"SAUCE_EXIT\", targetDay\nEnd Function"),
    ("    If Not oracleStoneReady Then\n        oracleStoneTable = OracleBuildStones()\n        oracleStoneReady = True\n    End If", "    If Not oracleStoneReady Then\n        S5TraceLog \"CACHE_MISS\", \"stones\"\n        oracleStoneTable = OracleBuildStones()\n        oracleStoneReady = True\n    Else\n        S5TraceLog \"CACHE_HIT\", \"stones\"\n    End If"),
    ("    sauceResult = OracleSauce(ORACLE_FOUNDATION_DAY_TEXT, questionDay)", "    S5TraceLog \"GAP_ENTER\", signedGateStep\n    sauceResult = OracleSauce(ORACLE_FOUNDATION_DAY_TEXT, questionDay)"),
    ("    OracleOneGateGap = 41 + CLng(rankValue)", "    OracleOneGateGap = 41 + CLng(rankValue)\n    S5TraceLog \"GAP_EXIT\", signedGateStep"),
]

def inject_owned(profile_target, out):
    marker = "]]></script:module>"
    tests = profile_target / "Standard" / "Tests.xba"
    source = tests.read_text(encoding="utf-8")
    if source.count(marker) != 1 or "S5TraceGateOnce" in source:
        raise AssertionError("PROBE_INJECTION_REFUSED")
    tests.write_text(source.replace(marker, PROBE + marker), encoding="utf-8")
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
        "probe": "S5Gate(-3)", "profile_only": True
    }, indent=2)+"\n", encoding="utf-8")


def run(basic, out):
    out.mkdir(parents=True, exist_ok=True)
    progress_path = out / "progress.log"
    rows = []
    errors = []
    outcome = "DIAGNOSTIC_INCOMPLETE"
    source_locked = False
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
                    if not isinstance(value, str) or value == "NOT_COLD":
                        rows.append([phase, function, timeout, seconds, "NONSTRING", repr(value)])
                        errors.append("%s: non-string UNO return" % phase)
                        outcome = "DIAGNOSTIC_NATIVE_ERROR_CAPTURED"
                        break
                    rows.append([phase, function, timeout, seconds, "RETURNED", value])
                    log("PHASE_RETURNED %s elapsed_s=%.3f" % (phase, seconds))
                else:
                    outcome = "DIAGNOSTIC_ALL_PHASES_RETURNED"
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
        names = [row[0] for row in events if len(row) == 3]
        report = {
            "scope": "QA_NATIVE_DIAGNOSTIC_ONLY_NOT_STAGE5_ACCEPTANCE",
            "project": "PC-BRANCH-BASIC-PUNJABI",
            "source_stage3_lock": "74aa087b81094f34eab9a0e04e395cc693dd83b1",
            "candidate_commit": os.getenv("GITHUB_SHA", "LOCAL"),
            "full_production_calendar": "NOT_IMPLEMENTED",
            "complete_stage5_probes": 0,
            "targeted_gate_probes": 1 if rows else 0,
            "trace_events": len(events),
            "sauce_enter": names.count("SAUCE_ENTER"),
            "sauce_exit": names.count("SAUCE_EXIT"),
            "last_event": names[-1] if names else None,
            "cold_cache": names[:2] == ["COLD_CACHE", "GATE_ENTER"],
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
        assert PHASES == [("cold_gate_minus3", "S5TraceGateOnce", 240)]
        assert len(POINTS) == 7 and PROBE.count('S5Gate("-3")') == 1
        print("STAGE5_COLD_GATE_TRACE_SELFTEST_PASS")
        return 0
    if a.basic_dir is None or a.output_dir is None:
        p.error("--basic-dir and --output-dir are required")
    return run(a.basic_dir.resolve(), a.output_dir.resolve())

if __name__ == "__main__":
    sys.exit(main())
