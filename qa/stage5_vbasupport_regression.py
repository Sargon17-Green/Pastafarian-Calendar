#!/usr/bin/env python3
"""ਪੜਾਅ 5 ਲਈ ਵੱਖਰੀ BigInt VBA ਰਿਗ੍ਰੈਸ਼ਨ; ਪੁਰਾਣੇ ਪੜਾਅ ਦੀ ਮੁੜ ਸਵੀਕ੍ਰਿਤੀ ਨਹੀਂ।"""
import argparse
import json
import os
import pathlib
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import traceback

import stage5_remainder_ab as q
import stage5_vba_error_control as control

ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE = "7b1f7bf2472a97e6ece93ff4683d06772a78c175"
BASIC_TREE = "91423c7aa2fda4be8eb683c990817708f102ba3e"
SCOPE = "DECISION_11_VBASUPPORT_REGRESSION_QA_ONCE"
PINS = {
    "basic/qa/stage4_bigint_differential.py": "5272b76fe4cc673d8cd1952c7de0cbb156ab36a1",
    "basic/qa/STAGE4_BIGINT_DIFFERENTIAL_CONTRACT_20261106.md": "717b9623f308ce26b736117bf7e852a03a4d48d9",
    "qa/stage5_remainder_ab.py": "ffd515d4e8a3eab51f34af1befc9a984cfdf13da",
    "qa/stage5_vba_error_control.py": "71abfafdb4ba1b764b01704e13215e6ddf2dd807",
    "qa/STAGE5_VBASUPPORT_REGRESSION_SCOPE_20261212.md": "dbe3619a759e25b3da595f84357bbd7b0ae1b820",
    "basic/Standard/BootstrapCore.xba": "85156102d380a482443d5b3436158b2d30272a7d",
    "basic/Standard/Fixtures.xba": "e8efffad7e4c5366780d8bf3e6428986430da429",
}
sys.path.insert(0, str(ROOT / "basic/qa"))
import stage4_bigint_differential as s4
import stage5_calendar_semantic_ci as s5

EXTRA = r"""
Public Function QARegressionPair(ByVal x As String, ByVal y As String) As String
    Dim dm As Variant, neg As String
    dm = BI_DivModPositive(x, y)
    neg = "0"
    If BI_IsNegative(x) Then neg = "1"
    QARegressionPair = BI_Abs(x) & "|" & BI_Neg(x) & "|" & neg & "|" & CStr(BI_Cmp(x,y)) & "|" & CStr(BI_CmpAbs(x,y)) & "|" & BI_Add(x,y) & "|" & BI_Sub(x,y) & "|" & BI_Mul(x,y) & "|" & dm(0) & "|" & dm(1) & "|" & BI_DivPositive(x,y) & "|" & BI_ModPositive(x,y) & "|" & BI_RegularMod(x,y)
End Function
Public Function QARegressionSmall(ByVal x As String, ByVal n As String, ByVal k As String) As String
    Dim a As Long, b As Long
    a = CLng(n)
    b = CLng(k)
    QARegressionSmall = BI_AddSmall(x,a) & "|" & BI_MulSmall(x,a) & "|" & CStr(BI_ModSmall(x,a)) & "|" & BI_Pow(x,b) & "|" & BI_FallingFactorial(a,b) & "|" & CStr(BI_CeilDivPositiveLong(a,b+1))
End Function
Public Function QARegressionLong(ByVal x As String) As String
    QARegressionLong = CStr(BI_ToLong(x))
End Function
"""
ERRORS = r"""
Public Function QARegressionError(ByVal kind As String, ByVal x As String, ByVal y As String) As String
    Dim v As Variant, rawCode As String, rawText As String
    On Error GoTo Failed
    Select Case kind
    Case "mod"
        v = BI_RegularMod(x,y)
    Case "div"
        v = BI_DivModPositive(x,y)
    Case "pow"
        v = BI_Pow(x,CLng(y))
    Case "small"
        v = BI_ModSmall(x,CLng(y))
    Case "ceil"
        v = BI_CeilDivPositiveLong(CLng(x),CLng(y))
    Case "long"
        v = BI_ToLong(x)
    Case Else
        QARegressionError = "INVALID_KIND"
        Exit Function
    End Select
    QARegressionError = "UNEXPECTED_OK"
    Exit Function
Failed:
    rawCode = CStr(Err)
    rawText = Error$
    QARegressionError = rawCode & Chr(9) & rawText
End Function
"""
PAIR = [("0","1"),("-0000","-0007"),("+000001","-000010"),("-99","10"),
        ("999999999999999999999999","1"),("-1000000000000000000000000","999999999999999999999999"),
        (str(s4.M),str(s4.M)),(str(-s4.M-1),str(s4.M-1)),
        ("9"*80,"-97"),("-"+"9"*128,"101")]
SMALL = [("0","1","0"),("-3","7","3"),("2","17","6"),("10","3","4"),
         ("-1","2147483647","2")]
LONG = ["-2147483648","2147483647","-0000","+00012"]
ERROR_CASES = [
    ("mod","1","0","9002","E_MOD_ZERO"),("mod","-1","-0000","9002","E_MOD_ZERO"),
    ("mod","0","+0000","9002","E_MOD_ZERO"),("div","1","0","9001","E_DIV_ZERO"),
    ("pow","2","-1","9003","E_NEGATIVE_POWER"),("small","2","0","9004","E_MOD_SMALL"),
    ("small","2","-1","9004","E_MOD_SMALL"),("ceil","-1","1","9005","E_CEIL_DIV"),
    ("ceil","1","0","9005","E_CEIL_DIV"),("long","2147483648","0","9006","E_LONG_RANGE"),
    ("long","-2147483649","0","9006","E_LONG_RANGE"),
]
RAW91 = "91\tObject variable not set."

def cmp(a,b):
    return (a>b)-(a<b)

def pair_oracle(x,y):
    a,b = int(x),int(y)
    div,rem = divmod(abs(a),abs(b))
    return tuple(map(str,(abs(a),-a,int(a<0),cmp(a,b),cmp(abs(a),abs(b)),
                          a+b,a-b,a*b,div,rem,div,rem,a%abs(b))))

def small_oracle(x,n,k):
    a,b,c = int(x),int(n),int(k)
    ff=0 if c>b else 1
    if c<=b:
        for i in range(c):
            ff *= b-i
    return tuple(map(str,(a+b,a*b,a%b,a**c,ff,(b+c)//(c+1))))

def inject(raw,addition):
    marker=q.MARK.encode()
    assert raw.count(marker)==1
    extra=addition.encode("utf-8")
    result=raw.replace(marker,extra+marker,1)
    assert result.replace(extra+marker,marker,1)==raw
    return result

def static():
    assert __debug__
    for p,h in {**q.DEPS,**PINS}.items():
        assert q.blob((ROOT/p).read_bytes())==h,p
    assert q.git("rev-parse","HEAD:basic")==BASIC_TREE
    assert q.git("rev-parse",BASE+":basic")==BASIC_TREE
    assert not q.git("status","--porcelain","--untracked-files=no")
    basic=ROOT/"basic"
    s5.preflight(basic)
    original=(basic/"Standard/BigInt.xba").read_bytes()
    assert q.blob(original)==control.BIGINT
    assert original.count(b"\nOption Explicit\n")==1 and b"Option VBASupport" not in original
    common=inject(original,"\n"+control.DETAIL+"\n"+ERRORS+"\n")
    directive=control.DIRECTIVE.encode("ascii")
    candidate=common.replace(b"\nOption Explicit\n",b"\n"+directive+b"Option Explicit\n",1)
    assert len(directive)==20 and candidate.count(directive)==1
    assert candidate.replace(directive,b"",1)==common
    tests=(basic/"Standard/Tests.xba").read_bytes()
    probe=s4.PROBE
    for name in ("oldRemainder","CalendarSpaghettiDiscovery01Remainder"):
        anchor=" & "+name+"(x)"
        assert probe.count(anchor)==1
        probe=probe.replace(anchor," & CalendarSpaghetti."+name+"(x)",1)
    assert probe.replace("CalendarSpaghetti.","")==s4.PROBE
    testcopy=inject(tests,"\n"+probe+"\n"+EXTRA+"\n")
    cases,groups=s4.self_test()
    assert len(cases)==206 and len(set(cases))==206 and len(groups)==24
    assert len(PAIR)==10 and len(SMALL)==5 and len(LONG)==4 and len(ERROR_CASES)==11
    return original,common,candidate,tests,testcopy,cases,groups

def run_arm(out,bigint,testcopy,cases,groups,is_vba):
    import stage3_native_ci as office
    out.mkdir()
    (out/"BigInt.temporary.xba").write_bytes(bigint)
    (out/"Tests.temporary.xba").write_bytes(testcopy)
    start=time.monotonic()
    with tempfile.TemporaryDirectory(prefix="pc-basic-vba-regression-") as tmp:
        profile=pathlib.Path(tmp)/"profile"
        proc,ctx=s5.managed_office_session(office,profile,out/"office.log")
        s5.close_managed_office(office,proc,ctx)
        target=profile/"user/basic"
        if target.exists():
            shutil.rmtree(target)
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copytree(ROOT/"basic",target)
        (target/"Standard/BigInt.xba").write_bytes(bigint)
        (target/"Standard/Tests.xba").write_bytes(testcopy)
        assert (target/"Standard/BigInt.xba").read_bytes()==bigint
        assert (target/"Standard/Tests.xba").read_bytes()==testcopy
        proc,ctx=s5.managed_office_session(office,profile,out/"office.log")
        expired=threading.Event()
        deadline=start+240
        tainted=True
        def watchdog():
            expired.set()
            s5.kill_owned_office_group(proc)
        def call(module,name,args):
            remaining=deadline-time.monotonic()
            assert remaining>0 and not expired.is_set(),"ਪ੍ਰੋਫ਼ਾਈਲ ਸਮਾਂ ਸੀਮਾ"
            limit=min(45,remaining)
            t=threading.Timer(limit,watchdog)
            t.daemon=True
            before=time.monotonic()
            t.start()
            try:
                value=provider.getScript("vnd.sun.star.script:Standard."+module+"."+name+
                    "?language=Basic&location=application").invoke(args,(),())[0]
                assert not expired.is_set() and time.monotonic()-before<=limit
                assert isinstance(value,str) and len(value)<=65536
                return value,time.monotonic()-before
            finally:
                t.cancel()
                t.join(timeout=8)
        actual={}
        meta=0
        try:
            provider=ctx.ServiceManager.createInstanceWithContext(
                "com.sun.star.script.provider.MasterScriptProviderFactory",ctx).createScriptProvider("")
            with (out/"cases.jsonl").open("x",encoding="utf-8") as f:
                def check(id,module,name,args,want,allowed=None):
                    f.write(json.dumps({"id":id,"args":args,"expected":want,"state":"STARTED"},ensure_ascii=False)+"\n")
                    f.flush()
                    got,elapsed=call(module,name,args)
                    ok=got==want or (allowed is not None and got in allowed)
                    f.write(json.dumps({"id":id,"raw":got,"expected":want,"allowed_diagnostic":allowed,
                                        "elapsed_s":elapsed,"pass":ok},ensure_ascii=False)+"\n")
                    f.flush()
                    assert ok,id+": "+repr(got)+" != "+repr(want)
                    return got
                for i,x in enumerate(cases,1):
                    got=check("S4_%04d"%i,"Tests","Stage4Evaluate",(x,),"|".join(s4.oracle(x)))
                    actual[x]=tuple(got.split("|"))
                    if i%20==0:
                        print("VBA" if is_vba else "BASE",i,"/206",flush=True)
                for x,plus,minus in groups:
                    for shifted in (plus,minus):
                        meta+=1
                        ok=actual[x][1:]==actual[shifted][1:]
                        f.write(json.dumps({"id":"META_%02d"%meta,"center":x,"shifted":shifted,"pass":ok})+"\n")
                        f.flush()
                        assert ok
                for i,args in enumerate(PAIR,1):
                    check("PAIR_%02d"%i,"Tests","QARegressionPair",args,"|".join(pair_oracle(*args)))
                for i,args in enumerate(SMALL,1):
                    check("SMALL_%02d"%i,"Tests","QARegressionSmall",args,"|".join(small_oracle(*args)))
                for i,x in enumerate(LONG,1):
                    check("LONG_%02d"%i,"Tests","QARegressionLong",(x,),str(int(x)))
                for i,(kind,x,y,code,desc) in enumerate(ERROR_CASES,1):
                    exact=code+"\t"+desc
                    # ਤਿੰਨ ਪੂਰਵ-ਸਿੱਧ ਮੂਲ ਗਲਤੀਆਂ ਲਈ ਸਟੀਕ 91 ਲਾਜ਼ਮੀ ਹੈ।
                    # ਹੋਰ ਮੂਲ ਗਲਤੀਆਂ ਦਾ ਕੱਚਾ 91 ਜਾਂ ਸਟੀਕ ਕਰਾਰ ਨਤੀਜਾ ਦਰਜ ਕਰੋ।
                    want=exact if is_vba or i>3 else RAW91
                    allowed=[RAW91] if not is_vba and i>3 else None
                    check("ERR_%02d"%i,"BigInt","QARegressionError",(kind,x,y),want,allowed)
                check("CONTROL_91","BigInt","QAVBAErrorControlOnly",(),RAW91)
            assert len(actual)==206 and meta==48 and not expired.is_set()
            assert time.monotonic()<=deadline
            tainted=False
        finally:
            s5.close_managed_office(office,proc,ctx,tainted=tainted)
        q.put_json(out/"receipt.json",{"vba":is_vba,"vectors":206,"metamorphic":48,
            "pairs":10,"small":5,"long":4,"custom_error_cases":11,"control_91":1,
            "elapsed_s":time.monotonic()-start,"watchdog":expired.is_set(),"pass":True})
        return actual

def run(a):
    assert q.git("rev-parse","HEAD")==a.expected_head
    assert q.git("rev-parse","HEAD^")==BASE
    assert os.environ["GITHUB_RUN_ATTEMPT"]=="1"
    assert all(p!=ROOT and ROOT not in p.parents for p in (a.output_dir,a.authorization))
    raw=a.authorization.read_bytes()
    assert json.loads(raw)=={"project_id":"PC-BRANCH-BASIC-PUNJABI","head":a.expected_head,
        "scope":SCOPE,"decision":11,"run_id":os.environ["GITHUB_RUN_ID"],"attempt":1}
    q.impose_limits()
    original,common,candidate,tests,testcopy,cases,groups=static()
    out=a.output_dir
    out.mkdir(parents=True,exist_ok=False)
    with a.authorization.with_name(a.authorization.name+".consumed").open("x",encoding="ascii") as f:
        f.write(q.sha(raw)+"\n")
    try:
        (out/"authorization.json").write_bytes(raw)
        (out/"BigInt.original.xba").write_bytes(original)
        (out/"Tests.original.xba").write_bytes(tests)
        q.put_json(out/"source-locks.json",{"head":a.expected_head,"base":BASE,"basic_tree":BASIC_TREE,
            "pins":{**q.DEPS,**PINS},"stage5_locks":s5.LOCKS,"only_arm_difference":control.DIRECTIVE.strip()})
        q.put_json(out/"inputs.json",{"stage4_cases":cases,"groups":groups,"pair":PAIR,
            "small":SMALL,"long":LONG,"errors":ERROR_CASES,"seed":s4.SEED})
        version=subprocess.check_output(["libreoffice","--version"],timeout=10,text=True)
        (out/"libreoffice-version.txt").write_text(version,encoding="utf-8")
        assert "26.2.7.3" in version, "LibreOffice ਪਿੰਨ ਨਾਲ ਮੇਲ ਨਹੀਂ"
        first=run_arm(out/"baseline",common,testcopy,cases,groups,False)
        second=run_arm(out/"vba",candidate,testcopy,cases,groups,True)
        assert first==second
        static()
        assert q.git("rev-parse","HEAD")==a.expected_head
        q.put_json(out/"report.json",{"scope":SCOPE,"head":a.expected_head,"arms":2,
            "cases_per_arm":206,"metamorphic_per_arm":48,"extra_arithmetic_per_arm":19,
            "custom_errors_per_arm":11,"control_91_per_arm":1,"arithmetic_exact":True,
            "candidate_errors_exact":True,"baseline_other_errors_diagnostic":True,
            "production_changed":False,"stage4_reaccepted":False,"stage5_accepted":False,
            "remainder_candidate_run":False,"visible_46_run":False,"resource_error_9007_run":False})
        (out/"status.txt").write_text("VBA_REGRESSION_QA_PASS_NOT_STAGE5_ACCEPTANCE\n",encoding="ascii")
    except BaseException:
        (out/"error.txt").write_text(traceback.format_exc(),encoding="utf-8")
        (out/"status.txt").write_text("VBA_REGRESSION_QA_FAILED\n",encoding="ascii")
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
        print("VBA_REGRESSION_STATIC_PASS")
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
