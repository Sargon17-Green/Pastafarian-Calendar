#!/usr/bin/env python3
"""ਇੱਕੋ ਵੱਖਰਾ ਗਲਤੀ 91 ਨਿਯੰਤਰਣ; ਅੰਕਗਣਿਤ ਮੁੜ ਨਹੀਂ ਚਲਾਉਣਾ।"""
import argparse
import json
import os
import pathlib
import resource
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import traceback

import stage5_remainder_ab as q

ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE = "c0a77ca9ad78828e4437d18f1a625020cba73e98"
BIGINT = "b89dd817bb4f18fef6297d43ecfd04969e6cdca0"
REMAINDER_RUNNER = "ffd515d4e8a3eab51f34af1befc9a984cfdf13da"
SCOPE = "ONE_VBA_ERROR_91_CONTROL_ONLY"
DIRECTIVE = "Option VBASupport 1\n"
DETAIL = r'''
Public Function QAVBAErrorControlOnly() As String
    Dim absent As Object, ignored As String, rawCode As String, rawText As String
    On Error GoTo Failed
    ignored = absent.Name
    QAVBAErrorControlOnly = "UNEXPECTED_OK" & Chr(9) & ignored
    Exit Function
Failed:
    rawCode = CStr(Err)
    rawText = Error$
    QAVBAErrorControlOnly = rawCode & Chr(9) & rawText
End Function
'''

def prepare(original, enabled):
    assert q.blob(original) == BIGINT
    text = original.decode("utf-8")
    assert text.count(q.MARK) == 1
    assert text.count("\nOption Explicit\n") == 1
    assert "Option VBASupport" not in text and "QAVBAErrorControlOnly" not in text
    addition = "\n" + DETAIL + "\n"
    common = text.replace(q.MARK, addition + q.MARK, 1)
    assert common.replace(addition + q.MARK, q.MARK, 1) == text
    changed = common.replace("\nOption Explicit\n", "\n" + DIRECTIVE + "Option Explicit\n", 1) if enabled else common
    if enabled:
        assert changed.count(DIRECTIVE) == 1
        assert changed.replace(DIRECTIVE, "", 1) == common
    return changed.encode("utf-8")

def static():
    assert __debug__
    assert q.blob((ROOT / "qa/stage5_remainder_ab.py").read_bytes()) == REMAINDER_RUNNER
    for path, expected in q.DEPS.items():
        assert q.blob((ROOT / path).read_bytes()) == expected, path
    original = (ROOT / "basic/Standard/BigInt.xba").read_bytes()
    a, b = prepare(original, False), prepare(original, True)
    assert b.replace(DIRECTIVE.encode(), b"", 1) == a
    assert "BI_RegularMod" not in DETAIL and "QAModBatch" not in DETAIL
    assert DETAIL.count("ignored = absent.Name") == 1
    assert q.blob((ROOT / "qa/stage5_vba_error_ab.py").read_bytes()) == "cd65080d9414fc0cb880d971991def8f826d19f4"
    return original, a, b

def run_arm(s5, office, basic, out, changed):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="pc-basic-vba-error-control-") as temp:
        profile = pathlib.Path(temp) / "profile"
        proc, ctx = s5.managed_office_session(office, profile, out / "office.log")
        s5.close_managed_office(office, proc, ctx)
        target = profile / "user/basic"
        if target.exists():
            shutil.rmtree(target)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(basic, target)
        path = target / "Standard/BigInt.xba"
        assert q.blob(path.read_bytes()) == BIGINT
        path.write_bytes(changed)
        (out / "BigInt.temporary.xba").write_bytes(changed)
        q.put_json(out / "injection.json", {"blob":q.blob(changed),"sha256":q.sha(changed),
                   "reverse_exact":True,"vba_support":DIRECTIVE.encode() in changed})
        proc, ctx = s5.managed_office_session(office, profile, out / "office.log")
        expired = threading.Event()
        started = time.monotonic()
        def watchdog():
            expired.set()
            s5.kill_owned_office_group(proc)
        timer = threading.Timer(45, watchdog)
        timer.daemon = True
        q.put_json(out / "call.json", {"status":"STARTED","limit_s":45})
        try:
            timer.start()
            provider = ctx.ServiceManager.createInstanceWithContext(
                "com.sun.star.script.provider.MasterScriptProviderFactory", ctx).createScriptProvider("")
            value = provider.getScript(
                "vnd.sun.star.script:Standard.BigInt.QAVBAErrorControlOnly?language=Basic&location=application"
            ).invoke((), (), ())[0]
            elapsed = time.monotonic() - started
            assert not expired.is_set() and elapsed <= 45
            assert isinstance(value,str) and len(value) <= 65536
            (out / "raw.tsv").write_bytes(value.encode("utf-8"))
            q.put_json(out / "call.json", {"status":"RETURNED","watchdog":False,"elapsed_s":elapsed})
            return value
        except BaseException as exc:
            q.put_json(out / "call.json", {"status":"ERROR","watchdog":expired.is_set(),
                        "elapsed_s":time.monotonic()-started,"error":repr(exc)})
            raise
        finally:
            timer.cancel()
            timer.join(timeout=8)
            s5.kill_owned_office_group(proc)

def classify(raw):
    parts = raw.split("\t",1)
    return {"raw_code":parts[0],"raw_text":parts[1] if len(parts)==2 else None,
            "pass":len(parts)==2 and parts[0]=="91" and bool(parts[1].strip())}

def run(args):
    assert q.git("rev-parse","HEAD") == args.expected_head
    assert q.git("rev-parse","HEAD^") == BASE
    assert not q.git("status","--porcelain","--untracked-files=no")
    assert args.output_dir != ROOT and ROOT not in args.output_dir.parents
    assert args.authorization != ROOT and ROOT not in args.authorization.parents
    expected_auth = {"project_id":"PC-BRANCH-BASIC-PUNJABI","head":args.expected_head,"scope":SCOPE,
                     "run_id":os.environ["GITHUB_RUN_ID"],"attempt":1}
    raw_auth = args.authorization.read_bytes()
    assert json.loads(raw_auth) == expected_auth and os.environ["GITHUB_RUN_ATTEMPT"] == "1"
    for which, limit in ((resource.RLIMIT_CPU,120),(resource.RLIMIT_AS,4*1024**3)):
        soft, hard = resource.getrlimit(which)
        bound = min([limit] + [x for x in (soft,hard) if x != resource.RLIM_INFINITY])
        resource.setrlimit(which,(bound,bound))
    original,a,b = static()
    sys.path.insert(0,str(ROOT / "basic/qa"))
    import stage5_calendar_semantic_ci as s5
    import stage3_native_ci as office
    basic = ROOT / "basic"
    s5.preflight(basic)
    out = args.output_dir
    out.mkdir(parents=True,exist_ok=False)
    spent = args.authorization.with_name(args.authorization.name+".consumed")
    with spent.open("x",encoding="ascii") as f:
        f.write(q.sha(raw_auth)+"\n")
    try:
        (out/"authorization.json").write_bytes(raw_auth)
        (out/"BigInt.original.xba").write_bytes(original)
        q.put_json(out/"source-locks.json",{"base":BASE,"head":args.expected_head,"locks":s5.LOCKS,
                   "dependencies":q.DEPS,"remainder_runner":REMAINDER_RUNNER,
                   "previous_diagnostic_runner":"cd65080d9414fc0cb880d971991def8f826d19f4",
                   "only_difference":DIRECTIVE.strip(),"control":"uninitialized Object property access"})
        (out/"libreoffice-version.txt").write_text(subprocess.check_output(["libreoffice","--version"],timeout=10,text=True),encoding="utf-8")
        raw_a = run_arm(s5,office,basic,out/"baseline",a)
        raw_b = run_arm(s5,office,basic,out/"vba",b)
        ca,cb = classify(raw_a),classify(raw_b)
        s5.preflight(basic)
        assert q.git("rev-parse","HEAD") == args.expected_head and not q.git("status","--porcelain","--untracked-files=no")
        ok = ca["pass"] and cb["pass"]
        q.put_json(out/"report.json",{"scope":SCOPE,"head":args.expected_head,"attempt":1,
                   "baseline":ca,"vba":cb,"control_pass":ok,"stage5_accepted":False,
                   "prior_run":48964544568,"prior_run_result":"FAIL_PRESERVED","arithmetic_37_run":False,
                   "production_changed":False,"remainder_candidate_run":False,"visible_46_run":False})
        assert ok, "ਗਲਤੀ 91 ਨਿਯੰਤਰਣ ਅਸਫਲ"
        (out/"status.txt").write_text("VBA_ERROR_91_CONTROL_PASS_NOT_STAGE5_ACCEPTANCE\n",encoding="ascii")
    except BaseException:
        (out/"error.txt").write_text(traceback.format_exc(),encoding="utf-8")
        (out/"status.txt").write_text("VBA_ERROR_91_CONTROL_FAILED\n",encoding="ascii")
        raise
    finally:
        q.manifest(out)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--self-test",action="store_true")
    p.add_argument("--output-dir",type=pathlib.Path)
    p.add_argument("--authorization",type=pathlib.Path)
    p.add_argument("--expected-head")
    a=p.parse_args()
    if a.self_test:
        static()
        print("VBA_ERROR_CONTROL_STATIC_PASS")
        return
    assert a.output_dir and a.authorization and a.expected_head
    a.output_dir=a.output_dir.resolve()
    a.authorization=a.authorization.resolve()
    def term(signum,frame):
        raise TimeoutError("ਬਾਹਰੀ ਸਮਾਂ ਸੀਮਾ")
    signal.signal(signal.SIGTERM,term)
    run(a)

if __name__=="__main__":
    main()
