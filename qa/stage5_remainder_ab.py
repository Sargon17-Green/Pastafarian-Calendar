#!/usr/bin/env python3
"""ਮਨਜ਼ੂਰੀ ਤੋਂ ਬਾਅਦ ਹੀ ਸੀਮਾਬੱਧ ਬਾਕੀ-ਮਾਤਰ QA; ਉਤਪਾਦਨ ਜਾਂ ਪੜਾਅ ਦੀ ਸਵੀਕ੍ਰਿਤੀ ਨਹੀਂ।"""
import argparse
import hashlib
import json
import os
import pathlib
import re
import resource
import shutil
import signal
import subprocess
import tempfile
import threading
import time
import traceback

ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE = "0228cba9c62766fcbf880ff9fd774cfa51db3798"
ARCHIVE_SHA = "fdcbf8ff362dfec6fba6e369db7d9f3c15383a31a9ac9adca1cef9afe1112555"
INPUT_SHA = "548b21667c1c2cd8e312854d28db50748b5d571d066e81a0f404dc560611dc43"
RESULT_SHA = "812984608fb236bbb6258522ae9c1aa545373f40405a47bf0453ac03fbcbd1fb"
M = 170141183460469231731687303715884105727
DEPS = {
    "basic/qa/stage3_native_ci.py": "4d7f7bcb3083aad7b0fbd8d2c7b84c8fce8ac9c5",
    "basic/qa/stage5_calendar_semantic_ci.py": "4fc44107ebeca02fd3a1c0608fd9c5560476c7a8",
    "basic/qa/stage5_first_sauce_trace.py": "31f1e415a9cc728145ac2965900dc5321a077762",
    "qa/stage5_cost_profile.py": "195cd9caa80fe531473528647c2d246e4d09647d",
    "qa/stage5_visible_shadow_ab.py": "182ad32b39a90e40febaf3c1fb1e4af84d86a3b6",
}
BEFORE = "    r = BI_ModPositive(ax, d)"
AFTER = "    r = QARemainderPositive(ax, d)"
MARK = "]]></script:module>"
CANDIDATE = r'''Private Function QARemainderPositive(ByVal dividend As String, ByVal divisor As String) As String
    Dim multiples(0 To 9) As String
    Dim i As Long, k As Long, low As Long, high As Long, middle As Long
    Dim remn As String, digit As String
    dividend = BI_Abs(BI_Normalize(dividend))
    divisor = BI_Abs(BI_Normalize(divisor))
    If divisor = "0" Then Err.Raise 9001, "BI_DivModPositive", "E_DIV_ZERO"
    multiples(0) = "0"
    For k = 1 To 9
        multiples(k) = BI_AddAbs(multiples(k - 1), divisor)
    Next k
    remn = "0"
    For i = 1 To Len(dividend)
        digit = Mid(dividend, i, 1)
        If remn = "0" Then
            remn = digit
        Else
            remn = remn & digit
        End If
        low = 0
        high = 9
        Do While low < high
            middle = (low + high + 1) \ 2
            If BI_CmpAbs(remn, multiples(middle)) >= 0 Then
                low = middle
            Else
                high = middle - 1
            End If
        Loop
        If low > 0 Then remn = BI_SubAbs(remn, multiples(low))
    Next i
    QARemainderPositive = BI_Normalize(remn)
End Function
'''
PROBE = r'''Private Function QAModCase(ByVal x As String, ByVal d As String) As String
    Dim result As String
    On Error GoTo Failed
    result = BI_RegularMod(x, d)
    QAModCase = "OK:" & result
    Exit Function
Failed:
    QAModCase = "ERR:" & CStr(Err)
End Function
Public Function QAModBatch(ByVal raw As String) As String
    Dim rows As Variant, fields As Variant, i As Long, result As String
    rows = Split(raw, Chr(10))
    For i = 0 To UBound(rows)
        fields = Split(rows(i), Chr(9))
        If UBound(fields) <> 1 Then Err.Raise 9010, "QAModBatch", "E_QA_INPUT"
        result = result & QAModCase(CStr(fields(0)), CStr(fields(1))) & Chr(10)
    Next i
    QAModBatch = result
End Function
'''

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()

def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args], timeout=15).decode("utf-8").strip()

def checked_inputs(a):
    if not __debug__:
        raise RuntimeError("ਪੂਰੀ ਜਾਂਚ ਲਾਜ਼ਮੀ ਹੈ")
    assert re.fullmatch(r"[0-9a-f]{40}", a.expected_head)
    assert git("rev-parse", "HEAD") == a.expected_head
    subprocess.run(["git", "-C", str(ROOT), "merge-base", "--is-ancestor", BASE, a.expected_head], check=True, timeout=15)
    assert not git("status", "--porcelain", "--untracked-files=no")
    assert a.basic_dir == ROOT / "basic"
    for p, expected in DEPS.items():
        assert blob((ROOT / p).read_bytes()) == expected, p
    for p in (a.archive, a.authorization, a.output_dir):
        assert p != ROOT and ROOT not in p.parents, "QA ਦਾ ਸਬੂਤ ਰਿਪੋਜ਼ਟਰੀ ਤੋਂ ਬਾਹਰ ਹੋਵੇ"
    assert not a.output_dir.exists()
    assert a.archive.stat().st_size == 12393 and sha(a.archive.read_bytes()) == ARCHIVE_SHA
    raw = a.authorization.read_bytes()
    assert len(raw) <= 4096
    def unique(pairs):
        result = {}
        for k, v in pairs:
            if k in result:
                raise ValueError("ਦੁਹਰੀ ਕੁੰਜੀ")
            result[k] = v
        return result
    auth = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
    expected = {"project_id": "PC-BRANCH-BASIC-PUNJABI", "head": a.expected_head,
                "archive_sha256": ARCHIVE_SHA, "scope": "ONE_REMAINDER_AB_QA"}
    assert auth == expected, "ਵੱਖਰੀ ਮਨਜ਼ੂਰੀ ਲਾਜ਼ਮੀ ਹੈ"
    return raw

def impose_limits():
    for which, limit in ((resource.RLIMIT_CPU, 420), (resource.RLIMIT_AS, 4 * 1024**3)):
        soft, hard = resource.getrlimit(which)
        allowed = min(limit, hard) if hard != resource.RLIM_INFINITY else limit
        if soft != resource.RLIM_INFINITY:
            allowed = min(allowed, soft)
        resource.setrlimit(which, (allowed, allowed))

def cases():
    # ਹੱਦਾਂ, ਚਿੰਨ੍ਹ, ਸਧਾਰਨੀਕਰਨ, ਸਿਫ਼ਰ ਭਾਜਕ, ਵੱਡੇ ਦਸ਼ਮਲਵ ਅੰਕ।
    pairs = [(str(k*M + n), str(M)) for k in (-2,-1,0,1,2) for n in (-1,0,1)]
    pairs += [("0","1"), ("-1","1"), ("9","10"), ("10","10"), ("11","10"),
              ("99","10"), ("-99","-10"), ("-100","10"), ("100","-10"),
              ("+000001","+000010"), ("-000001","000010"), ("-0000","-7"),
              ("+0000","-0007"), ("  -00012  ","  +0005  "),
              ("1","0"), ("-1","-0000"), ("0","+0000"),
              (str(10**78-1),str(M)), (str(-(10**78-1)),str(M)),
              (str(10**80),str(10**39+7)), (str(10**40-1),str(10**41+1)),
              (str(9*(10**39+7)+6),str(10**39+7))]
    assert len(pairs) == 37 and len(set(pairs)) == len(pairs)
    return pairs

def expected_mod(x, d):
    divisor = abs(int(d))
    return "ERR:9002" if not divisor else "OK:" + str(int(x) % divisor)

def put_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def inject_bigint(target, out, use_candidate):
    path = target / "Standard/BigInt.xba"
    original = path.read_bytes().decode("utf-8")
    assert blob(original.encode()) == "b89dd817bb4f18fef6297d43ecfd04969e6cdca0"
    assert original.count(BEFORE) == original.count(MARK) == 1
    assert "QARemainderPositive" not in original and "QAModBatch" not in original
    addition = "\n" + (CANDIDATE + "\n" if use_candidate else "") + PROBE + "\n"
    changed = original.replace(BEFORE, AFTER, 1) if use_candidate else original
    changed = changed.replace(MARK, addition + MARK, 1)
    restored = changed.replace(addition + MARK, MARK, 1)
    if use_candidate:
        assert restored.count(AFTER) == 1
        restored = restored.replace(AFTER, BEFORE, 1)
    assert restored == original
    path.write_bytes(changed.encode("utf-8"))
    (out / "BigInt.original.xba").write_bytes(original.encode("utf-8"))
    (out / "BigInt.temporary.xba").write_bytes(changed.encode("utf-8"))
    put_json(out / "mod-injection.json", {"candidate":use_candidate,"reverse_exact":True,
              "before_sha256":sha(original.encode()),"after_sha256":sha(changed.encode()),
              "before_blob":blob(original.encode()),"after_blob":blob(changed.encode())})

def run_arm(v, basic, out, raw, want, use_candidate):
    s5, office = v.s5, v.office
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="pc-basic-remainder-ab-") as temp:
        profile = pathlib.Path(temp) / "profile"
        proc, ctx = s5.managed_office_session(office, profile, out / "office.log")
        s5.close_managed_office(office, proc, ctx)
        target = profile / "user/basic"
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(basic, target)
        v.inject(target, out)
        inject_bigint(target, out, use_candidate)
        (out / "Oracle.temporary.xba").write_bytes((target / "Standard/Oracle.xba").read_bytes())
        proc, ctx = s5.managed_office_session(office, profile, out / "office.log")
        tainted = False
        try:
            provider = ctx.ServiceManager.createInstanceWithContext(
                "com.sun.star.script.provider.MasterScriptProviderFactory", ctx).createScriptProvider("")
            def call(label, module, name, args, limit):
                nonlocal tainted
                receipt = out / (label + ".call.json")
                expired = threading.Event()
                started = time.monotonic_ns()
                def watchdog():
                    expired.set()
                    s5.kill_owned_office_group(proc)
                timer = threading.Timer(limit, watchdog)
                timer.daemon = True
                put_json(receipt, {"status":"STARTED","limit_s":limit})
                timer.start()
                try:
                    result = provider.getScript(
                        "vnd.sun.star.script:Standard." + module + "." + name +
                        "?language=Basic&location=application").invoke(args, (), ())[0]
                    if expired.is_set():
                        raise TimeoutError(label)
                    if not isinstance(result, str) or len(result) > 65536:
                        raise ValueError("ਗਲਤ ਨਤੀਜਾ")
                except BaseException as exc:
                    tainted = True
                    put_json(receipt, {"status":"ERROR","watchdog":expired.is_set(),
                             "elapsed_s":(time.monotonic_ns()-started)/1e9,"error":repr(exc)})
                    raise
                finally:
                    timer.cancel()
                    timer.join()
                elapsed = (time.monotonic_ns()-started)/1e9
                if expired.is_set() or elapsed > limit:
                    tainted = True
                    put_json(receipt, {"status":"TIMEOUT","watchdog":expired.is_set(),"elapsed_s":elapsed})
                    raise TimeoutError(label)
                put_json(receipt, {"status":"RETURNED","watchdog":False,"elapsed_s":elapsed})
                (out / (label + ".tsv")).write_bytes(result.encode("utf-8"))
                return result, elapsed

            vectors = cases()
            payload = "\n".join(x+"\t"+d for x,d in vectors)
            (out / "vectors-input.tsv").write_text(payload, encoding="utf-8")
            actual, _ = call("vectors", "BigInt", "QAModBatch", (payload,), 45)
            expected = [expected_mod(x,d) for x,d in vectors]
            (out / "vectors-expected.tsv").write_text("\n".join(expected)+"\n", encoding="utf-8")
            assert actual.splitlines() == expected, "ਬਾਕੀ ਦੀ ਤੁਲਨਾ ਅਸਫਲ"
            progress = out / "visible.rows.txt"
            actual, elapsed = call("visible", "Oracle", "QARunVisible",
                                   (raw,str(progress.resolve()),"0"),180)
            assert v.outputs(actual) == want
            assert sha(actual.encode("ascii")) == RESULT_SHA
            assert progress.read_text().splitlines() == [str(i) for i in range(1,47)]
            return actual, elapsed
        finally:
            s5.close_managed_office(office,proc,ctx,tainted=tainted)

def manifest(out):
    rows = []
    for path in sorted(out.rglob("*")):
        if path.is_file() and path != out / "SHA256SUMS":
            rows.append(sha(path.read_bytes())+"  "+path.relative_to(out).as_posix()+"\n")
    (out / "SHA256SUMS").write_text("".join(rows),encoding="ascii")

def run(a):
    raw_auth = checked_inputs(a)
    impose_limits()
    from stage5_cost_profile import frozen, v
    v.s5.preflight(a.basic_dir)
    a.output_dir.mkdir(parents=True, exist_ok=False)
    out = a.output_dir
    # ਇੱਕੋ ਮਨਜ਼ੂਰੀ ਮੁੜ ਵਰਤਣ ਤੋਂ ਰੋਕੋ; ਕੋਈ ਮਨਜ਼ੂਰੀ ਇੱਥੇ ਨਹੀਂ ਬਣਦੀ।
    spent = a.authorization.with_name(a.authorization.name + ".consumed")
    fd = os.open(spent, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd,"w") as f:
        f.write(sha(raw_auth)+"\n")
    try:
        (out / "authorization.json").write_bytes(raw_auth)
        put_json(out / "source-locks.json", v.s5.LOCKS)
        raw,want = frozen(a.archive,out)
        aa,ta = run_arm(v,a.basic_dir,out/"baseline",raw,want,False)
        bb,tb = run_arm(v,a.basic_dir,out/"candidate",raw,want,True)
        assert aa == bb and sha(aa.encode("ascii")) == RESULT_SHA
        v.s5.preflight(a.basic_dir)
        assert git("rev-parse","HEAD") == a.expected_head and not git("status","--porcelain","--untracked-files=no")
        put_json(out/"report.json",{"head":a.expected_head,"scope":"QA_ONLY",
                 "source_locks":v.s5.LOCKS,"dependency_locks":DEPS,"input_sha256":INPUT_SHA,
                 "result_sha256":RESULT_SHA,"vector_count_per_arm":len(cases()),"visible_rows":46,
                 "all_exact":True,"zero_divisor_error":9002,"production_changed":False,
                 "stage5_accepted":False,"baseline_s":ta,"candidate_s":tb,
                 "ratio":tb/ta,"timing_scope":"ਇੱਕ ਨਿਰਧਾਰਿਤ ਕ੍ਰਮ ਵਾਲਾ ਜੋੜਾ; ਨਿਯੰਤਰਿਤ ਬੈਂਚਮਾਰਕ ਨਹੀਂ"})
        (out/"status.txt").write_text("REMAINDER_QA_PASS_NOT_STAGE5_ACCEPTANCE\n",encoding="ascii")
    except BaseException:
        (out/"error.txt").write_text(traceback.format_exc(),encoding="utf-8")
        (out/"status.txt").write_text("REMAINDER_QA_FAILED\n",encoding="ascii")
        raise
    finally:
        manifest(out)

def main():
    parser = argparse.ArgumentParser()
    for name in ("basic-dir","output-dir","archive","authorization"):
        parser.add_argument("--"+name,type=pathlib.Path,required=True)
    parser.add_argument("--expected-head",required=True)
    a=parser.parse_args()
    for name in ("basic_dir","output_dir","archive","authorization"):
        setattr(a,name,getattr(a,name).resolve())
    def term(signum,frame):
        raise TimeoutError("ਬਾਹਰੀ ਸਮਾਂ ਸੀਮਾ")
    signal.signal(signal.SIGTERM,term)
    run(a)

if __name__ == "__main__":
    main()
