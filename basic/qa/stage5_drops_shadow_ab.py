#!/usr/bin/env python3
"""One shared real-input Drops A/B, temporary Oracle clones, not Stage5 acceptance."""
import argparse, hashlib, itertools, json, os, pathlib, re, shutil, tempfile, threading, time, traceback, zipfile
import stage3_native_ci as office
import stage5_calendar_semantic_ci as s5
M=170141183460469231731687303715884105727
MARK="]]></script:module>"
DECL="    Dim drop As String, s As String, x As String"
ROW="        If i = 46 Then order46 = order"
START="        drop = CStr(visible(i))"
LOG=ROW+"\n        For id = 1 To 6\n            QADropTrace = QADropTrace & CStr(bowls(id)) & Chr(9)\n        Next id\n        For id = 1 To 6\n            QADropTrace = QADropTrace & Trim(Str(order(id))) & Chr(9)\n        Next id\n        QADropTrace = QADropTrace & Chr(10)\n        QAWriteDropProgress i"
GLOBALS="\nPrivate QADropTrace As String\nPrivate QADropProgressPath As String\n"
PROBE='''
Public Function QAPrepareDrops() As String
    Dim counts As Variant, hidden As Variant, b As Variant, v As Variant, st As Variant
    If gateReady Or oracleStoneReady Then
        QAPrepareDrops = "NOT_COLD"
        Exit Function
    End If
    counts = OracleWorkCounts("-15055671", "-15055672")
    st = OracleGetStoneTable()
    hidden = OracleBuildHidden(counts, st)
    v = OracleBuildVisible(counts, st, hidden)
    b = OracleInitialBowls(counts)
    QAPrepareDrops = QAEncodeInput(b,v,st)
End Function
Private Function QAEncodeInput(ByRef b As Variant, ByRef v As Variant, ByRef st As Variant) As String
 Dim i As Long, j As Long, s As String
 For i = 1 To 6: s = s & CStr(b(i)) & Chr(9): Next i
 s = s & Chr(10)
 For i = 1 To 46
  s = s & CStr(v(i)) & Chr(9)
  For j = 1 To 5: s = s & CStr(st(i,j)) & Chr(9): Next j
  s = s & Chr(10)
 Next i
 QAEncodeInput = s
End Function
Private Sub QADecodeInput(ByVal raw As String, ByRef b As Variant, ByRef v As Variant, ByRef st As Variant)
 Dim rows As Variant, vals As Variant, i As Long, j As Long
 Dim bb(1 To 6) As String, vv(1 To 46) As String, ss(1 To 46,1 To 5) As String
 rows = Split(raw, Chr(10))
 vals = Split(rows(0), Chr(9))
 For i = 1 To 6: bb(i) = vals(i-1): Next i
 For i = 1 To 46
  vals = Split(rows(i), Chr(9))
  vv(i) = vals(0)
  For j = 1 To 5: ss(i,j) = vals(j): Next j
 Next i
 b = bb: v = vv: st = ss
End Sub
Private Sub QAWriteDropProgress(ByVal rowNumber As Long)
    Dim h As Integer
    h = FreeFile
    Open QADropProgressPath For Append As #h
    Print #h, Trim(Str(rowNumber))
    Close #h
End Sub
Public Function QARunDropsBaseline(ByVal raw As String, ByVal progressPath As String) As String
    Dim b As Variant, v As Variant, st As Variant, result As Variant, work As Variant
    Dim workBowls(1 To 6) As String, i As Long
    QADecodeInput raw,b,v,st
    If QAEncodeInput(b,v,st) <> raw Then
        QARunDropsBaseline = "INPUT_ROUNDTRIP_FAILED"
        Exit Function
    End If
    QADropTrace = ""
    QADropProgressPath = progressPath
    ' Variant array assignment aliases storage in LibreOffice Basic.
    ' Keep the decoded input immutable; only the six working bowls may change.
    For i = 1 To 6: workBowls(i) = CStr(b(i)): Next i
    work = workBowls
    If QAEncodeInput(work,v,st) <> raw Then
        QARunDropsBaseline = "WORK_COPY_FAILED"
        Exit Function
    End If
    result = QADropsBaseline(work,v,st)
    If QAEncodeInput(b,v,st) <> raw Then
        QARunDropsBaseline = "INPUT_MUTATED"
        Exit Function
    End If
    QARunDropsBaseline = QADropTrace
End Function
Public Function QARunDropsHoist(ByVal raw As String, ByVal progressPath As String) As String
    Dim b As Variant, v As Variant, st As Variant, result As Variant, work As Variant
    Dim workBowls(1 To 6) As String, i As Long
    QADecodeInput raw,b,v,st
    If QAEncodeInput(b,v,st) <> raw Then
        QARunDropsHoist = "INPUT_ROUNDTRIP_FAILED"
        Exit Function
    End If
    QADropTrace = ""
    QADropProgressPath = progressPath
    ' Variant array assignment aliases storage in LibreOffice Basic.
    ' Keep the decoded input immutable; only the six working bowls may change.
    For i = 1 To 6: workBowls(i) = CStr(b(i)): Next i
    work = workBowls
    If QAEncodeInput(work,v,st) <> raw Then
        QARunDropsHoist = "WORK_COPY_FAILED"
        Exit Function
    End If
    result = QADropsHoist(work,v,st)
    If QAEncodeInput(b,v,st) <> raw Then
        QARunDropsHoist = "INPUT_MUTATED"
        Exit Function
    End If
    QARunDropsHoist = QADropTrace
End Function
'''
def replace(s,a,b):
    assert s.count(a)==1,("ANCHOR",a)
    t=s.replace(a,b,1)
    assert t.count(b)==1 and t.replace(b,a,1)==s,"REVERSE"
    return t
def clones(original):
    matches=re.findall(r"(?ms)^Public Function OracleApplyDropsToBowls\(.*?^End Function$",original)
    assert len(matches)==1
    f=matches[0]
    assert f.count("OracleSquare(drop)")==3
    base=replace(f,"Public Function OracleApplyDropsToBowls(","Private Function QADropsBaseline(")
    base=replace(base,"    OracleApplyDropsToBowls = result","    QADropsBaseline = result")
    base=replace(base,ROW,LOG)
    candidate=replace(base,"Private Function QADropsBaseline(","Private Function QADropsHoist(")
    candidate=replace(candidate,"    QADropsBaseline = result","    QADropsHoist = result")
    candidate=replace(candidate,DECL,DECL+", dropSquare As String")
    # Replace only the three original pour operands; then add the one actual call.
    candidate=candidate.replace("OracleSquare(drop)","dropSquare")
    candidate=replace(candidate,START,START+"\n        dropSquare = OracleSquare(drop)")
    recovered=candidate.replace(START+"\n        dropSquare = OracleSquare(drop)",START,1).replace("dropSquare","OracleSquare(drop)")
    # Restore declaration before checking the exact reverse transform.
    recovered=recovered.replace(DECL+", OracleSquare(drop) As String",DECL,1)
    recovered=recovered.replace("Private Function QADropsHoist(","Private Function QADropsBaseline(",1).replace("    QADropsHoist = result","    QADropsBaseline = result",1)
    assert recovered==base and candidate.count("OracleSquare(drop)")==1
    return base,candidate
def inject(target,out):
    path=target/"Standard/Oracle.xba"
    original=path.read_text(encoding="utf-8")
    base,candidate=clones(original)
    s=replace(original,"Option Explicit","Option Explicit"+GLOBALS)
    s=replace(s,MARK,"\n"+base+"\n"+candidate+"\n"+PROBE+MARK)
    restored=s.replace("\n"+base+"\n"+candidate+"\n"+PROBE+MARK,MARK,1).replace("Option Explicit"+GLOBALS,"Option Explicit",1)
    assert restored==original
    path.write_text(s,encoding="utf-8")
    (out/"baseline-clone.bas").write_text(base)
    (out/"hoist-clone.bas").write_text(candidate)
    (out/"injection.json").write_text(json.dumps({"original_blob":s5.sha(original.encode()),"temporary_blob":s5.sha(s.encode()),"reverse_diff_exact":True,"clone_reverse_diff_exact":True,"baseline_calls_per_row":3,"candidate_calls_per_row":1,"profile_only":True},indent=2)+"\n")
def parse(raw,cols,rows):
    a=raw.splitlines()
    assert len(a)==rows
    result=[]
    for line in a:
        vals=line.rstrip("\t").split("\t")
        assert len(vals)==cols and all(re.fullmatch(r"0|[1-9][0-9]*",v) for v in vals)
        result.append(list(map(int,vals)))
    return result
def verify(inputs,baseline,hoist):
    lines=inputs.splitlines()
    assert len(lines)==47
    bowls=parse(lines[0],6,1)[0]
    rows=parse("\n".join(lines[1:]),6,46)
    assert all(1<=v<=M for v in bowls) and all(1<=v<=M for r in rows for v in r)
    a=parse(baseline,12,46); b=parse(hoist,12,46)
    perms=list(itertools.permutations(range(1,7)))
    expected=[]
    save=lambda n: 1+(n-1)%M
    for i,row in enumerate(rows,1):
        d,*stones=row
        order=perms[(d-1)%720]
        old=bowls[:]
        pours=[save(d*d+stones[k]*old[order[k]-1]+(3+2*k)*i) for k in range(3)]+[0]*3
        for p,j in enumerate(order):
            prev=old[order[(p-1)%6]-1]; nxt=old[order[(p+1)%6]-1]
            x=old[j-1]+2*prev+3*nxt+pours[p]+d+stones[p%5]
            bowls[j-1]=save(x*x+5*prev*nxt+i*(p+1))
        expected.append(bowls[:]+list(order))
    assert a==b==expected,"ROW_DIFFERENTIAL"
    return {"rows":46,"bowls":276,"order_positions":276,"independent_python":True,"all_exact":True}
FROZEN_INPUT_SHA="fb16aa90f39d6787d260412a7dce223f94c3fe74c96d80dac88c5940561a6ab0"
FROZEN_ZIP_SHA="585ce8557d85afb017771bb21e0d01bfcb108633ba0fbbaa26502a03b0a4ecc2"
def frozen_input(archive,out):
    raw=archive.read_bytes()
    assert len(raw)==9329 and hashlib.sha256(raw).hexdigest()==FROZEN_ZIP_SHA,"FROZEN_ZIP_IDENTITY"
    with zipfile.ZipFile(archive) as z:
        names=z.namelist()
        assert len(names)==len(set(names))==10 and z.testzip() is None,"FROZEN_ZIP_CRC"
        manifest=dict((n,h) for h,n in (line.split("  ",1) for line in z.read("SHA256SUMS").decode("ascii").splitlines()))
        assert len(manifest)==9 and set(manifest)==set(names)-{"SHA256SUMS"}
        assert all(hashlib.sha256(z.read(n)).hexdigest()==h for n,h in manifest.items()),"FROZEN_MANIFEST"
        assert json.loads(z.read("source-locks.json"))==s5.LOCKS,"FROZEN_SOURCE_LOCKS"
        prep=json.loads(z.read("01-QAPrepareDrops.call.json"))
        assert prep["outcome"]=="RETURNED" and prep["watchdog_fired"] is False
        b=z.read("QAPrepareDrops.tsv")
    assert len(b)==10262 and hashlib.sha256(b).hexdigest()==FROZEN_INPUT_SHA,"FROZEN_INPUT_IDENTITY"
    inputs=b.decode("ascii")
    assert all(1<=v<=M for row in parse(inputs,6,47) for v in row)
    (out/"frozen-input.tsv").write_bytes(b)
    (out/"frozen-input-provenance.json").write_text(json.dumps({"source_run":47711199038,"artifact_id":16013298279,"archive_sha256":FROZEN_ZIP_SHA,"input_sha256":FROZEN_INPUT_SHA,"crc_members":10,"manifest_entries":9,"fresh_prepare":False,"source_prep_receipt":prep},indent=2)+"\n")
    return inputs
def run(basic,out,archive):
    out.mkdir(parents=True,exist_ok=False)
    s5.preflight(basic)
    (out/"source-locks.json").write_text(json.dumps(s5.LOCKS,indent=2)+"\n")
    inputs=frozen_input(archive,out)
    with tempfile.TemporaryDirectory(prefix="pc-basic-drop-ab-") as root:
        profile=pathlib.Path(root)/"profile"
        proc,ctx=s5.managed_office_session(office,profile,out/"lo.log")
        s5.close_managed_office(office,proc,ctx)
        target=profile/"user/basic"
        if target.exists(): shutil.rmtree(target)
        shutil.copytree(basic,target)
        inject(target,out)
        proc,ctx=s5.managed_office_session(office,profile,out/"lo.log")
        tainted=False
        timings={}
        call_seq=0
        try:
            provider=ctx.ServiceManager.createInstanceWithContext("com.sun.star.script.provider.MasterScriptProviderFactory",ctx).createScriptProvider("")
            def call(name,limit,raw=None):
                nonlocal tainted, call_seq
                call_seq+=1
                expired=threading.Event()
                def watchdog():
                    expired.set()
                    s5.kill_owned_office_group(proc)
                timer=threading.Timer(limit,watchdog); timer.daemon=True
                start=time.monotonic_ns()
                receipt=out/(f"{call_seq:02d}-"+name+".call.json")
                progress=out/(f"{call_seq:02d}-"+name+".rows.txt")
                def completed_rows():
                    if not progress.exists(): return []
                    return progress.read_text().splitlines()
                def record(outcome, error=None):
                    receipt.write_text(json.dumps({"name":name,"limit_s":limit,"elapsed_s":(time.monotonic_ns()-start)/1e9,"watchdog_fired":expired.is_set(),"outcome":outcome,"error":error,"input_sha256":hashlib.sha256(raw.encode()).hexdigest() if raw is not None else None,"completed_rows":completed_rows()},indent=2)+"\n")
                record("STARTED")
                print("CALL_START",name,limit,flush=True)
                timer.start()
                failure=None
                try:
                    v=provider.getScript("vnd.sun.star.script:Standard.Oracle."+name+"?language=Basic&location=application").invoke((raw,str(progress.resolve())),(),())[0]
                except Exception as exc:
                    failure=exc
                finally:
                    timer.cancel()
                    timer.join()
                    if expired.is_set() or failure is not None: tainted=True
                elapsed=(time.monotonic_ns()-start)/1e9
                if expired.is_set():
                    record("WATCHDOG_TIMEOUT",repr(failure))
                    raise TimeoutError(name+" watchdog "+str(limit)+"s") from failure
                if failure is not None:
                    record("NATIVE_ERROR",repr(failure))
                    raise failure
                if not isinstance(v,str) or not 0<len(v)<65536:
                    record("INVALID_RETURN",type(v).__name__+":"+repr(v)[:160])
                    raise AssertionError(name)
                try:
                    parse(v,12,46)
                    assert completed_rows()==[str(i) for i in range(1,47)],"ROW_PROGRESS_MISMATCH"
                except Exception as exc:
                    record("INVALID_RETURN",repr(exc)+":"+repr(v)[:160])
                    raise
                record("RETURNED")
                timings[name]=elapsed
                (out/(name+".tsv")).write_text(v)
                print(name,elapsed,flush=True)
                return v
            input_hash=hashlib.sha256(inputs.encode()).hexdigest()
            assert input_hash==FROZEN_INPUT_SHA
            a=call("QARunDropsBaseline",240,inputs)
            b=call("QARunDropsHoist",240,inputs)
            report=verify(inputs,a,b)
            report.update(input_sha256=input_hash,input_roundtrip_before_after_each_native_call=True,timings=timings,baseline_drop_square_calls_static=138,candidate_drop_square_calls_static=46,order=["baseline","hoist"],fresh_prepare=False,input_source_artifact=16013298279,timing_scope="single sequential paired sample on frozen real input, includes identical row serialization/UNO and row progress file writes; not a controlled repeat benchmark",speedup_fraction=1-timings["QARunDropsHoist"]/timings["QARunDropsBaseline"],source_locks=s5.LOCKS,head=os.environ.get("GITHUB_SHA","LOCAL"),stage5_accepted=False,production_changed=False)
            (out/"report.json").write_text(json.dumps(report,indent=2)+"\n")
        finally:
            s5.close_managed_office(office,proc,ctx,tainted=tainted)
    s5.preflight(basic)
    (out/"status.txt").write_text("DROPS_SHADOW_EQUIVALENCE_PASS_NOT_STAGE5_ACCEPTANCE\n")
def main():
    p=argparse.ArgumentParser();p.add_argument("--basic-dir",type=pathlib.Path,required=True);p.add_argument("--output-dir",type=pathlib.Path,required=True);p.add_argument("--frozen-archive",type=pathlib.Path,required=True);a=p.parse_args()
    try: run(a.basic_dir.resolve(),a.output_dir.resolve(),a.frozen_archive.resolve())
    except Exception:
        a.output_dir.mkdir(parents=True,exist_ok=True)
        (a.output_dir/"error.txt").write_text(traceback.format_exc())
        raise
    finally:
        with (a.output_dir/"SHA256SUMS").open("w") as f:
            for x in sorted(a.output_dir.iterdir()):
                if x.is_file() and x.name!="SHA256SUMS": f.write(hashlib.sha256(x.read_bytes()).hexdigest()+"  "+x.name+"\n")
if __name__=="__main__": main()
