#!/usr/bin/env python3
"""ਇੱਕੋ ਮਨਜ਼ੂਰ VBA ਗਲਤੀ ਨਿਦਾਨ; ਉਤਪਾਦਨ ਵਿੱਚ ਕੋਈ ਸੋਧ ਨਹੀਂ।"""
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
BASE = "a67ec2c2802b50dd8435e9ca80cc1cd3b73cb86f"
BIGINT = "b89dd817bb4f18fef6297d43ecfd04969e6cdca0"
REMAINDER_RUNNER = "ffd515d4e8a3eab51f34af1befc9a984cfdf13da"
SCOPE = "ONE_VBA_ERROR_DIAGNOSTIC_AB"
DIRECTIVE = "Option VBASupport 1\n"
DETAIL = r'''
Private Function QAVBADetail(ByVal x As String, ByVal d As String, ByVal control As Boolean) As String
    Dim result As String, rawCode As String, rawText As String
    On Error GoTo Failed
    If control Then Error 91
    result = BI_RegularMod(x, d)
    QAVBADetail = "UNEXPECTED_OK" & Chr(9) & result
    Exit Function
Failed:
    rawCode = CStr(Err)
    rawText = Error$
    QAVBADetail = rawCode & Chr(9) & rawText
End Function
Public Function QAVBAErrorDiagnostic(ByVal raw As String) As String
    Dim result As String
    result = QAModBatch(raw)
    result = result & "#QA_ERROR_DETAILS" & Chr(10)
    result = result & QAVBADetail("1", "0", False) & Chr(10)
    result = result & QAVBADetail("-1", "-0000", False) & Chr(10)
    result = result & QAVBADetail("0", "+0000", False) & Chr(10)
    result = result & QAVBADetail("0", "1", True) & Chr(10)
    QAVBAErrorDiagnostic = result
End Function
'''

def prepare(original, enabled):
    assert q.blob(original) == BIGINT
    text = original.decode("utf-8")
    assert text.count(q.MARK) == 1
    assert text.count("\nOption Explicit\n") == 1
    assert "Option VBASupport" not in text and "QAVBAErrorDiagnostic" not in text
    addition = "\n" + q.PROBE + "\n" + DETAIL + "\n"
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
    cases = q.cases()
    expected = [q.expected_mod(x, d) for x, d in cases]
    assert len(cases) == 37 and [i for i, x in enumerate(expected) if x == "ERR:9002"] == [29,30,31]
    assert cases[29:32] == [("1","0"),("-1","-0000"),("0","+0000")]
    return original, a, b, cases, expected

def run_arm(s5, office, basic, out, changed, payload):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="pc-basic-vba-error-ab-") as temp:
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
                "vnd.sun.star.script:Standard.BigInt.QAVBAErrorDiagnostic?language=Basic&location=application"
            ).invoke((payload,), (), ())[0]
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

def classify(raw, expected, baseline):
    rows = raw.splitlines()
    assert len(rows) == 42 and rows[37] == "#QA_ERROR_DETAILS"
    want = expected.copy()
    if baseline:
        for i in (29,30,31):
            want[i] = "ERR:91"
    details = [line.split("\t",1) for line in rows[38:]]
    codes = ["91","91","91","91"] if baseline else ["9002","9002","9002","91"]
    detail_ok = all(len(d)==2 and d[0]==c and bool(d[1].strip()) for d,c in zip(details,codes))
    return {"baseline":baseline,"raw_codes":[d[0] for d in details],
            "nonzero_exact":sum(rows[i]==expected[i] for i in range(37) if i not in (29,30,31)),
            "expected_vector_matches":sum(a==b for a,b in zip(rows[:37],want)),
            "zero_exact":rows[29:32]==want[29:32],"detail_control_exact":detail_ok,
            "pass":rows[:37]==want and detail_ok}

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
    original,a,b,cases,expected = static()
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
        payload = "\n".join(x+"\t"+d for x,d in cases)
        (out/"vectors-input.tsv").write_bytes(payload.encode("utf-8"))
        (out/"vectors-expected.tsv").write_text("\n".join(expected)+"\n",encoding="utf-8")
        q.put_json(out/"source-locks.json",{"base":BASE,"head":args.expected_head,"locks":s5.LOCKS,
                   "dependencies":q.DEPS,"remainder_runner":REMAINDER_RUNNER,
                   "only_difference":DIRECTIVE.strip(),"input_sha256":q.sha(payload.encode())})
        (out/"libreoffice-version.txt").write_text(subprocess.check_output(["libreoffice","--version"],timeout=10,text=True),encoding="utf-8")
        raw_a = run_arm(s5,office,basic,out/"baseline",a,payload)
        raw_b = run_arm(s5,office,basic,out/"vba",b,payload)
        ca,cb = classify(raw_a,expected,True),classify(raw_b,expected,False)
        s5.preflight(basic)
        assert q.git("rev-parse","HEAD") == args.expected_head and not q.git("status","--porcelain","--untracked-files=no")
        ok = ca["pass"] and cb["pass"]
        q.put_json(out/"report.json",{"scope":SCOPE,"head":args.expected_head,"attempt":1,
                   "baseline":ca,"vba":cb,"diagnosis_supported":ok,"stage5_accepted":False,
                   "production_changed":False,"remainder_candidate_run":False,"visible_46_run":False})
        assert ok, "ਗਲਤੀ ਨਿਦਾਨ ਦੀ ਸਟੀਕ ਤੁਲਨਾ ਅਸਫਲ"
        (out/"status.txt").write_text("VBA_ERROR_DIAGNOSTIC_PASS_NOT_STAGE5_ACCEPTANCE\n",encoding="ascii")
    except BaseException:
        (out/"error.txt").write_text(traceback.format_exc(),encoding="utf-8")
        (out/"status.txt").write_text("VBA_ERROR_DIAGNOSTIC_FAILED\n",encoding="ascii")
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
        print("VBA_ERROR_STATIC_PASS")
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
